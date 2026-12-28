"""Run with python tests/smoke.py. No external media or profile required."""
import array
import json
import os
import shutil
import subprocess as sp
import sys
import tempfile
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "skills/edit-reels/scripts/render.py"
EXERCISE = SCRIPT.parents[3] / "examples/edit-reels"
FF = ["ffmpeg", "-nostdin", "-loglevel", "error"]


def run_test(folder):
    sp.run(FF + ["-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=2",
                 "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
                 "-c:v", "libx264", "-c:a", "aac", "a.mp4"], cwd=folder, check=True)
    Image.new("RGB", (480, 300), "blue").save(folder / "b.png")
    plan = {"scenes": [
        {"source": "a.mp4", "start": 0.1, "end": 0.5},
        {"source": "a.mp4", "start": 0.6, "end": 1, "layout": "split",
         "media": "b.png", "mute": True, "label": "Próba"},
        {"source": "a.mp4", "start": 1, "end": 1.4, "layout": "insert", "media": "b.png"}],
        "captions": [[0, 0.35, "Zażółć *gęślą*"]]}
    spec = folder / "plan.json"
    spec.write_text(json.dumps(plan), encoding="utf-8")
    cmd = [sys.executable, str(SCRIPT), str(spec)]
    out = folder / "test.mp4"
    sp.run(cmd, check=True)
    sp.run(cmd + [str(out)], check=True)
    pixels = sp.check_output(FF + ["-i", str(out), "-vf", "fps=5/2,scale=108:192",
                                   "-pix_fmt", "rgb24", "-f", "rawvideo", "-"], cwd=folder)
    assert len(pixels) == 108*192*3*3
    frames = Image.frombytes("RGB", (108, 192*3), pixels)
    assert frames.getpixel((6, 185))[0] > 220
    assert frames.getpixel((54, 192+40))[0] > 220
    assert frames.getpixel((54, 192+145))[2] > 220
    assert frames.getpixel((54, 384+40))[2] > 220
    audio = array.array("h", sp.check_output(FF + ["-i", str(out), "-ac", "1",
                                                  "-ar", "48000", "-f", "s16le", "-"]))
    def peak(t):
        pos = round(48000*t)
        return max(map(abs, audio[pos:pos+2400]))
    assert peak(.2) > 500 and peak(.6) < 40 and peak(1.) > 500
    result = sp.run(cmd + [str(out)], capture_output=True)
    assert result.returncode and "już istnieje" in result.stderr.decode("utf-8")
    plan["captions"].append([.3, .5, "Za wcześnie"])
    spec.write_text(json.dumps(plan), encoding="utf-8")
    result = sp.run(cmd, capture_output=True)
    assert result.returncode and "nakłada się" in result.stderr.decode("utf-8")
    print("OK: neutral, cuts, split, insert, audio sync, captions, overwrite guard")


def make(folder, name, *args):
    sp.run(FF + [*args, "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", name],
           cwd=folder, check=True)


def render(folder, plan, output=None, **kwargs):
    spec = folder / "plan.json"
    spec.write_text(plan if isinstance(plan, str) else json.dumps(plan), encoding="utf-8")
    return sp.run([sys.executable, str(SCRIPT), str(spec)] + ([str(folder / output)] if output else []),
                  capture_output=True, **kwargs)


def ok(result):
    assert result.returncode == 0, result.stderr.decode("utf-8", "replace")
    return result.stdout.decode("utf-8", "replace")


def test_rounding(folder):
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=2")
    # 0.75 s is 22.5 frames. Eight cuts must still last 6 s, as in the plan.
    scenes = [{"source": "a.mp4", "start": 0.5, "end": 1.25}] * 8
    out = ok(render(folder, {"scenes": scenes, "captions": [[5, 6, "Koniec"]]}))
    assert "total 6.000s, 180 frames" in out, out


def test_short_silent_film(folder):
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=1")
    out = ok(render(folder, {"scenes": [{"source": "a.mp4"}]}, "out.mp4"))
    assert "Verified" in out


def test_colon_in_folder(folder):
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=0.2")
    spec = folder / "plan.json"
    spec.write_text('{"scenes": [{"source": "a.mp4"}]}', encoding="utf-8")
    ok(sp.run([sys.executable, str(SCRIPT), str(spec), "Film: góry/out.mp4"],
              cwd=folder, capture_output=True))


def test_late_audio(folder):
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=3", "-itsoffset", "1",
         "-f", "lavfi", "-i", "sine=duration=2", "-map", "0", "-map", "1")
    # Computed times can carry float noise, e.g. 0.1 + 0.2 - 0.3.
    ok(render(folder, {"scenes": [{"source": "a.mp4", "start": 5.5e-17}]}, "out.mp4"))
    audio = array.array("h", sp.check_output(FF + ["-i", str(folder / "out.mp4"), "-ac", "1",
                                                  "-ar", "48000", "-f", "s16le", "-"]))
    assert max(map(abs, audio[9600:38400])) < 40 and max(map(abs, audio[62400:72000])) > 500


def test_display_aspect(folder):
    # A 360x1280 picture with 2:1 pixels is a 9:16 film. A square must stay square.
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=720x1280:r=30:d=0.2", "-vf",
         "drawbox=260:540:200:200:blue:fill,scale=360:1280,setsar=2")
    ok(render(folder, {"scenes": [{"source": "a.mp4"}]}, "out.mp4"))
    data = sp.check_output(FF + ["-i", str(folder / "out.mp4"), "-frames:v", "1",
                                 "-pix_fmt", "rgb24", "-f", "rawvideo", "-"])
    frame = Image.frombytes("RGB", (1080, 1920), data)
    assert frame.getpixel((540, 960))[2] > 200 and frame.getpixel((540, 760))[0] > 200


def test_messages(folder):
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=1")
    webm = sp.check_output(FF + ["-f", "lavfi", "-i", "color=red:s=64x64:r=30:d=1",
                                 "-c:v", "libvpx", "-f", "webm", "-"])
    (folder / "bez-dlugosci.webm").write_bytes(webm)
    (folder / "zepsuty.mp4").write_text("to nie film")
    (folder / "zepsute.png").write_text("to nie obraz")
    scene = {"source": "a.mp4"}
    cases = [
        ('```json\n{"scenes": []}\n```', "nie jest poprawnym JSON-em"),
        ({"scenes": [{"start": 0}]}, "brakuje nazwy pliku"),
        ({"scenes": [{"source": "brak.mp4"}]}, "Nie ma pliku"),
        ({"scenes": [{"source": "zepsuty.mp4"}]}, "Nie można odczytać pliku"),
        ({"scenes": [{"source": "bez-dlugosci.webm"}]}, "Nie można ustalić długości"),
        ({"scenes": [{**scene, "end": 5}]}, "trwa 1.000 s"),
        ({"scenes": [{**scene, "start": "0:00"}]}, "Podaj liczbę sekund"),
        ({"scenes": [{**scene, "layout": "insert", "media": "zepsute.png"}]}, "odczytać obrazu"),
        ({"scenes": [{**scene, "label": 5}]}, "Etykieta label"),
        ({"scenes": [scene], "accent": 5}, "w polu accent"),
        ({"scenes": [scene], "music_db": "-20"}, "music_db"),
        ({"scenes": [scene], "captions": [{"start": 0, "end": 1, "text": "Raz"}]}, "Każdy napis"),
        ({"scenes": [scene], "captions": None}, "Każdy napis"),
        ({"scenes": [scene], "captions": [[0, 1, "Brawo 🎉"]]}, "Font nie ma znaku 🎉"),
        ({"scenes": [{**scene, "label": "Meta ✓"}]}, "Font nie ma znaku ✓"),
    ]
    for plan, message in cases:
        result = render(folder, plan)
        error = result.stderr.decode("utf-8")
        assert result.returncode == 1 and message in error and "Traceback" not in error, (plan, error)


def test_encoder_failure(folder):
    """A build of FFmpeg without libx264 ends with a message and leaves no files."""
    script = shutil.copy(EXERCISE / "create_media.py", folder)
    make(folder, "a.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=1")
    tools = folder / "bin"
    tools.mkdir()
    fake = tools / "ffmpeg"
    fake.write_text(f"""#!{sys.executable}
import os, sys
if "libx264" in sys.argv:
    if sys.argv[-1].endswith("swit.mp4"):
        open(sys.argv[-1], "w").close()
    sys.exit("Unknown encoder 'libx264'")
os.execv({shutil.which("ffmpeg")!r}, sys.argv)
""", encoding="utf-8")
    fake.chmod(0o755)
    env = {**os.environ, "PATH": str(tools) + os.pathsep + os.environ["PATH"]}
    result = render(folder, {"scenes": [{"source": "a.mp4"}]}, "out.mp4", env=env)
    error = result.stderr.decode("utf-8")
    assert result.returncode == 1 and "obsługę libx264" in error and "Traceback" not in error, error
    assert sorted(p.name for p in folder.iterdir()) == [
        "a.mp4", "bin", "create_media.py", "plan.json"]
    result = sp.run([sys.executable, script], capture_output=True, env=env)
    error = result.stderr.decode("utf-8")
    assert result.returncode == 1 and "Błąd zapisu swit.mp4" in error, error
    assert "Traceback" not in error and not list(folder.glob("*swit.mp4")), error


def test_exercise(folder):
    script = shutil.copy(EXERCISE / "create_media.py", folder)
    ok(sp.run([sys.executable, script], capture_output=True))
    out = ok(render(folder, (EXERCISE / "plan.json").read_text(encoding="utf-8")))
    assert "total 6.500s, 195 frames" in out, out
    names = sorted(p.name for p in folder.iterdir())
    assert names == ["biwak.mp4", "create_media.py", "plan.json", "swit.mp4", "trasa.png"], names


def test_console_encoding(folder):
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    make(folder, "świt.mp4", "-f", "lavfi", "-i", "color=red:s=360x640:r=30:d=0.2")
    ok(render(folder, {"scenes": [{"source": "świt.mp4"}]}, "out.mp4", env=env))
    script = shutil.copy(EXERCISE / "create_media.py", folder)
    for name in ("swit.mp4", "trasa.png", "biwak.mp4"):
        (folder / name).touch()
    ok(sp.run([sys.executable, script], capture_output=True, env=env))


TESTS = [run_test, test_rounding, test_short_silent_film, test_late_audio, test_display_aspect,
         test_messages, test_console_encoding, test_exercise]
if os.name == "posix":
    TESTS += [test_encoder_failure, test_colon_in_folder]

if __name__ == "__main__":
    for test in TESTS:
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp))
        print(f"OK: {test.__name__}")

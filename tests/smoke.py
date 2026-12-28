"""Run with python tests/smoke.py. No external media or profile required."""
import array
import json
import subprocess as sp
import sys
import tempfile
from pathlib import Path

from PIL import Image

SCRIPT = Path(__file__).resolve().parents[1] / "skills/edit-reels/scripts/render.py"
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
    assert result.returncode and b"new MP4 path" in result.stderr
    plan["captions"].append([.3, .5, "Za wcześnie"])
    spec.write_text(json.dumps(plan), encoding="utf-8")
    result = sp.run(cmd, capture_output=True)
    assert result.returncode and b"Caption overlap" in result.stderr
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


TESTS = [run_test, test_rounding, test_short_silent_film, test_late_audio, test_display_aspect]

if __name__ == "__main__":
    for test in TESTS:
        with tempfile.TemporaryDirectory() as tmp:
            test(Path(tmp))
        print(f"OK: {test.__name__}")

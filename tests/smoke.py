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


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        run_test(Path(tmp))

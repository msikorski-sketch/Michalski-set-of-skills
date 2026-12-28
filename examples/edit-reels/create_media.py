"""Generate original practice footage offline, beside this script."""
import math
import random
import shutil
import subprocess
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ModuleNotFoundError:
    raise SystemExit("Błąd: brakuje biblioteki Pillow. Zainstaluj ją według pliku README.md: "
                     'python -m pip install "Pillow>=10"')

HERE = Path(__file__).resolve().parent
FPS = 30
CREAM = "#FFEDC3"
PINE = "#102E35"
MIDNIGHT = "#101B34"


def tree(draw, x, y, height, color):
    draw.line((x, y, x, y-height//2), color, max(3, height//20))
    for i in range(3):
        apex = y-height+i*height//5
        base = apex+height*9//20
        r = (4+i)*height//25
        draw.polygon([(x-r, base), (x, apex), (x+r, base)], color)


def route():
    im = Image.new("RGB", (948, 600), "#FCE7BC")
    d = ImageDraw.Draw(im)
    for radius in range(100, 860, 30):
        d.ellipse((-50-radius, -120-radius, -50+radius, -120+radius), outline="#EBD09F", width=3)
    d.polygon([(290, 600), (510, 420), (780, 386), (948, 300),
               (948, 600)], "#76B8BF")
    for x, y, h in [(95, 235, 88), (184, 255, 120), (266, 220, 74),
                    (540, 335, 84), (633, 320, 112), (720, 345, 74)]:
        tree(d, x, y, h, "#276460")
    trail = [(135, 470), (395, 390), (338, 254), (492, 143), (620, 188), (818, 100)]
    d.line(trail, "#DF5E38", 16, joint="curve")
    for x, y in (trail[0], trail[-1]):
        d.ellipse((x-30, y-30, x+30, y+30), CREAM, PINE, 13)
    return im


def landscape(t, night):
    sky = Image.new("RGB", (1, 3))
    sky.putdata([(21, 21, 57), (96, 93, 164), (251, 132, 108)] if night else
                [(229, 98, 80), (255, 192, 106), (255, 237, 193)])
    im = sky.resize((720, 1280), Image.Resampling.BICUBIC)
    d = ImageDraw.Draw(im)
    if night:
        rng = random.Random(7)
        for i in range(84):
            x, y = rng.randrange(720), rng.randrange(509)
            r = round(2 + 1.4*math.sin(5*t+i))
            d.ellipse((x-r, y-r, x+r, y+r), CREAM)
    cx, cy = (478, 292) if night else (369, round(620-47*t))
    r = 76 if night else 136
    d.ellipse((cx-r, cy-r, cx+r, cy+r), CREAM)
    d.polygon([(0, 620), (142, 448), (385, 670), (585, 492), (720, 610),
               (720, 1280), (0, 1280)], "#3E447C" if night else "#CA644B")
    d.polygon([(0, 570), (312, 731), (720, 525), (720, 1280), (0, 1280)],
              "#252C56" if night else "#843E47")
    ink = MIDNIGHT if night else PINE
    d.polygon([(0, 740), (465, 820), (720, 688), (720, 1280), (0, 1280)], ink)
    for i in range(17):
        x = i*45
        tree(d, x, min(755+x//5, 1080-x//2), 80+(i*61 % 136), ink)
    if night:
        d.polygon([(180, 846), (368, 846), (465, 683), (277, 683)], "#E66C42")
        d.polygon([(368, 846), (465, 683), (562, 846)], "#FFB451")
        d.polygon([(404, 846), (465, 733), (526, 846)], CREAM)
    return im


def make_clip(path, seconds, night):
    frames = (landscape(i/FPS, night).tobytes() for i in range(seconds*FPS))
    with subprocess.Popen([
        "ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
        "-s", "720x1280", "-r", str(FPS), "-i", "pipe:0", "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
        str(path)], stdin=subprocess.PIPE) as proc:
        for frame in frames:
            proc.stdin.write(frame)
    if proc.returncode:
        raise OSError(f"kod {proc.returncode}")


def main():
    # A redirected Windows console may lack Polish letters.
    sys.stdout.reconfigure(errors="backslashreplace")
    if not shutil.which("ffmpeg"):
        raise SystemExit("Dodaj ffmpeg do PATH i uruchom skrypt ponownie.")
    for name, seconds in [("swit.mp4", 5), ("trasa.png", 0), ("biwak.mp4", 3)]:
        path = HERE / name
        if path.exists():
            print(f"Pomijam istniejący plik {name}")
            continue
        # An interrupted run must not leave a broken file that the next one would skip.
        part = HERE / f"czesc-{name}"
        try:
            if seconds:
                make_clip(part, seconds, name == "biwak.mp4")
            else:
                route().save(part)
            part.rename(path)
        except OSError as e:
            raise SystemExit(f"Błąd zapisu {name} ({e}). Sprawdź wolne miejsce na dysku "
                             "i obsługę libx264 w FFmpeg.")
        finally:
            part.unlink(missing_ok=True)
        print(f"Gotowe  {name}")


if __name__ == "__main__":
    main()

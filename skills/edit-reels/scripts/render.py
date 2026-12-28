"""Local reel renderer. All times are seconds. See references/plan.md."""
import argparse
import array
import contextlib
import json
import math
import os
import re
import shutil
import subprocess as sp
import sys
import tempfile
from functools import lru_cache
from pathlib import Path

try:
    from PIL import Image, ImageColor, ImageDraw, ImageFont, ImageOps
except ModuleNotFoundError:
    raise SystemExit("Błąd: brakuje biblioteki Pillow. Zainstaluj ją według pliku README.md: "
                     'python -m pip install "Pillow>=10"')

ASSETS = Path(__file__).resolve().parents[1] / "assets"
W, H, FPS, RATE = 1080, 1920, 30, 48000
SAMPLES = RATE // FPS
FF = ["ffmpeg", "-nostdin", "-hide_banner", "-loglevel", "error"]
STILLS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def seconds(v):
    require(type(v) in (float, int) and math.isfinite(v) and v >= 0, f"Czas {v!r} jest niepoprawny. Podaj liczbę sekund, np. 2.5")
    return v


def to_frames(t):
    """Nearest frame on the output timeline. Halves go up, float noise is ignored."""
    return math.floor(round(t*FPS, 6) + .5)


def file_at(base, value):
    require(isinstance(value, str) and value, "W planie brakuje nazwy pliku, np. w polu source")
    p = (base / Path(value).expanduser()).resolve()
    require(p.is_file(), f"Nie ma pliku {p}. Sprawdź nazwę i folder")
    return p


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except UnicodeDecodeError:
        raise ValueError(f"Zapisz plik {path.name} w kodowaniu UTF-8")
    except json.JSONDecodeError as e:
        raise ValueError(f"Plik {path.name} nie jest poprawnym JSON-em. Sprawdź wiersz {e.lineno}, "
                         f"znak {e.colno}. Plik ma zawierać sam plan, od {{ do }} ({e.msg})")


def rgb(value, field):
    try:
        color = ImageColor.getrgb(value)
    except (ValueError, AttributeError, TypeError):
        color = ()
    require(len(color) == 3, f"Kolor {value!r} w polu {field} jest niepoprawny. Podaj np. #FFC66A")
    return color


def check_image(path):
    try:
        with Image.open(path) as im:
            im.verify()
    except (OSError, SyntaxError, Image.DecompressionBombError):
        raise ValueError(f"Nie można odczytać obrazu {path}. Zapisz go ponownie jako PNG lub JPG, "
                         "a bardzo duży zmniejsz")


@lru_cache(maxsize=128)
def probe(path):
    try:
        raw = sp.check_output([
            "ffprobe", "-v", "error", "-protocol_whitelist", "file,pipe",
            "-show_entries", "stream=codec_type,width,height,duration,nb_frames:format=duration",
            "-of", "json", str(path)])
    except sp.CalledProcessError:
        raise ValueError(f"Nie można odczytać pliku {path}. Jest uszkodzony, niepełny "
                         "albo nie jest nagraniem")
    return json.loads(raw)


def tracks(path, kind):
    return [s for s in probe(path)["streams"] if s["codec_type"] == kind]


def clip_length(path):
    v = tracks(path, "video")
    require(v, f"Plik {path} nie zawiera obrazu")
    length = v[0].get("duration") or probe(path)["format"].get("duration")
    require(length, f"Nie można ustalić długości pliku {path}. Nagranie zapisz ponownie jako MP4, "
                    "a zdjęcie jako PNG lub JPG")
    return float(length)


def validate_keys(obj, allowed):
    require(isinstance(obj, dict), "Plan i każda scena muszą być obiektem JSON w nawiasach { }")
    extra = set(obj) - set(allowed.split())
    require(not extra, f"Nieznane pola w planie: {', '.join(sorted(extra))}")


def profile_dir(name):
    """Local assets are opt-in. An explicit asset root never falls back to another."""
    root = os.environ.get("REEL_ASSETS_DIR")
    if root:
        return Path(root).expanduser().resolve() / name
    portable = Path.home() / "reel-assets" / name
    legacy = Path.home() / ".codex" / "reel-assets" / name
    return legacy if not portable.exists() and legacy.is_dir() else portable


def read_plan(path):
    base = path.parent
    plan = read_json(path)
    validate_keys(plan, "profile logo music music_db outro outro_start accent gradient caption_y scenes captions")
    profile = plan.get("profile", "neutral")
    require(isinstance(profile, str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", profile),
            "Nazwa profilu może zawierać małe litery ASCII, cyfry i łączniki")
    kit = None
    if profile != "neutral":
        kit = profile_dir(profile)
        require(kit.is_dir(), f"Nie ma katalogu profilu {kit}")
        if (kit / "profile.json").is_file():
            defaults = read_json(kit / "profile.json")
            validate_keys(defaults, "accent gradient music_db outro_start caption_y")
            for key, value in defaults.items():
                if key != "outro_start" or "outro" not in plan:
                    plan.setdefault(key, value)
    for key, name in [("logo", "logo.png"), ("music", "music.mp3"), ("outro", "outro.mov")]:
        if kit and key not in plan and (kit / name).is_file():
            plan[key] = str(kit / name)
        if plan.get(key) is not None:
            plan[key] = file_at(base, plan[key])
    if plan.get("logo"):
        check_image(plan["logo"])
        with Image.open(plan["logo"]) as im:
            lo, hi = im.convert("RGBA").getchannel("A").getextrema()
            require(lo == 0 and hi > 0,
                    "Logo musi być plikiem PNG z przezroczystym tłem")
    if plan.get("music"):
        require(tracks(plan["music"], "audio"), f"Plik {plan['music']} nie zawiera dźwięku")
    db = plan.get("music_db", -20)
    require(type(db) in (float, int) and -80 <= db <= 0, "music_db musi być liczbą od -80 do 0")
    plan["accent"] = rgb(plan.get("accent", "#86e6cf"), "accent")
    stops = plan.get("gradient", ["#283849", "#172735", "#10212b", "#08121e"])
    require(isinstance(stops, list) and len(stops) == 4, "Pole gradient musi zawierać cztery kolory")
    plan["gradient"] = [rgb(c, "gradient") for c in stops]
    y = plan.setdefault("caption_y", 1380)
    require(type(y) is int and 80 <= y <= H-80, f"caption_y musi być liczbą całkowitą od 80 do {H-80}")
    scenes = plan.get("scenes")
    require(isinstance(scenes, list) and scenes, "Plan musi zawierać co najmniej jedną scenę w polu scenes")
    for s in scenes:
        validate_keys(s, "source start end layout media media_start label icon focus mute")
    if plan.get("outro"):
        start = plan.get("outro_start", 0)
        scenes.append({"source": str(plan["outro"]), "start": start, "outro": True})
    n, clock = 0, 0
    for s in scenes:
        p = s["source"] = file_at(base, s.get("source"))
        require(p.suffix.lower() not in STILLS, f"Pole source wymaga nagrania. Zdjęcie {p.name} podaj w polu media")
        start = s["start"] = seconds(s.get("start", 0))
        length = clip_length(p)
        end = seconds(s.get("end", length))
        require(start < end <= length + .04, f"Zakres od {start} do {end} s nie pasuje do pliku {p.name}, który trwa {length:.3f} s")
        # Round the running time, so that short cuts do not drift away from the captions.
        clock += end - start
        s["frames"] = to_frames(clock) - n
        require(s["frames"] > 0, f"Scena od {start} do {end} s z pliku {p.name} jest krótsza niż jedna klatka")
        s["offset"] = n
        n += s["frames"]
        layout = s.setdefault("layout", "full")
        require(layout in ("full", "split", "insert"), "Pole layout przyjmuje full, split lub insert")
        require((layout != "full") == bool(s.get("media")), "Układy split i insert wymagają pola media, a układ full go nie przyjmuje")
        require(type(s.get("mute", False)) is bool, "Pole mute przyjmuje true lub false")
        focus = s.setdefault("focus", [.5, .5])
        require(isinstance(focus, list) and len(focus) == 2 and
                all(type(v) in (float, int) and 0 <= v <= 1 for v in focus), "Pole focus wymaga dwóch liczb od 0 do 1")
        if s.get("media"):
            m = s["media"] = file_at(base, s["media"])
            t = s["media_start"] = seconds(s.get("media_start", 0))
            if m.suffix.lower() not in STILLS:
                require(t + s["frames"]/FPS <= clip_length(m) + .05, f"Materiał {m.name} jest za krótki na całą scenę")
            else:
                require(not t, f"Usuń media_start, bo {m.name} jest zdjęciem")
                check_image(m)
        label = s.get("label")
        require(not label or isinstance(label, str) and len(label.splitlines()) == 1,
                "Etykieta label musi być tekstem w jednym wierszu")
        if s.get("icon"):
            require(s.get("label"), "Ikona icon wymaga etykiety label")
            s["icon"] = file_at(base, s["icon"])
            check_image(s["icon"])
    body = n - (scenes[-1]["frames"] if scenes[-1].get("outro") else 0)
    caps, previous = [], 0
    entries = plan.get("captions", [])
    require(isinstance(entries, list) and all(isinstance(c, list) and len(c) == 3 for c in entries),
            'Każdy napis w captions zapisz jako [początek, koniec, "tekst"]')
    for a, b, text in entries:
        a, b = to_frames(seconds(a)), to_frames(seconds(b))
        require(isinstance(text, str) and text.replace("*", "").strip()
                and len(text.splitlines()) == 1, "Napis musi być niepustym tekstem w jednym wierszu")
        require(previous <= a < b <= body, f"Napis „{text}” nakłada się na poprzedni, ma zły czas "
                                           f"lub kończy się po {body/FPS:.2f} s, czyli po filmie")
        caps.append((a, b, text))
        previous = b
    plan.update(captions=caps, body=body, total=n)
    return plan


def input_args(path, start):
    return ["-protocol_whitelist", "file,pipe", "-ss", f"{start:.6f}", "-i", str(path)]


@contextlib.contextmanager
def video(path, start, count, size, focus=(.5, .5), contain=False):
    """Decode a local visual source, without its audio. Preserve display aspect."""
    w, h = size
    if path.suffix.lower() in STILLS:
        with Image.open(path) as raw:
            still = ImageOps.exif_transpose(raw).convert("RGB")
            img = ImageOps.pad(still, size, color="#17191f") if contain else ImageOps.fit(still, size)
        yield lambda: img.copy()
        return
    fit = "decrease" if contain else "increase"
    box = (f"pad={w}:{h}:(ow-iw)/2:(oh-ih)/2:color=0x17191f" if contain else
           f"crop={w}:{h}:(iw-ow)*{focus[0]}:(ih-oh)*{focus[1]}")
    filters = (f"fps={FPS},scale=round(iw*sar):ih,scale={w}:{h}:force_original_aspect_ratio={fit}:"
               f"force_divisible_by=2,{box},setsar=1,tpad=stop_mode=clone:stop=3")
    cmd = FF + input_args(path, start) + [
        "-map", "0:v:0", "-an", "-vf", filters, "-frames:v", str(count),
        "-pix_fmt", "rgb24", "-threads", "2", "-f", "rawvideo", "pipe:1"]
    proc = sp.Popen(cmd, stdout=sp.PIPE)

    def decode():
        data = proc.stdout.read(w*h*3)
        require(len(data) == w*h*3, f"Obraz w pliku {path} kończy się przed końcem sceny. Skróć scenę")
        return Image.frombytes("RGB", size, data)

    try:
        yield decode
        require(proc.wait() == 0, f"Nie udało się odczytać obrazu z pliku {path}")
    finally:
        proc.stdout.close()
        if proc.poll() is None:
            proc.kill()
            proc.wait()


@lru_cache(maxsize=64)
def font(size, emphasis=False):
    face = "librebaskerville" if emphasis else "montserrat"
    f = ImageFont.truetype(str(ASSETS / (face + ".ttf")), size)
    f.set_variation_by_axes([600 if emphasis else 680])
    return f


def check_glyphs(text, emphasis=False):
    """A missing glyph is drawn as an empty box, so compare each one with that box."""
    f = font(49, emphasis)
    box = bytes(f.getmask("\uffff"))
    for char in text:
        require(bytes(f.getmask(char)) != box,
                f"Font nie ma znaku {char} z tekstu „{text}”. Usuń ten znak, np. emoji")


def caption(text, accent):
    """Render one complete phrase once, including inline emphasized words."""
    require(text.count("*") % 2 == 0, f"Brakuje drugiej gwiazdki w napisie „{text}”")
    parts = text.split("*")
    for j, part in enumerate(parts):
        check_glyphs(part, bool(j % 2))
    size = 68
    while True:
        spans = [(word, font(size, bool(j % 2)), accent if j % 2 else "white")
                 for j, word in enumerate(parts) if word]
        width = sum(f.getlength(word) for word, f, _ in spans)
        if width <= 900:
            break
        size -= 2
        require(size >= 42, f"Podziel zbyt długi napis „{text}”")
    im = Image.new("RGBA", (round(width)+42, 140))
    draw = ImageDraw.Draw(im)
    x = 21
    for word, f, color in spans:
        draw.text((x, 93), word, font=f, fill=color, anchor="ls",
                  stroke_width=4, stroke_fill="#11131afa")
        x += f.getlength(word)
    return im


def badge(s):
    if not s.get("label"):
        return None
    f = font(49)
    text = s["label"]
    check_glyphs(text)
    width = math.ceil(f.getlength(text)) + (145 if s.get("icon") else 78)
    require(width <= 940, f"Skróć etykietę „{text}”")
    im = Image.new("RGBA", (width, 102))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, width-1, 101), 50, fill="#191b21", outline="#55515a", width=2)
    if s.get("icon"):
        icon = ImageOps.contain(Image.open(s["icon"]).convert("RGBA"), (62, 62))
        im.alpha_composite(icon, (63-icon.width//2, 51-icon.height//2))
    d.text((106 if s.get("icon") else 39, 49), text, font=f, fill="white", anchor="lm")
    return im


def place(img, tile, y, age):
    if age < 5:
        zoom = (0.90, 0.97, 1.02, 1.015, 1.006)[age]
        tile = tile.resize((round(tile.width*zoom), round(tile.height*zoom)), Image.Resampling.BICUBIC)
    img.paste(tile, ((W-tile.width)//2, y-tile.height//2), tile)


def picture(plan, encoder):
    logo = None
    if plan.get("logo"):
        art = Image.open(plan["logo"]).convert("RGBA")
        art = art.crop(art.getchannel("A").getbbox())
        logo = ImageOps.contain(art, (106, 106), method=Image.Resampling.LANCZOS)
    grad = Image.new("RGB", (1, 4))
    grad.putdata(plan["gradient"])
    wall = grad.resize((W, H//2), Image.Resampling.BICUBIC)
    mask = Image.new("L", (948, 600))
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, 947, 599), 34, fill=255)
    cues = iter(plan["captions"])
    cue = next(cues, None)
    phrase = None
    for s in plan["scenes"]:
        print(f'{s["offset"]/FPS:6.2f}s  {s["layout"]}  {s["source"].name}', flush=True)
        split = s["layout"] == "split"
        title = badge(s)
        count = s["frames"]
        with contextlib.ExitStack() as stack:
            if s["layout"] != "insert":
                host = stack.enter_context(video(s["source"], s["start"], count,
                                                (W, H//2 if split else H), s["focus"]))
            if s.get("media"):
                media = stack.enter_context(video(s["media"], s["media_start"], count,
                                                 mask.size if split else (W, H), contain=split))
            for j in range(count):
                frame = s["offset"] + j
                if split:
                    im = Image.new("RGB", (W, H))
                    im.paste(host(), (0, 0))
                    im.paste(wall, (0, H//2))
                    im.paste(media(), (66, 1196 if title else 1112), mask)
                elif s["layout"] == "insert":
                    im = media()
                else:
                    im = host()
                if title:
                    place(im, title, 1097 if split else 225, j)
                if cue and frame >= cue[1]:
                    cue = next(cues, None)
                    phrase = None
                if cue and cue[0] <= frame < cue[1]:
                    if phrase is None:
                        phrase = caption(cue[2], plan["accent"])
                    place(im, phrase, 897 if split else plan["caption_y"], frame-cue[0])
                if logo and not s.get("outro"):
                    im.paste(logo, (16, H-16-logo.height), logo)
                try:
                    encoder.write(im.tobytes())
                except OSError:
                    raise ValueError("FFmpeg przerwał zapis filmu. Przeczytaj komunikat powyżej, sprawdź "
                                     "wolne miejsce na dysku i obsługę libx264 w FFmpeg")


def quiet(pcm):
    """True below -40 dBFS, so also for digital silence."""
    samples = array.array("h", pcm.read_bytes())
    return max(max(samples), -min(samples)) < 328


def soundtrack(plan, temp):
    bed = temp / "speech.pcm"
    # Python and child FFmpeg processes share the same file offset on short cuts.
    with bed.open("wb", buffering=0) as track:
        for s in plan["scenes"]:
            samples = s["frames"] * SAMPLES
            if s.get("mute") or not tracks(s["source"], "audio"):
                for pos in range(0, samples, RATE):
                    track.write(bytes(min(samples-pos, RATE)*4))
                continue
            fade = max(0, samples / RATE - .009)
            filt = (f"aresample={RATE}:async=1:first_pts=0,apad,atrim=end_sample={samples},"
                    f"afade=t=in:d=0.005,afade=t=out:st={fade}:d=0.009")
            sp.run(FF + input_args(s["source"], s["start"]) +
                   ["-map", "0:a:0", "-vn", "-af", filt, "-ac", "2", "-ar", str(RATE),
                    "-f", "s16le", "pipe:1"], stdout=track, check=True)
    require(bed.stat().st_size == plan["total"] * SAMPLES * 4, "Dźwięk ma inną długość niż plan")
    cmd = FF + ["-f", "s16le", "-ac", "2", "-ar", str(RATE), "-i", str(bed)]
    filt = "[0:a]"
    if plan.get("music"):
        end = plan["body"]/FPS
        cmd += ["-stream_loop", "-1"] + input_args(plan["music"], 0)
        filt = (f"[1:a]aresample={RATE},atrim=end_sample={plan['body']*SAMPLES},"
                f"asetpts=PTS-STARTPTS,volume={float(plan.get('music_db', -20))}dB,"
                f"afade=t=out:st={max(end-.55,0)}:d={min(end,.55)}[music];"
                "[0:a][music]amix=inputs=2:duration=first:normalize=0,")
    short = plan["total"] < 3*FPS and not plan.get("music") and quiet(bed)
    if short:
        # loudnorm returns NaN for less than 3 s of silence and the AAC encoder rejects it.
        filt += f"apad=whole_len={RATE*7//2},"
    # FFmpeg 4 cannot guess the channel layout of raw PCM behind loudnorm.
    filt += f"loudnorm=I=-15:TP=-1.5:LRA=9,aresample={RATE},aformat=channel_layouts=stereo"
    if short:
        filt += f",atrim=end_sample={plan['total']*SAMPLES}"
    filt += "[a]"
    sp.run(cmd + ["-filter_complex", filt, "-map", "[a]", "-c:a", "aac",
                  "-b:a", "256k", "-ar", str(RATE), str(temp/"mix.m4a")], check=True)


def render(plan, output):
    output.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=output.parent.resolve()) as tmp:
        temp = Path(tmp)
        soundtrack(plan, temp)
        movie = temp / "result.mp4"
        cmd = FF + ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                    "-r", str(FPS), "-i", "pipe:0", "-i", str(temp/"mix.m4a"),
                    "-map", "0:v", "-map", "1:a", "-vf", "scale=out_color_matrix=bt709",
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "16", "-preset", "veryfast",
                    "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
                    "-c:a", "copy", "-movflags", "+faststart", str(movie)]
        proc = sp.Popen(cmd, stdin=sp.PIPE)
        try:
            picture(plan, proc.stdin)
        finally:
            with contextlib.suppress(OSError):
                proc.stdin.close()
            status = proc.wait()
        require(status == 0, "Nie udało się zapisać obrazu filmu")
        video_info = tracks(movie, "video")[0]
        require(int(video_info["nb_frames"]) == plan["total"], "W gotowym filmie brakuje klatek")
        require(abs(float(tracks(movie, "audio")[0]["duration"]) - plan["total"]/FPS) < .05,
                "Obraz i dźwięk mają różną długość")
        sp.run(FF + ["-xerror", "-i", str(movie), "-f", "null", "-"], check=True)
        with movie.open("rb") as source, output.open("xb") as target:
            shutil.copyfileobj(source, target)


def main():
    # A redirected Windows console may lack letters or symbols used in file names.
    sys.stdout.reconfigure(errors="backslashreplace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("output", nargs="?", type=Path, help="Omit to validate only")
    args = parser.parse_args()
    require(shutil.which("ffmpeg") and shutil.which("ffprobe"), "Brakuje programu ffmpeg lub ffprobe. Zainstaluj FFmpeg i otwórz nowe okno terminala")
    require(args.plan.is_file(), f"Nie ma pliku planu {args.plan}. Sprawdź nazwę i folder")
    plan = read_plan(args.plan.resolve())
    for s in plan["scenes"]:
        badge(s)
    for _, _, text in plan["captions"]:
        caption(text, plan["accent"])
    print(f"Body {plan['body']/FPS:.3f}s, total {plan['total']/FPS:.3f}s, {plan['total']} frames")
    if args.output:
        require(args.output.suffix.lower() == ".mp4", "Nazwa filmu musi kończyć się na .mp4")
        require(not args.output.exists(), f"Plik {args.output} już istnieje. Podaj nową nazwę filmu")
        render(plan, args.output)
        print(f"Verified {args.output}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit("Przerwano")
    except sp.CalledProcessError as e:
        sys.exit(f"Błąd: program {e.cmd[0]} nie wykonał zadania. Przeczytaj komunikat powyżej")
    except (ValueError, OSError) as e:
        sys.exit(f"Błąd: {e}")

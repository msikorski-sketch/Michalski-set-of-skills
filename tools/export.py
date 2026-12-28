"""Build chat text from SKILL.md and optionally package a clean Git revision."""
import argparse
import json
import re
import subprocess
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = {"plugin.json", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
             ".agents/plugins/marketplace.json"}
REFERENCE = re.compile(r"\[([^\]]+)\]\((references/[^)\n]+\.md)\)")
INTRO = """Skorzystaj z poniższej procedury w moim zadaniu. Dostosuj wynik do możliwości
tej rozmowy. Jeśli nie podałem jeszcze zadania, zapytaj krótko o cel i materiały.
Przykłady w instrukcji ilustrują format. Dane do pracy podam osobno.
"""


def chat_text(skill):
    source = (skill / "SKILL.md").read_text(encoding="utf-8-sig")
    match = re.match(r"---\n(.*?)\n---\n(.*)", source, re.S)
    if not match or not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", skill.name) or len(skill.name) > 64:
        raise ValueError(f"Check skill name and frontmatter: {skill}")
    header, body = match.groups()
    if not re.search(rf"^name: {re.escape(skill.name)}$", header, re.M) or not re.search(
            r"^description: \S.{0,1023}$", header, re.M):
        raise ValueError(f"Check name and single-line description: {skill}")
    sections = {}

    def inline_reference(link):
        dest = (skill / link[2]).resolve()
        if not dest.is_relative_to((skill / "references").resolve()):
            raise ValueError(f"Reference outside skill: {link[2]}")
        if dest not in sections:
            sections[dest] = dest.read_text(encoding="utf-8-sig").strip()
        return link[1] + " (zobacz załącznik poniżej)"

    main = REFERENCE.sub(inline_reference, body.strip())
    return "\n\n".join([INTRO.strip(), main, *sections.values()]) + "\n"


def check_manifests():
    docs = {name: json.loads((ROOT / name).read_text(encoding="utf-8")) for name in MANIFESTS}
    plugin = docs["plugin.json"]
    claude = docs[".claude-plugin/plugin.json"]
    for field in ("name", "version", "description"):
        if plugin[field] != claude[field]:
            raise ValueError(f"Different plugin {field} in the two manifests")
    for name in sorted(MANIFESTS):
        if not name.endswith("/marketplace.json"):
            continue
        market = docs[name]
        entry, = market["plugins"]
        source = entry["source"]
        if market["name"] != "michalski-skills" or entry["name"] != plugin["name"]:
            raise ValueError(f"Check plugin identity in {name}")
        if source not in ("./", {"source": "local", "path": "./"}):
            raise ValueError(f"Check plugin root in {name}")
    print(f"OK: {plugin['name']} {plugin['version']}")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)


def package(skills):
    if git("status", "--porcelain", "--untracked-files=normal").strip():
        raise SystemExit("Commit changes before packaging, or build from a clean checkout.")
    out = ROOT / "dist"
    out.mkdir(exist_ok=True)
    # Package only versioned, explicitly selected types. Never copy a working directory.
    files = git("ls-tree", "-r", "--name-only", "-z", "HEAD").decode("utf-8").split("\0")
    selected = {}
    for name in filter(None, files):
        p = Path(name)
        if (p.parts[0] not in {"skills", "chat", "examples", "tests", "docs", "tools"}
                and name not in MANIFESTS and name not in {"README.md", "LICENSE"}):
            continue
        if name != "LICENSE" and p.suffix.lower() not in {".md", ".txt", ".py", ".json", ".ttf", ".yaml", ".yml"}:
            raise ValueError(f"Review this file before adding its type: {name}")
        selected[name] = git("show", f"HEAD:{name}")

    def write_zip(name, prefix="", folder=""):
        target = out / (name + ".zip")
        with ZipFile(target, "w") as archive:
            for path, data in selected.items():
                if path.startswith(prefix):
                    info = ZipInfo(folder + path.removeprefix(prefix))
                    info.external_attr = 0o100644 << 16
                    archive.writestr(info, data, compress_type=ZIP_DEFLATED)
            if prefix and "LICENSE" in selected:
                archive.writestr(folder + "LICENSE", selected["LICENSE"], compress_type=ZIP_DEFLATED)
        print(target)

    write_zip("Michalski-set-of-skills", folder="Michalski-set-of-skills/")
    for skill in skills:
        write_zip(skill.name, prefix=f"skills/{skill.name}/", folder=skill.name + "/")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="Verify committed chat text without writing")
    mode.add_argument("--pack", action="store_true", help="Check texts and build ZIP files from HEAD")
    args = parser.parse_args()
    check_manifests()
    skills = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
    if not skills:
        raise SystemExit("Missing skills")
    for skill in skills:
        path = ROOT / "chat" / (skill.name + ".txt")
        expected = chat_text(skill)
        if args.check or args.pack:
            if not path.is_file() or path.read_text(encoding="utf-8") != expected:
                raise SystemExit(f"Run python tools/export.py to refresh {path.name}")
        else:
            path.parent.mkdir(exist_ok=True)
            path.write_text(expected, encoding="utf-8", newline="\n")
        print(f"OK: {skill.name}")
    if args.pack:
        package(skills)


if __name__ == "__main__":
    main()

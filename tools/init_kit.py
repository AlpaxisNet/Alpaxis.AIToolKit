# Writes the alpaxiskit.json of a project: it marks the project as Alpaxis and tells the tools where the game files are.
# Usage:   python init_kit.py            in the folder of the project
#          python init_kit.py --not-alpaxis    remembers that the project is not Alpaxis
# Manual:  docs/tools/README.md. Needs only Python.
import argparse
import json
import os
import re
import sys
import time
from pathlib import Path

FILE = "alpaxiskit.json"
START, END = "<!-- alpaxis-kit -->", "<!-- /alpaxis-kit -->"
RULE = f"""{START}
## Alpaxis AI ToolKit

This is an Alpaxis project (`alpaxiskit.json`). **Your first step in every task about GS2 scripts, levels, tilesets, animations or particles is to load the matching skill of the Alpaxis AI ToolKit**, also when the task is small or asks for "only the code": `gs2-scripting`, `alpaxis-levels`, `alpaxis-tilesets`, `alpaxis-animations` or `alpaxis-particles`. Then look up every function and event that you use in the documentation the skill names.

GS2 written from memory is usually wrong: it looks like JavaScript, but names and parameters differ. If the skills are not installed, say so and point the user to https://github.com/AlpaxisNet/Alpaxis.AIToolKit
{END}
"""
SKIP = {"node_modules", "logs", "accounts", "script_bytecode", "docs", "build", "dist", "library", "__pycache__"}
GAME = {".gani", ".gmap", ".nw", ".graal", ".zelda", ".apx", ".apm", ".apa", ".apt", ".a3d"}
SCRIPTS = {".gs2", ".gs", ".txt", ""}
CALL = re.compile(r'\baddtiledef\s*\(\s*"([^"\n]+\.\w+)"\s*,\s*"([^"\n]*)"\s*,\s*(-?\d+)\s*\)', re.I)


def scan(base, seconds=25):
    """The folders with game files, the addtiledef calls of the scripts, and the first folder with names files."""
    folders, tiledefs, names, end = [], [], None, time.monotonic() + seconds
    for here, below, files in os.walk(base):
        below[:] = sorted(d for d in below if d.lower() not in SKIP and not d.startswith("."))
        folder = Path(here)
        if folder.name.lower() == "tilenames" and names is None:
            names = folder.relative_to(base).as_posix()
        for file in files:
            kind = Path(file).suffix.lower()
            if kind in GAME and folder not in folders:
                folders.append(folder)
            if kind in SCRIPTS:
                try:
                    if (folder / file).stat().st_size > 500_000:
                        continue
                    text = (folder / file).read_text("utf-8", "replace")
                except OSError:
                    continue
                for image, prefix, number in CALL.findall(re.sub(r"//[^\n]*", "", text)):
                    row = [image, prefix, int(number)]
                    if row not in tiledefs:
                        tiledefs.append(row)
        if time.monotonic() > end:
            print("note: the project is large, not all of it was read; look at the file", file=sys.stderr)
            break
    return folders, tiledefs, names


def settings(base):
    folders, tiledefs, names = scan(base)
    roots = [n for n in ("world", "levels") if (base / n).is_dir()]
    for folder in folders:
        parts = folder.relative_to(base).parts
        top = parts[0] if parts else "."
        if top not in roots:
            roots.append(top)
    if "." in roots:  # game files beside the settings: the project itself is the root
        roots = ["."]
    data = {"alpaxis": True}
    if roots:
        data["roots"] = roots
    if tiledefs:
        data["tiledefs"] = tiledefs
    data["tilenames"] = names or "tilenames"
    return data


def show(data):
    return "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in data.items()) + "\n}\n"


def add_rule(base):
    """The same rule for assistants without a start hook: nearly all of them read AGENTS.md."""
    path = base / "AGENTS.md"
    old = path.read_bytes().decode("utf-8") if path.exists() else ""
    if START in old:
        return print(f"{path}: has the rule already")
    line = "\r\n" if "\r\n" in old else "\n"
    gap = "" if not old else line if old.endswith("\n") else line * 2
    path.write_bytes((old + gap + RULE.replace("\n", line)).encode("utf-8"))
    print(f"{path}: rule added at the end")


def main():
    cli = argparse.ArgumentParser(description="Write the alpaxiskit.json of a project.", allow_abbrev=False)
    cli.add_argument("folder", nargs="?", default=".", help="the project (default: the current folder)")
    cli.add_argument("--not-alpaxis", action="store_true", help="remember that this project is not Alpaxis")
    cli.add_argument("--agents", action="store_true", help="also add a short rule to AGENTS.md, for Codex and other assistants")
    cli.add_argument("--print", action="store_true", dest="only_show", help="show the settings, write nothing")
    args = cli.parse_args()
    base = Path(args.folder).resolve()
    if not base.is_dir():
        sys.exit(f"folder not found: {base}")
    path, old = base / FILE, {}
    if path.exists():
        try:
            old = json.loads(path.read_text("utf-8-sig"))
        except ValueError as error:
            sys.exit(f"{path}: not valid JSON: {error}. It was not changed.")
        if not isinstance(old, dict):
            sys.exit(f"{path}: expected an object. It was not changed.")
    # What is already in the file stays; only missing words are added.
    data = {**old, "alpaxis": False} if args.not_alpaxis else {**settings(base), **old, "alpaxis": True}
    if not args.only_show and data != old:
        path.write_text(show(data), "utf-8")
    print(f"{path}: " + ("not written" if args.only_show else "no change" if data == old else "changed" if old else "written"))
    print(show(data), end="")
    if args.agents and not args.not_alpaxis and not args.only_show:
        add_rule(base)


if __name__ == "__main__":
    main()

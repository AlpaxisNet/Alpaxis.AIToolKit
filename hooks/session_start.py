# Says at the start of a session whether this project is for Alpaxis. For Claude Code, Codex and others with the same hooks.
#   yes    an alpaxiskit.json is here or in a folder above (unless it has "alpaxis": false)
#   maybe  something looks like GS2 or Alpaxis: the assistant asks the user once
#   no     nothing looks like it: the kit is left alone
import json
import os
import re
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKIP = {"node_modules", "library", "logs", "dist", "build"}
RULES = re.compile(rb"\b(alpaxis|gs2)\b", re.I)
SCRIPT = re.compile(rb"^\s*//#CLIENTSIDE|\AGLEVNW", re.I | re.M)


def looks_like_it(base, seconds=3):
    end = time.monotonic() + seconds
    for here, below, files in os.walk(base):
        depth = len(Path(here).relative_to(base).parts)
        below[:] = [] if depth >= 3 else [d for d in below if d.lower() not in SKIP and not d.startswith(".")]
        for file in files:
            kind = os.path.splitext(file)[1].lower()
            if kind in (".gs2", ".gmap", ".gani", ".apx", ".apm", ".apa", ".apt", ".a3d"):
                return True
            if kind in (".txt", ".gs", ".nw", ""):  # scripts are often saved as .txt
                try:
                    path = os.path.join(here, file)
                    if os.path.getsize(path) < 600_000 and SCRIPT.search(Path(path).read_bytes()):
                        return True
                except OSError:
                    pass
            if time.monotonic() > end:
                return False
    return False


def state(base):
    rules = False
    for folder in (base, *base.parents):
        settings = folder / "alpaxiskit.json"
        if settings.is_file():
            try:
                data = json.loads(settings.read_text("utf-8-sig"))
            except (ValueError, OSError):
                data = {}
            return "other-project" if isinstance(data, dict) and data.get("alpaxis") is False else "alpaxis-project"
        for name in ("CLAUDE.md", "AGENTS.md"):
            if folder != Path.home() and (folder / name).is_file():
                rules = rules or bool(RULES.search((folder / name).read_bytes()))
    return "maybe-alpaxis" if rules or looks_like_it(base) else "other-project"


if __name__ == "__main__":
    note = (HERE / f"{state(Path(os.environ.get('CLAUDE_PROJECT_DIR') or '.').resolve())}.md").read_text("utf-8")
    sys.stdout.buffer.write(note.replace("__KIT__", HERE.parent.as_posix()).encode("utf-8"))

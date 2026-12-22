# Where the tools look for game files. Settings come from an alpaxiskit.json in the project.
# Manual: docs/tools/README.md.
import json
import os
import sys
from pathlib import Path

FILE = "alpaxiskit.json"


def find_config():
    """ALPAXISKIT_CONFIG, or the first alpaxiskit.json in the current folder and the folders above it."""
    named = os.environ.get("ALPAXISKIT_CONFIG")
    if named:
        path = Path(named).expanduser()
        if not path.is_file():
            sys.exit(f"ALPAXISKIT_CONFIG: file not found: {named}")
        return path.resolve()
    here = Path.cwd().resolve()
    return next((folder / FILE for folder in (here, *here.parents) if (folder / FILE).is_file()), None)


def read_config():
    path = find_config()
    if not path:
        return Path.cwd().resolve(), {}
    try:
        data = json.loads(path.read_text("utf-8-sig"))
    except ValueError as error:
        sys.exit(f"{path}: not valid JSON: {error}")
    if not isinstance(data, dict):
        sys.exit(f"{path}: expected an object with \"roots\" and so on")
    return path.parent, data


BASE, SETTINGS = read_config()


def place(text):
    path = Path(text).expanduser()
    return (path if path.is_absolute() else BASE / path).resolve()


def read_roots():
    """(folder, settings) for each root, in search order. A root can be a path, or an object with its own tile definitions."""
    listed = SETTINGS.get("roots")
    if listed is None:
        listed = [name for name in ("world", "levels") if (BASE / name).is_dir()]
    found = [(place(r), {}) if isinstance(r, str) else (place(r["path"]), r) for r in listed]
    if SETTINGS.get("client_roots", True):  # the files that the clients keep on this computer
        found.append((Path.home() / "Alpaxis" / "levels", {}))
    return found


ROOTS = read_roots()
DEFAULT_ROOTS = tuple(path for path, _ in ROOTS)
TILENAMES = place(SETTINGS.get("tilenames", "tilenames"))


def tiledef_settings(path):
    """The settings with the tile definitions of a file: those of its root, otherwise those of the project."""
    path = Path(path).resolve()
    for root, own in ROOTS:
        if any(key in own for key in ("tiledefs", "tiledefs_script", "tiledefs_file")) and path.is_relative_to(root):
            return own
    return SETTINGS

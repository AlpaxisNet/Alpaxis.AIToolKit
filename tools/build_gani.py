# Builds a .gani: from a sheet with a grid, from a folder of frames, or from a JSON recipe (also on top of another gani).
# Usage:   python build_gani.py --sheet demo_spark.png --cell 32x32 --single --wait 1 --loop
#          python build_gani.py --frames gani_frames/walk --title my_walk
#          python build_gani.py slash.json
# Manual:  docs/tools/ganis.md. Look at the result with render_gani.py.
import argparse
import json
import math
import re
import sys
from pathlib import Path

from PIL import Image

import render_gani
from render_gani import DEFAULT_ROOTS, DIRS, PARTS, TICK_MS, Assets, Gani

FIRST_ID = 1000  # above the numbers that the standard ganis use


def number(value):
    return f"{value:.4f}".rstrip("0").rstrip(".")


class Builder:
    def __init__(self):
        self.sprites, self.ids, self.effects, self.frames = [], {}, [], []
        self.head, self.flags, self.single = [], [], False

    def sprite(self, key, image, rect, effects=None):
        """A piece of an image; the same name is only written once."""
        if key in self.ids:
            raise ValueError(f"the sprite {key} exists twice")
        if not re.fullmatch(r"[^\s,\"]+", image):
            raise ValueError(f"the image name {image!r} must not have blanks, commas or quotes")
        if image not in PARTS and not re.fullmatch(r"(ATTR|PARAM)[1-9]\d*", image) and "." not in image:
            raise ValueError(f"{image} is neither a file name nor HEAD, BODY, ATTR1, PARAM1 ...")
        ident = self.ids[key] = FIRST_ID + len(self.ids)
        label = re.sub(r"[^\w .-]", " ", str(key))
        self.sprites.append(f"SPRITE {ident:4} {image:>15} {rect[0]:4} {rect[1]:4} {rect[2]:4} {rect[3]:4} {label}")
        effects = effects or {}
        if "color" in effects:
            color = [*effects["color"], 1][:4]
            self.effects.append(f"COLOREFFECT {ident} " + " ".join(map(number, color)))
        for field, word in (("zoom", "ZOOMEFFECT"), ("stretchx", "STRETCHXEFFECT"), ("stretchy", "STRETCHYEFFECT")):
            if field in effects:
                self.effects.append(f"{word} {ident} {number(effects[field])}")
        if "rotation" in effects:  # degrees, clockwise on the screen
            self.effects.append(f"ROTATEEFFECT {ident} {number(math.radians(effects['rotation']))}")
        if "mode" in effects:
            self.effects.append(f"EFFECTMODE {ident} {effects['mode']}")
            if effects["mode"] == 0 and not 0 < [*effects.get("color", ()), 1, 1, 1, 1][3] < 1:
                print(f"note: {key}: mode 0 only adds light when the alpha of color is between 0 and 1")

    def text(self):
        rows = ["GANI0001", *self.head, *self.sprites, *self.effects, "", *self.flags, "", "ANI"]
        for frame in self.frames:
            for line in frame["lines"]:
                rows.append(", ".join(f"{token:>4} {x:3} {y:3}" for token, x, y in line))
            rows += [f"PLAYSOUND {name}" for name in frame["sounds"]]
            if frame["wait"]:
                rows.append(f"WAIT {frame['wait']}")
            rows.append("")
        return "\r\n".join([*rows, "ANIEND"]) + "\r\n"


def set_flags(builder, options):
    for key, word in (("loop", "LOOP"), ("continuous", "CONTINUOUS"), ("single", "SINGLEDIRECTION"),
                      ("antialias", "ANTIALIAS"), ("rotateprojectile", "ROTATEPROJECTILE")):
        if options.get(key) and word not in builder.flags:
            builder.flags.append(word)
    if options.get("setbackto"):
        builder.flags = [f for f in builder.flags if not f.startswith("SETBACKTO")] + [f"SETBACKTO {options['setbackto']}"]
        if "LOOP" in builder.flags:
            print("note: a gani with loop never ends, so setbackto does nothing")
    builder.single = "SINGLEDIRECTION" in builder.flags


# ---------------------------------------------------------------- the three sources


def from_sheet(args):
    width, height = map(int, args.cell.lower().split("x"))
    with Image.open(args.sheet) as image:
        sheet = image.convert("RGBA")
    columns, rows = sheet.width // width, sheet.height // height
    if sheet.width % width or sheet.height % height:
        print(f"note: the sheet is {sheet.width}x{sheet.height}, not a multiple of {width}x{height}")
    builder, name = Builder(), Path(args.sheet).name
    set_flags(builder, vars(args))
    left, top = map(int, args.offset.split(",")) if args.offset else (24 - width // 2, 24 - height // 2)

    def filled(column, row):
        cell = sheet.crop((column * width, row * height, (column + 1) * width, (row + 1) * height))
        return cell.getchannel("A").getbbox() is not None

    if args.single:  # reading order, all rows
        cells = [[(c, r)] for r in range(rows) for c in range(columns) if filled(c, r)]
    else:
        order = args.rows.split(",")
        if sorted(order) != sorted(DIRS):
            raise ValueError("--rows takes up,left,down,right in the order of the sheet")
        if rows < 4:
            raise ValueError(f"4 directions need 4 rows, the sheet has {rows}; use --single for one direction")
        cells = [[(c, order.index(d)) for d in DIRS] for c in range(columns) if any(filled(c, r) for r in range(4))]
    for number_, group in enumerate(cells):
        line = []
        for column, row in group:
            key = f"frame {number_}" if args.single else f"{order[row]} {number_}"
            builder.sprite(key, name, (column * width, row * height, width, height))
            line.append([(builder.ids[key], left, top)])
        builder.frames.append({"lines": line, "sounds": [], "wait": args.wait})
    return builder, {}


def from_frames(args, title):
    """The reverse of render_gani.py: packs the frames into one sheet, without the empty border and without repeats."""
    folder = Path(args.frames)
    manifest = folder / "manifest.json"
    info = json.loads(manifest.read_text("utf-8")) if manifest.is_file() else {}
    if info.get("scale", 1) != 1:
        raise ValueError("these frames were rendered with --scale; render them again without it")
    origin = info.get("origin") or [0, 0]
    if args.offset:
        origin = [-int(v) for v in args.offset.split(",")]
    elif not info:
        print("note: no manifest.json, the top left of the frames is put at 0,0; use --offset to move it")
    groups = [d for d in DIRS if (folder / d).is_dir()]
    if groups and len(groups) != 4:
        raise ValueError("a gani has 1 or 4 directions; found " + ", ".join(groups))
    lists = [sorted((folder / d).glob("*.png")) for d in groups] or [
        sorted(p for p in folder.glob("*.png") if p.name != "sheet.png")]
    if not lists[0] or len({len(files) for files in lists}) != 1:
        raise ValueError("every direction needs the same number of frames: "
                         + ", ".join(f"{g or 'all'} {len(f)}" for g, f in zip(groups or [""], lists)))
    options = {"loop": info.get("loop"), "continuous": info.get("continuous"), "setbackto": info.get("setbackto")}
    options.update({k: v for k, v in vars(args).items() if k in options and v})
    options["single"] = not groups
    builder, image_name = Builder(), f"{title}.png"
    set_flags(builder, options)
    pieces, placed = {}, []
    for files in lists:
        line = []
        for file in files:
            with Image.open(file) as image:
                image = image.convert("RGBA")
            box = image.getchannel("A").getbbox() or (0, 0, 1, 1)
            cut = image.crop(box)
            pieces.setdefault((cut.size, cut.tobytes()), cut)
            line.append(((cut.size, cut.tobytes()), box[0] - origin[0], box[1] - origin[1]))
        placed.append(line)
    # Rows of pieces, the highest first.
    width = max(256, max(p.width for p in pieces.values()))
    x = y = row_height = 0
    spots = {}
    for key, cut in sorted(pieces.items(), key=lambda item: (-item[1].height, -item[1].width)):
        if x + cut.width > width:
            x, y, row_height = 0, y + row_height, 0
        spots[key] = (x, y)
        x, row_height = x + cut.width, max(row_height, cut.height)
    sheet = Image.new("RGBA", (width, y + row_height), (0, 0, 0, 0))
    names = {}
    for index, (key, cut) in enumerate(pieces.items()):
        sheet.paste(cut, spots[key])
        names[key] = f"piece {index}"
        builder.sprite(names[key], image_name, (*spots[key], *cut.size))
    timing = next(iter(info.get("directions", {}).values()), [])
    for index in range(len(lists[0])):
        ticks = round(timing[index]["ms"] / TICK_MS) if index < len(timing) else args.wait + 1
        sounds = [s for s in timing[index].get("sounds", [])] if index < len(timing) else []
        builder.frames.append({"lines": [[(builder.ids[names[line[index][0]]], *line[index][1:])] for line in placed],
                               "sounds": sounds, "wait": max(0, ticks - 1)})
    return builder, {image_name: sheet}


def take_base(builder, path):
    """Keeps the sprites, effects and frames of another gani. Its flags stay too, unless the recipe changes them."""
    base = Gani(path)
    if base.movie or base.has_script or not base.frames:
        raise ValueError(f"{base.name} is a movie, has a script or has no frames; it cannot be a base")
    for row in base.path.read_text("cp1252").splitlines():
        word = row.split(" ")[0]
        if word in ("SPRITE", "ATTACHSPRITE", "ATTACHSPRITE2", "COLOREFFECT", "ZOOMEFFECT", "ROTATEEFFECT",
                    "STRETCHXEFFECT", "STRETCHYEFFECT", "EFFECTMODE") or word.startswith(("DEFAULT", "LAYER")):
            builder.head.append(row.rstrip())
        elif word in ("LOOP", "CONTINUOUS", "SINGLEDIRECTION", "ANTIALIAS", "ROTATEPROJECTILE", "SETBACKTO"):
            builder.flags.append(row.rstrip())
        elif word == "ANI":
            break
    clash = [i for i in base.sprites if i >= FIRST_ID]
    if clash:
        builder.ids.update({("base", i): i for i in range(max(clash) - FIRST_ID + 1)})
    for frame in base.frames:
        builder.frames.append({"lines": [list(d) for d in frame.dirs], "sounds": list(frame.sounds), "wait": frame.wait})


def from_recipe(recipe, assets):
    builder = Builder()
    if "base" in recipe:
        name = recipe["base"].removesuffix(".gani") + ".gani"
        path = assets.find(name)
        if not path:
            raise ValueError(f"base animation not found: {name}")
        take_base(builder, path)
        for flag in ("loop", "continuous"):
            if recipe.get(flag) is False:
                builder.flags = [f for f in builder.flags if f != flag.upper()]
    set_flags(builder, recipe)
    if "layer" in recipe:
        builder.flags.append(f"LAYER {recipe['layer']}")
    for key, sprite in recipe.get("sprites", {}).items():
        if "grid" in sprite:  # one sprite for each cell: "key column row"
            width, height, columns, rows = sprite["grid"]
            left, top = sprite.get("at", (0, 0))
            for row in range(rows):
                for column in range(columns):
                    builder.sprite(f"{key} {column} {row}", sprite["image"],
                                   (left + column * width, top + row * height, width, height), sprite)
        else:
            builder.sprite(key, sprite["image"], sprite["rect"], sprite)
    sides = ("all",) if builder.single else DIRS
    for index, frame in enumerate(recipe.get("frames", [])):
        known = {"wait", "sound", "sounds", "all", *DIRS}
        if set(frame) - known:
            raise ValueError(f"frame {index}: unknown word {', '.join(sorted(set(frame) - known))}")
        if index == len(builder.frames):
            if "base" in recipe:
                raise ValueError(f"the base has {len(builder.frames)} frames, the recipe has more")
            builder.frames.append({"lines": [[] for _ in sides], "sounds": [], "wait": 0})
        target = builder.frames[index]
        for line, side in zip(target["lines"], sides):
            under, above = [], []
            for item in [*frame.get("all", []), *(frame.get(side, []) if side != "all" else [])]:
                key, x, y = item[:3]
                if key not in builder.ids and not re.fullmatch(r"(ATTR|PARAM)[1-9]\d*", key):
                    raise ValueError(f"frame {index}: unknown sprite {key}")
                (under if "under" in item[3:] else above).append((builder.ids.get(key, key), int(x), int(y)))
            line[:] = [*under, *line, *above]
            if not line:
                raise ValueError(f"frame {index}: {side} has no sprite; the client would drop the line")
        target["wait"] = frame.get("wait", target["wait"])
        target["sounds"] += frame.get("sounds", [frame["sound"]] if "sound" in frame else [])
    if not builder.frames:
        raise ValueError("the recipe has no frames")
    drawn = len(recipe.get("frames", []))
    if "base" in recipe and 0 < drawn < len(builder.frames):
        render_gani.warnings.append(f"the recipe draws on {drawn} of the {len(builder.frames)} frames of {recipe['base']}; "
                                    "the others show only the base")
    return builder, {}


def main():
    cli = argparse.ArgumentParser(description="Build a gani.", allow_abbrev=False)
    cli.add_argument("recipe", nargs="?", help="a JSON recipe")
    cli.add_argument("--sheet", metavar="IMAGE", help="a sheet: a column for each frame, a row for each direction")
    cli.add_argument("--cell", metavar="WxH", help="with --sheet: the size of a frame")
    cli.add_argument("--rows", default="up,left,down,right", help="with --sheet: the directions of the rows")
    cli.add_argument("--frames", metavar="FOLDER", help="pack a folder of frames, as render_gani.py writes them")
    cli.add_argument("--single", action="store_true", help="one direction")
    cli.add_argument("--wait", type=int, default=0, help="extra ticks of 50 ms for each frame (default 0)")
    cli.add_argument("--offset", metavar="X,Y", help="where the frame is drawn, in pixels from the position of the object")
    cli.add_argument("--loop", action="store_true")
    cli.add_argument("--continuous", action="store_true")
    cli.add_argument("--setbackto", metavar="GANI")
    cli.add_argument("--title", help="file name without .gani")
    cli.add_argument("--out", default=".", metavar="FOLDER")
    cli.add_argument("--force", action="store_true", help="overwrite files that exist")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    if sum(map(bool, (args.recipe, args.sheet, args.frames))) != 1 or bool(args.sheet) != bool(args.cell):
        cli.error("give a recipe, or --sheet with --cell, or --frames")
    try:
        recipe = json.loads(Path(args.recipe).read_text("utf-8")) if args.recipe else {}
        title = (args.title or recipe.get("title") or Path(args.recipe or args.sheet or args.frames).stem).lower()
        if not re.fullmatch(r"[a-z0-9_-]+", title):
            raise ValueError("the title takes only letters, digits, _ and -")
        assets = Assets([*args.root, *DEFAULT_ROOTS])
        builder, images = (from_sheet(args) if args.sheet else from_frames(args, title) if args.frames
                           else from_recipe(recipe, assets))
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    except (KeyError, IndexError, TypeError) as error:
        sys.exit(f"the recipe is not complete: {type(error).__name__} {error}")
    out = Path(args.out)
    target = out / f"{title}.gani"
    taken = [p.name for p in (target, *(out / n for n in images)) if p.exists()]
    if taken and not args.force:
        sys.exit(f"already there: {', '.join(taken)}. Use another --title or --force.")
    out.mkdir(parents=True, exist_ok=True)
    target.write_bytes(builder.text().encode("cp1252"))
    for name, image in images.items():
        image.save(out / name)
    # Read it back as the client does.
    check = Gani(target)
    for text in render_gani.warnings:
        print("note: " + text)
    if len(check.frames) != len(builder.frames):
        sys.exit(f"error: {len(builder.frames)} frames were written but the client reads {len(check.frames)}")
    missing = {s.source for s in check.sprites.values() if "." in s.source and not assets.find(s.source)
               and not (out / s.source).is_file() and not (args.sheet and Path(args.sheet).name == s.source)}
    print(f"{target.resolve()}: {len(check.frames)} frames, {'1 direction' if check.single else '4 directions'}, "
          f"{check.ticks * TICK_MS} ms" + "".join(f", image {n}" for n in images))
    for name in sorted(missing):
        print(f"note: image not found: {name}")


if __name__ == "__main__":
    main()

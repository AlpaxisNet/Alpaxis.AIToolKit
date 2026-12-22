# Catalogue of a tileset (type 0 or 1): numbered tiles, collision, use in levels; or an empty template to draw on.
# Usage:   python tileset_catalog.py pics1.png,0 --levels "town_*"
#          python tileset_catalog.py --template 1
# Manual:  docs/tools/tilesets.md.
import argparse
import collections
import fnmatch
import json
import sys
from pathlib import Path

import numpy
from PIL import Image, ImageDraw

from level_format import (DEFAULT_ROOTS, TILE, TYPE_COLORS, TYPE_NAMES, Assets, Level, Tileset, blocks, cell_tile,
                         tile_cell, tile_types)

ZOOM, MARGIN = 2, 24
SHEET = (128, 32)


def areas(kind):
    """The rectangles of equal type, widest first: (type, column, row, width, height)."""
    types, seen, found = tile_types(kind), set(), []
    at = lambda c, r: int(types[cell_tile(c, r)])  # noqa: E731
    for row in range(SHEET[1]):
        for column in range(SHEET[0]):
            if (column, row) in seen:
                continue
            value, width, height = at(column, row), 1, 1
            while column + width < SHEET[0] and at(column + width, row) == value and (column + width, row) not in seen:
                width += 1
            while row + height < SHEET[1] and all(
                    at(c, row + height) == value and (c, row + height) not in seen for c in range(column, column + width)):
                height += 1
            seen |= {(c, r) for c in range(column, column + width) for r in range(row, row + height)}
            found.append((value, column, row, width, height))
    return found


def legend(kind):
    used = sorted({int(t) for t in tile_types(kind)})
    return [(TYPE_COLORS.get(t, (255, 255, 255)), f"{t} {TYPE_NAMES.get(t, '?')}") for t in used]


def draw_legend(draw, entries, y):
    x = MARGIN
    for color, text in entries:
        draw.rectangle((x, y, x + 11, y + 11), fill=color)
        draw.text((x + 15, y), text, fill=(255, 255, 255))
        x += 28 + 6 * len(text)


def template(kind, folder):
    """Two pictures of 2048 x 512: the coloured guide, and a transparent sheet with the same size to draw on."""
    size = (SHEET[0] * TILE, SHEET[1] * TILE)
    guide = Image.new("RGB", size)
    draw = ImageDraw.Draw(guide)
    for value, column, row, width, height in areas(kind):
        left, top = column * TILE, row * TILE
        color = TYPE_COLORS.get(value, (255, 255, 255))
        draw.rectangle((left, top, left + width * TILE - 1, top + height * TILE - 1), fill=color, outline=(0, 0, 0))
        text = f"{value} {TYPE_NAMES.get(value, '?')}"
        if kind and width * TILE > 6 * len(text):
            ink = (0, 0, 0) if sum(color) > 380 else (255, 255, 255)
            draw.text((left + 3, top + 2), text, fill=ink)
    if kind:
        # Columns 1 to 15 of rows 0 to 3 are four animation steps, one per row.
        draw.rectangle((TILE, 0, 16 * TILE - 1, 4 * TILE - 1), outline=(255, 255, 0))
        draw.text((TILE + 80, 34), "animated: 1 row per step", fill=(255, 255, 0))
    for at in range(0, size[0], TILE):
        for y in range(0, size[1], TILE):
            draw.point((at, y), fill=(0, 0, 0))
    folder.mkdir(parents=True, exist_ok=True)
    names = f"tileset_type{kind}_guide.png", f"tileset_type{kind}_empty.png"
    for name in names:
        if (folder / name).exists():
            sys.exit(f"{folder / name} already exists")
    guide.save(folder / names[0])
    Image.new("RGBA", size, (0, 0, 0, 0)).save(folder / names[1])
    print(f"type {kind}: {folder.resolve() / names[0]}\n        {folder.resolve() / names[1]}")
    if kind:
        for value, column, row, width, height in areas(kind):
            print(f"  columns {column}-{column + width - 1}, rows {row}-{row + height - 1}: "
                  f"type {value}, {TYPE_NAMES.get(value, '?')}")


def usage(assets, pattern):
    """How often each tile is used, and beside which tiles."""
    names = sorted({f for index in assets.index for f in index if f.endswith(".nw") and fnmatch.fnmatch(f, pattern + "*")})
    count, right, below = collections.Counter(), collections.Counter(), collections.Counter()
    for name in names:
        try:
            level = Level.read(assets.find(name))
        except (ValueError, OSError) as error:
            print(f"  note: {error}")
            continue
        for grid in level.layers.values():
            count.update(grid[grid >= 0].tolist())
            for pairs, a, b in ((right, grid[:, :-1], grid[:, 1:]), (below, grid[:-1], grid[1:])):
                both = (a >= 0) & (b >= 0) & (a != b)
                pairs.update(zip(a[both].tolist(), b[both].tolist()))
    return names, count, right, below


def catalogue(tileset, folder, count, right, below):
    """Four pictures, one per 32 columns, and tiles.json."""
    folder.mkdir(parents=True, exist_ok=True)
    cell = TILE * ZOOM + 2
    solid = blocks(tileset.types)
    for part in range(4):
        image = Image.new("RGB", (MARGIN + 32 * cell, MARGIN + 32 * cell + 18), (40, 40, 40))
        draw = ImageDraw.Draw(image)
        for i in range(32):
            draw.text((MARGIN + i * cell + 8, 6), str(part * 32 + i), fill=(255, 255, 255))
            draw.text((4, MARGIN + i * cell + 10), str(i), fill=(255, 255, 255))
        for row in range(32):
            for column in range(32):
                tile = cell_tile(part * 32 + column, row)
                left, top = MARGIN + column * cell, MARGIN + row * cell
                draw.rectangle((left, top, left + cell - 1, top + cell - 1),
                               fill=TYPE_COLORS.get(int(tileset.types[tile]), (255, 255, 255)))
                picture = Image.fromarray(tileset.tiles[tile], "RGBA").resize((TILE * ZOOM,) * 2, Image.Resampling.NEAREST)
                base = Image.new("RGBA", picture.size, (110, 110, 110, 255))
                base.alpha_composite(picture)
                image.paste(base.convert("RGB"), (left + 1, top + 1))
                if count.get(tile):
                    draw.rectangle((left + cell - 6, top + 1, left + cell - 2, top + 5), fill=(80, 255, 120))
        draw_legend(draw, legend(tileset.kind), MARGIN + 32 * cell + 3)
        image.save(folder / f"columns_{part * 32:03}-{part * 32 + 31:03}.png")

    near = {}
    for name, pairs in (("right", right), ("below", below)):
        for (a, b), times in pairs.most_common():
            near.setdefault(a, {}).setdefault(name, [])
            if len(near[a][name]) < 4:
                near[a][name].append([b, times])
    tiles = []
    for tile in range(4096):
        pixels = tileset.tiles[tile].reshape(-1, 4)
        seen = pixels[pixels[:, 3] > 0]
        if not len(seen):
            continue
        column, row = tile_cell(tile)
        entry = {"id": tile, "cell": [column, row], "type": int(tileset.types[tile]), "wall": bool(solid[tile]),
                 "color": "#%02x%02x%02x" % tuple(int(v) for v in seen[:, :3].mean(axis=0))}
        if (pixels[:, 3] < 255).any():
            entry["holes"] = round(float((pixels[:, 3] < 128).mean()), 2)
        if count.get(tile):
            entry["used"] = count[tile]
            entry.update(near.get(tile, {}))
        tiles.append(entry)
    head = {"image": tileset.image, "type": tileset.kind,
            "note": "used, right and below come from the levels that were read; right and below list [tile, times]"}
    lines = ",\n".join(json.dumps(t) for t in tiles)
    (folder / "tiles.json").write_text(json.dumps(head)[:-1] + ',\n"tiles": [\n' + lines + "\n]}\n", "utf-8")
    return tiles


def main():
    cli = argparse.ArgumentParser(description="Catalogue a tileset, or make an empty one.", allow_abbrev=False)
    cli.add_argument("tileset", nargs="?", metavar="IMAGE,TYPE", help="for example pics1.png,0")
    cli.add_argument("--levels", metavar="PATTERN", help='count the use in these levels, for example "town_*"')
    cli.add_argument("--template", type=int, choices=(0, 1), help="write an empty tileset of this type and its guide")
    cli.add_argument("--out", metavar="FOLDER", help="where to write (default: the name of the tileset)")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    if args.template is not None:
        return template(args.template, Path(args.out or "."))
    image, _, kind = (args.tileset or "").rpartition(",")
    if not image or kind not in ("0", "1", "2"):
        cli.error("give IMAGE,TYPE with type 0 or 1, or --template")
    assets = Assets([*args.root, *DEFAULT_ROOTS])
    tileset = Tileset(assets, image, int(kind))
    if tileset.missing:
        sys.exit("\n".join(tileset.notes))
    names, count, right, below = usage(assets, args.levels) if args.levels else ([], *(collections.Counter() for _ in range(3)))
    folder = Path(args.out or f"{Path(image).stem}_catalogue")
    if folder.is_dir() and any(folder.iterdir()) and not (folder / "tiles.json").is_file():
        sys.exit(f"{folder} is not empty and was not made by this tool. Choose another --out.")
    tiles = catalogue(tileset, folder, count, right, below)
    walls = sum(t["wall"] for t in tiles)
    print(f"{image}, type {kind}: {len(tiles)} drawn tiles, {walls} blocking -> {folder.resolve()}")
    if args.levels:
        print(f"  {len(names)} levels read, {len(count)} different tiles used (green corner)")


if __name__ == "__main__":
    main()

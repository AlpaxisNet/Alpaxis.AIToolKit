# Puts pictures into a tileset of type 0 or 1, each on places with the right collision, or converts a tileset and its levels.
# Usage:   python build_tileset.py cave.json --out build
#          python build_tileset.py --convert pics1.png,0 --to 1 --levels "town_*" --title town_new --out build
# Manual:  docs/tools/tilesets.md.
import argparse
import collections
import fnmatch
import json
import re
import sys
from pathlib import Path

import numpy
from PIL import Image, ImageDraw, ImageFont

from build_level import dump_names
from kit_config import TILENAMES
from level_format import (DEFAULT_ROOTS, EMPTY, FLOWERS, TILE, TYPE_COLORS, TYPE_NAMES, Assets, Level, Tileset, cell_tile, default_tiledefs,
                         outside_tile, paint, tile_cell, tile_types)

WORDS = {"walkable": 0, "hurt": 2, "chair": 3, "bed upper": 4, "bed lower": 5, "swamp": 6, "lava swamp": 7, "near water": 8,
         "near lava": 9, "water": 11, "lava": 12, "throw-through": 20, "jump stone": 21, "blocking": 22}
LETTERS = {".": 0, "h": 2, "c": 3, "B": 4, "b": 5, "s": 6, "S": 7, "n": 8, "N": 9, "w": 11, "l": 12, "o": 20, "j": 21, "#": 22,
           " ": -1}


def describe(kind):
    return f"{kind} ({TYPE_NAMES.get(kind, '?')})"


class Sheet:
    """A tileset of 128 x 32 tiles that is being filled."""

    def __init__(self, kind):
        self.kind = kind
        self.pixels = numpy.zeros((32 * TILE, 128 * TILE, 4), dtype=numpy.uint8)
        table = tile_types(kind)
        self.types = numpy.array([[int(table[cell_tile(c, r)]) for c in range(128)] for r in range(32)])
        self.free = numpy.ones((32, 128), dtype=bool)
        self.animated = 0
        # Kept free: the tile shown outside levels, the empty tile 2047 and the animated places.
        for tile in (outside_tile(kind), EMPTY, *(FLOWERS if kind == 0 else ())):
            self.take(tile)
        if kind:
            self.free[0:4, 0:16] = False  # column 0 stands still: nothing belongs there

    def take(self, tile):
        column, row = tile_cell(tile)
        self.free[row, column] = False

    def put(self, tile, picture):
        column, row = tile_cell(tile)
        self.pixels[row * TILE:(row + 1) * TILE, column * TILE:(column + 1) * TILE] = picture

    def spot(self, wanted):
        """The first place where the free tiles have exactly these types (-1 is a hole)."""
        height, width = wanted.shape
        if height > 32 or width > 128:
            return None
        fits = numpy.zeros((32, 128), dtype=bool)
        fits[:33 - height, :129 - width] = True
        fields = {int(t): (self.types == t) & self.free for t in numpy.unique(wanted) if t >= 0}
        for y, x in numpy.argwhere(wanted >= 0):
            fits[:32 - y, :128 - x] &= fields[int(wanted[y, x])][y:, x:]
            if not fits.any():
                return None
        # Block by block, as the sheet is numbered, so that things stay together.
        places = numpy.argwhere(fits)
        y, x = min(places.tolist(), key=lambda p: (p[1] // 16, p[0], p[1]))
        return x, y

    def place(self, pictures, wanted, notes=None):
        """Places a group of tiles, whole if possible, otherwise in halves. Gives the tile number of each cell."""
        result = numpy.full(wanted.shape, -1)
        cells = numpy.argwhere(wanted >= 0)
        if not len(cells):
            return result
        (top, left), (bottom, right) = cells.min(axis=0), cells.max(axis=0) + 1
        part = wanted[top:bottom, left:right]
        at = self.spot(part)
        if at:
            for y, x in numpy.argwhere(part >= 0):
                tile = cell_tile(int(at[0] + x), int(at[1] + y))
                self.take(tile)
                self.put(tile, pictures[top + y, left + x])
                result[top + y, left + x] = tile
            return result
        if part.size == 1:
            kind = int(part[0, 0])
            total = int((self.types == kind).sum())
            raise ValueError(f"tileset type {self.kind} has no free tile of type {describe(kind)} left; it has {total} in all"
                             + ("" if total else ". Use another type"))
        first, second = wanted.copy(), wanted.copy()
        if bottom - top >= right - left:
            middle = (top + bottom) // 2
            first[middle:], second[:middle] = -1, -1
        else:
            middle = (left + right) // 2
            first[:, middle:], second[:, :middle] = -1, -1
        one, two = self.place(pictures, first), self.place(pictures, second)
        if notes is not None:
            notes.append("split")
        return numpy.maximum(one, two)

    def animate(self, frames):
        """Gives four pictures an animated place. None when there is no place left."""
        if self.kind == 0:
            if self.animated:
                return None
            tiles = FLOWERS
        else:
            if self.animated >= 15:
                return None
            tiles = [cell_tile(1 + self.animated, row) for row in range(4)]
        self.animated += 1
        for tile, picture in zip(tiles, frames):
            self.put(tile, picture)
        return tiles[0]

    def save(self, path):
        Image.fromarray(self.pixels, "RGBA").save(path)


# Free places can be painted as a guide: one colour for each collision, with its name. A tile that has only these three
# colours counts as free, so pictures can be added later.
ANIMATED = -2


def guide_colors(kind):
    color = (110, 100, 30) if kind == ANIMATED else TYPE_COLORS[kind]
    line = tuple(v * 3 // 4 for v in color)
    return color, line, (0, 0, 0) if sum(color) > 380 else (255, 255, 255)


def guide_kinds(sheet):
    kinds = sheet.types.copy()
    if sheet.kind:
        kinds[0:4, 1:16] = ANIMATED
    return kinds


def guide_places(sheet, tiles):
    """The places of the sheet that show only the guide."""
    kinds, found = guide_kinds(sheet), numpy.zeros((32, 128), dtype=bool)
    for kind in numpy.unique(kinds):
        color, *others = [(*c, 255) for c in guide_colors(int(kind))]
        first = (tiles == color).all(axis=4)
        same = first | (tiles == others[0]).all(axis=4) | (tiles == others[1]).all(axis=4)
        found |= (kinds == kind) & same.all(axis=(2, 3)) & first.any(axis=(2, 3))
    return found


def largest(mask, width, height):
    """The largest rectangle of free places, not larger than width x height: (area, x, y, width, height)."""
    best, run = (0, 0, 0, 0, 0), numpy.zeros(mask.shape[1], dtype=int)
    for y, row in enumerate(mask):
        run = numpy.where(row, numpy.minimum(run + 1, height), 0)
        for x in numpy.flatnonzero(run):
            tall = int(run[x])
            for wide in range(1, min(width, mask.shape[1] - x) + 1):
                tall = min(tall, int(run[x + wide - 1]))
                if not tall:
                    break
                if wide * tall > best[0]:
                    best = wide * tall, int(x), y - tall + 1, wide, tall
    return best


def guide_font(size):
    try:
        return ImageFont.truetype("arialbd.ttf", size)
    except OSError:  # not on Windows
        return ImageFont.load_default(size)


def draw_guide(sheet):
    """Paints the free places. Nothing else on the sheet changes."""
    kinds, empty = guide_kinds(sheet), ~cut(Image.fromarray(sheet.pixels, "RGBA"))[..., 3].any(axis=(2, 3))
    still = numpy.zeros_like(empty)
    still[0:4, 0] = sheet.kind != 0
    empty &= sheet.free | (kinds == ANIMATED) | still
    for tile in (EMPTY, outside_tile(sheet.kind)):
        empty[tile_cell(tile)[1], tile_cell(tile)[0]] = False
    image = Image.fromarray(sheet.pixels, "RGBA")
    draw = ImageDraw.Draw(image)
    draw.fontmode = "1"  # no smoothing: only the three colours
    for kind in numpy.unique(kinds[empty]).tolist():
        color, line, ink = guide_colors(kind)
        left = empty & (kinds == kind)
        for y, x in numpy.argwhere(left).tolist():
            draw.rectangle((x * TILE, y * TILE, x * TILE + TILE - 1, y * TILE + TILE - 1), fill=color)
            draw.line((x * TILE, y * TILE + TILE - 1, x * TILE + TILE - 1, y * TILE + TILE - 1), fill=line)
            draw.line((x * TILE + TILE - 1, y * TILE, x * TILE + TILE - 1, y * TILE + TILE - 1), fill=line)
        text = "ANIMATED\n1 column = 4 steps" if kind == ANIMATED else TYPE_NAMES[kind].upper().replace(",", "")
        while True:
            area, x, y, wide, tall = largest(left, 16, 8)
            if not area:
                break
            left[y:y + tall, x:x + wide] = False
            for size in (32, 24, 18, 14, 11, 9):
                font = guide_font(size)
                box = draw.multiline_textbbox((0, 0), text, font=font, spacing=1, align="center")
                if box[2] - box[0] <= wide * TILE - 4 and box[3] - box[1] <= tall * TILE - 3:
                    draw.multiline_text((x * TILE + (wide * TILE - box[2] - box[0]) // 2,
                                         y * TILE + (tall * TILE - box[3] - box[1]) // 2),
                                        text, font=font, fill=ink, spacing=1, align="center")
                    break
    sheet.pixels = numpy.asarray(image).copy()


def cut(image):
    pixels = numpy.asarray(image.convert("RGBA"))
    height, width = pixels.shape[0] // TILE, pixels.shape[1] // TILE
    return pixels.reshape(height, TILE, width, TILE, 4).transpose(0, 2, 1, 3, 4)


def type_grid(value, height, width, label):
    """"as": a word or number for all tiles, or rows of letters, one letter for each tile."""
    if isinstance(value, list):
        if len(value) != height or any(len(row) != width for row in value):
            raise ValueError(f"{label}: \"as\" needs {height} row(s) of {width} letter(s)")
        unknown = {c for row in value for c in row} - set(LETTERS)
        if unknown:
            raise ValueError(f"{label}: unknown letter {' '.join(sorted(unknown))}; use {''.join(LETTERS)}")
        return numpy.array([[LETTERS[c] for c in row] for row in value])
    if value not in WORDS and value not in WORDS.values():
        raise ValueError(f"{label}: unknown type {value}; use " + ", ".join(WORDS))
    return numpy.full((height, width), WORDS.get(value, value))


def name_entry(tiles):
    """How a names file of build_level.py writes these tiles."""
    cells = [[list(tile_cell(int(t))) if t >= 0 else None for t in row] for row in tiles]
    if tiles.size == 1:
        return {"cells": [cells[0][0]]}
    if cells[0][0]:
        left, top = cells[0][0]
        if all(cell == [left + x, top + y] for y, row in enumerate(cells) for x, cell in enumerate(row)):
            return {"block": [left, top, tiles.shape[1], tiles.shape[0]]}
    return {"grid": cells}


def used_tiles(assets, pattern):
    names = sorted({f for index in assets.index for f in index if f.endswith(".nw") and fnmatch.fnmatch(f, pattern + "*")})
    if not names:
        raise ValueError(f"no levels found: {pattern}")
    return {n: Level.read(assets.find(n)) for n in names}


def assemble(recipe, folder, assets):
    kind, notes = recipe["type"], []
    if kind not in (0, 1):
        raise ValueError("type must be 0 or 1")
    sheet, names, known = Sheet(kind), {}, {"names": {}, "edges": {}}
    if "base" in recipe:
        path = assets.find(recipe["base"])
        if not path:
            raise ValueError(f"base tileset not found: {recipe['base']}")
        with Image.open(path) as image:
            old = Image.new("RGBA", (128 * TILE, 32 * TILE))
            old.paste(image.convert("RGBA"))
        guide = guide_places(sheet, cut(old))
        if guide.any():  # free places; the guide is painted again at the end
            recipe.setdefault("guide", True)
            clean = numpy.asarray(old).copy()
            clean[guide.repeat(TILE, axis=0).repeat(TILE, axis=1)] = 0
            old = Image.fromarray(clean, "RGBA")
        sheet.pixels = numpy.asarray(old).copy()
        filled = (cut(old)[..., 3] > 0).any(axis=(2, 3))
        if "reuse" in recipe:  # places that no level of the pattern uses
            used = {int(t) for level in used_tiles(assets, recipe["reuse"]).values()
                    for grid in level.layers.values() for t in numpy.unique(grid) if t >= 0}
            filled &= numpy.array([[cell_tile(c, r) in used for c in range(128)] for r in range(32)])
            notes.append(f"places that no level of {recipe['reuse']} uses were painted over; scripts were not searched")
        sheet.free &= ~filled
        if kind and (cut(old)[0:4, 1:16, ..., 3] > 0).any():
            sheet.animated = int(numpy.flatnonzero((cut(old)[0:4, 1:16, ..., 3] > 0).any(axis=(0, 2, 3))).max()) + 1
        elif not kind and filled[tile_cell(FLOWERS[0])[1], tile_cell(FLOWERS[0])[0]]:
            sheet.animated = 1
        saved = next((p for p in (folder / f"{Path(recipe['base']).stem}.json", TILENAMES / f"{Path(recipe['base']).stem}.json")
                      if p.is_file()), TILENAMES)
        if saved.is_file():
            known = json.loads(saved.read_text("utf-8"))
    pictures, repeats, split = {}, {}, 0
    for item in recipe["tiles"]:
        label = item["name"]
        if label in names:
            raise ValueError(f"the name {label} is used twice")
        path = folder / item["image"] if (folder / item["image"]).is_file() else assets.find(item["image"])
        if not path:
            raise ValueError(f"image not found: {item['image']}")
        with Image.open(path) as image:
            image = image.convert("RGBA")
        if "rect" in item:  # in tiles
            x, y, width, height = (v * TILE for v in item["rect"])
            if x < 0 or y < 0 or x + width > image.width or y + height > image.height:
                raise ValueError(f"{label}: rect is not inside {item['image']}")
            image = image.crop((x, y, x + width, y + height))
        if image.width % TILE or image.height % TILE:
            raise ValueError(f"{label}: {image.width}x{image.height} is not a multiple of {TILE}")
        tiles = cut(image).copy()
        if "under" in item:  # another tile behind the transparent parts
            if item["under"] not in pictures:
                raise ValueError(f"{label}: \"under\" must name an earlier tile")
            back = pictures[item["under"]]
            for y in range(tiles.shape[0]):
                for x in range(tiles.shape[1]):
                    ground = Image.fromarray(back[y % back.shape[0], x % back.shape[1]], "RGBA")
                    ground.alpha_composite(Image.fromarray(tiles[y, x], "RGBA"))
                    tiles[y, x] = numpy.asarray(ground)
        pictures[label] = tiles
        height, width = tiles.shape[:2]
        if item.get("animated"):
            if (height, width) not in ((1, 4), (4, 1)):
                raise ValueError(f"{label}: an animated tile needs four pictures in a row or a column")
            tile = sheet.animate(tiles.reshape(4, TILE, TILE, 4))
            if tile is None:
                raise ValueError(f"{label}: tileset type {kind} has {15 if kind else 1} animated tile(s), all are used")
            wanted = type_grid(item.get("as", "walkable"), height, width, label)
            real = int(sheet.types[tile_cell(tile)[1], tile_cell(tile)[0]])
            if (wanted != real).any():
                notes.append(f"{label}: animated tiles are always {describe(real)}")
            names[label] = {"cells": [list(tile_cell(tile))]}
            continue
        wanted = type_grid(item["as"], height, width, label)
        wanted = numpy.where((tiles[..., 3] > 0).any(axis=(2, 3)), wanted, -1)
        if (wanted < 0).all():
            raise ValueError(f"{label}: the picture is empty")
        key = (tiles.tobytes(), wanted.tobytes(), wanted.shape)
        if key not in repeats:
            parts = []
            repeats[key] = sheet.place(tiles, wanted, parts)
            if parts:
                split += 1
                notes.append(f"{label} is split over {len(parts) + 1} places, because no free area has its mix of collision; the names file knows them")
        names[label] = name_entry(repeats[key])
    # Old names whose place was painted over are gone.
    taken = {tuple(c) for tiles in repeats.values() for t in tiles.ravel() if t >= 0 for c in [tile_cell(int(t))]}
    for label, entry in list(known["names"].items()):
        left, top, width, height = entry.get("block", (0, 0, 0, 0))
        cells = {tuple(c) for c in entry.get("cells", [])} | {
            (left + x, top + y) for x in range(width) for y in range(height)}
        if cells & taken:
            del known["names"][label]
            notes.append(f"the old name {label} was painted over and is left out of the names file")
    known["names"].update(names)
    return sheet, known, notes


# ---------------------------------------------------------------- conversion


def groups(cells):
    """Cells that touch each other."""
    left = set(cells)
    while left:
        stack, group = [left.pop()], []
        while stack:
            x, y = stack.pop()
            group.append((x, y))
            for near in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if near in left:
                    left.remove(near)
                    stack.append(near)
        yield group


def fill(sheet, source, moved, swaps):
    """Puts the tiles that no level uses on the places that are left. Gives the tiles that did not fit, by type."""
    there = {(int(sheet.types[r, c]), sheet.pixels[r * TILE:(r + 1) * TILE, c * TILE:(c + 1) * TILE].tobytes())
             for r, c in numpy.argwhere(~sheet.free)}
    parts, out = collections.defaultdict(set), collections.defaultdict(list)
    for tile in range(4096):
        art, kind = source.tiles[tile], int(source.types[tile])
        kind = swaps.get(kind, kind)
        if tile == EMPTY or (tile, True) in moved or (tile, False) in moved or not art[..., 3].any():
            continue
        key = kind, art.tobytes()
        if key not in there:
            there.add(key)
            column, row = tile_cell(tile)
            parts[column // 16, row // 16, kind].add((column, row))
    # From the left of the sheet to the right; within a block of 16 x 16 tiles the large pieces first.
    chosen, room = [], collections.Counter(sheet.types[sheet.free].tolist())
    for (_, _, kind), cells in sorted(parts.items()):
        for group in sorted(groups(cells), key=lambda g: (-len(g), min(g))):
            if len(group) > room[kind]:
                out[kind] += group
            else:
                room[kind] -= len(group)
                chosen.append((kind, group))
    # The largest piece goes first, where most of it fits together; what is left over becomes new pieces.
    while chosen:
        chosen.sort(key=lambda c: (len(c[1]), c[1]))
        kind, group = chosen.pop()
        group = numpy.array(sorted(group))
        left, top = group.min(axis=0)
        wide, high = group.max(axis=0) - (left, top) + 1
        free = numpy.pad((sheet.types == kind) & sheet.free, ((high, high), (wide, wide)))
        score = sum(free[y - top:y - top + 32 + high, x - left:x - left + 128 + wide].astype(int) for x, y in group)
        dy, dx = divmod(int(score.argmax()), score.shape[1])
        rest = set()
        for x, y in group.tolist():
            column, row = x - left + dx - wide, y - top + dy - high
            if 0 <= column < 128 and 0 <= row < 32 and sheet.free[row, column] and sheet.types[row, column] == kind:
                tile = cell_tile(int(column), int(row))
                sheet.take(tile)
                sheet.put(tile, source.tiles[cell_tile(x, y)])
            else:
                rest.add((x, y))
        chosen += [(kind, piece) for piece in groups(rest)]
    return out


def convert(image, kind, target, pattern, swaps, assets):
    source = Tileset(assets, image, kind)
    if source.missing:
        raise ValueError("\n".join(source.notes))
    if kind == target:
        raise ValueError(f"{image} already has type {kind}")
    levels, notes = {}, []
    for name, level in used_tiles(assets, pattern).items():
        mine = level.tileset(default_tiledefs(assets.find(name)))
        if mine[:2] != (image.lower(), kind):
            notes.append(f"{name} uses {mine[0]}, type {mine[1]}, and is left out")
        else:
            if mine[2]:
                raise ValueError(f"{name} uses addtiledef2 overlays; they cannot be converted")
            levels[name] = level
    if not levels:
        raise ValueError("no level is left. " + "; ".join(notes[:3]))
    sheet, moved = Sheet(target), {}  # (tile, on layer 0) -> new tile
    sheet.put(outside_tile(target), source.floor[outside_tile(kind)])
    floor, upper = collections.Counter(), collections.Counter()
    for level in levels.values():
        for index, grid in level.layers.items():
            (upper if index else floor).update(grid[grid >= 0].tolist())
    # Animated tiles only move on layer 0.
    lively = sorted(t for t in floor if (t == FLOWERS[0] if kind == 0 else t < 64 and t % 16))
    done = {}
    for tile in lively:
        frames = FLOWERS if kind == 0 else [tile % 16 + 16 * row for row in range(4)]
        if frames[0] not in done:
            done[frames[0]] = sheet.animate([source.floor[f] for f in frames])
            if done[frames[0]] is None:
                notes.append(f"tile {tile} is animated and type {target} has no place left for it: it stands still now")
            else:
                column, row = tile_cell(done[frames[0]])
                if sheet.types[row, column] != source.types[tile]:
                    notes.append(f"the animated tile {tile} was {describe(int(source.types[tile]))}, "
                                 f"now it is {describe(int(sheet.types[row, column]))}")
        if done[frames[0]] is not None:
            moved[tile, True] = done[frames[0]]
    for on_floor, used in ((True, floor), (False, upper)):
        art = source.floor if on_floor else source.tiles
        cells = {}
        for tile in used:
            if (tile, on_floor) in moved:
                continue
            if tile == EMPTY:  # the empty tile keeps its number
                moved[tile, on_floor] = EMPTY
                sheet.put(EMPTY, art[tile])
            elif not on_floor and (tile, True) in moved and tile not in lively and (source.floor[tile] == source.tiles[tile]).all():
                moved[tile, False] = moved[tile, True]
            else:
                cells[tile_cell(tile)] = tile
        # Large groups first; they are the hardest to place.
        for group in sorted(groups(cells), key=lambda g: (-len(g), min(g))):
            left, top = min(x for x, _ in group), min(y for _, y in group)
            shape = (max(y for _, y in group) - top + 1, max(x for x, _ in group) - left + 1)
            wanted, pictures = numpy.full(shape, -1), numpy.zeros((*shape, TILE, TILE, 4), dtype=numpy.uint8)
            for x, y in group:
                tile = cells[x, y]
                real = int(source.types[tile])
                wanted[y - top, x - left], pictures[y - top, x - left] = swaps.get(real, real), art[tile]
            for value in numpy.unique(wanted[wanted >= 0]):
                if not (sheet.types == value).any():
                    raise ValueError(f"tileset type {target} has no tiles of type {describe(int(value))}. "
                                     f"Choose what they become, for example --as {int(value)}=22")
            new = sheet.place(pictures, wanted)
            for x, y in group:
                moved[cells[x, y], on_floor] = int(new[y - top, x - left])
    results = {}
    for name, level in levels.items():
        fresh = Level(name)
        fresh.parse(level.text())
        for index, grid in level.layers.items():
            table = numpy.arange(4096)
            for (tile, on_floor), new in moved.items():
                if on_floor == (index == 0):
                    table[tile] = new
            fresh.layers[index] = numpy.where(grid >= 0, table[grid.clip(0)], grid)
        for text, reason in ((r"\btiles\s*\[|updateboard|settiles?\b", "a script works with tile numbers"),
                             (r"addtiledef", "a script calls addtiledef")):
            if any(re.search(text, npc[4], re.I) for npc in level.npcs):
                notes.append(f"{name}: {reason}; change it by hand")
        results[name] = fresh
    return sheet, source, levels, results, moved, notes


def verify(source, target, levels, results, swaps):
    """Draws every level with the old and the new tileset and compares pictures and types."""
    wrong = []
    for name, old in levels.items():
        if numpy.asarray(paint(old, source)).tobytes() != numpy.asarray(paint(results[name], target)).tobytes():
            wrong.append(f"{name}: the picture changed")
        for index, grid in old.layers.items():
            before = source.types[grid.clip(0)].astype(int)
            for a, b in swaps.items():
                before[source.types[grid.clip(0)] == a] = b
            differs = (before != target.types[results[name].layers[index].clip(0)]) & (grid >= 0) & (grid != EMPTY)
            if differs.any():
                wrong.append(f"{name}: {int(differs.sum())} places of layer {index} have another type now")
    return wrong


def main():
    cli = argparse.ArgumentParser(description="Build or convert a tileset.", allow_abbrev=False)
    cli.add_argument("recipe", nargs="?", help="a JSON recipe")
    cli.add_argument("--convert", metavar="IMAGE,TYPE", help="move a tileset to the other type, with its levels")
    cli.add_argument("--to", type=int, choices=(0, 1), help="with --convert: the new type")
    cli.add_argument("--levels", metavar="PATTERN", help="with --convert: the levels that use the tileset")
    cli.add_argument("--as", dest="swaps", action="append", default=[], metavar="TYPE=TYPE",
                     help="with --convert: give the tiles of one type another type, for example 12=22")
    cli.add_argument("--fill", action="store_true", help="with --convert: also add the tiles that no level uses, while there is room")
    cli.add_argument("--guide", action="store_true", help="paint the free places in a colour with the name of their collision")
    cli.add_argument("--title", help="file name of the new tileset, without .png")
    cli.add_argument("--out", default=".", metavar="FOLDER")
    cli.add_argument("--force", action="store_true", help="overwrite files that exist")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    if bool(args.recipe) == bool(args.convert) or args.convert and (args.to is None or not args.levels or not args.title):
        cli.error("give a recipe, or --convert with --to, --levels and --title")
    assets, out, results, names = Assets([*args.root, *DEFAULT_ROOTS]), Path(args.out), {}, None
    try:
        if args.recipe:
            recipe = json.loads(Path(args.recipe).read_text("utf-8"))
            title = (args.title or recipe["title"]).lower()
            sheet, names, notes = assemble(recipe, Path(args.recipe).resolve().parent, assets)
            names["tileset"] = f"{title}.png,{recipe['type']}"
        else:
            title = args.title.lower()
            image, _, kind = args.convert.rpartition(",")
            swaps = {int(a): int(b) for a, b in (s.split("=") for s in args.swaps)}
            sheet, source, levels, results, moved, notes = convert(image, int(kind), args.to, args.levels, swaps, assets)
            if args.fill:
                for left_out, cells in sorted(fill(sheet, source, moved, swaps).items()):
                    by_block = sorted(collections.Counter(x // 16 * 16 for x, _ in cells).items())
                    notes.append(f"{len(cells)} tiles of type {describe(left_out)} did not fit, from columns "
                                 + ", ".join(f"{c}-{c + 15} ({n})" for c, n in by_block) + " of the old sheet")
        if not re.fullmatch(r"[a-z0-9_-]+", title):
            raise ValueError("the title takes only letters, digits, _ and -")
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    except (KeyError, IndexError, TypeError) as error:
        sys.exit(f"the recipe is not complete: {type(error).__name__} {error}")
    files = [f"{title}.png", *([f"{title}.json"] if names else []), *results]
    if args.recipe and (out / f"{title}.json").resolve() == Path(args.recipe).resolve():
        sys.exit(f"the names file {title}.json would replace the recipe: rename the recipe or use another --out folder")
    taken = [n for n in files if (out / n).exists()]
    if taken and not args.force:
        sys.exit(f"already there: {', '.join(taken[:6])}. Use another title or folder, or --force.")
    out.mkdir(parents=True, exist_ok=True)
    if args.guide or args.recipe and recipe.get("guide"):
        draw_guide(sheet)
    sheet.save(out / f"{title}.png")
    left = collections.Counter(sheet.types[sheet.free].tolist())
    print(f"{(out / title).resolve()}.png, type {sheet.kind}; free: walkable {left[0]}, blocking {left[22]}, water {left[11]}")
    if names:
        (out / f"{title}.json").write_text(dump_names(names), "utf-8")
        print(f"  names file for build_level.py: {title}.json (keep it beside the recipes or in tilenames/)")
    if results:
        for name, level in results.items():
            (out / name).write_bytes(level.text().encode("utf-8"))
        wrong = verify(source, Tileset(Assets([out]), f"{title}.png", sheet.kind), levels, results, swaps)
        print(f"  {len(results)} level(s) written, {len(set(moved.values()))} tiles; "
              + ("every level looks the same and has the same types" if not wrong else f"{len(wrong)} PROBLEM(S)"))
        for text in wrong[:10]:
            print("  PROBLEM " + text)
    print(f'  in the game: addtiledef("{title}.png", "<start of the level names>", {sheet.kind});')
    if sheet.kind:
        print("  note: server-side onwall, onwater and tiletype only know type 0 and are wrong in these levels")
    for text in dict.fromkeys(notes):
        print("  note: " + text)


if __name__ == "__main__":
    main()

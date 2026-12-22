# Builds .nw levels (and their .gmap) from a JSON recipe that uses names such as "grass" instead of tile numbers.
# Usage:   python build_level.py my_town.json --out build
#          python build_level.py --learn dirt --names pics1.json --levels "town_*"
# Manual:  docs/tools/levels.md.
import argparse
import collections
import fnmatch
import json
import random
import re
import sys
from pathlib import Path

import numpy

from kit_config import TILENAMES
from level_format import CHESTS, DEFAULT_ROOTS, NOTHING, SIDE, Assets, Level, cell_tile, tile_cell

AROUND = ((0, -1), (1, -1), (1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1))  # clockwise from above

TOOLS = Path(__file__).resolve().parent


class Names:
    """The names file of one tileset: tiles and stamps by name, and the learned edges of the terrains."""

    def __init__(self, path, assets):
        self.path, self.assets, self.data = path, assets, json.loads(Path(path).read_text("utf-8"))
        if not isinstance(self.data, dict) or not isinstance(self.data.get("names"), dict):
            raise ValueError(f"{path} is not a names file; a recipe and its names file cannot have the same file name")
        self.tileset, self.levels = self.data.get("tileset", ""), {}

    def entry(self, thing):
        if isinstance(thing, dict):
            return thing
        if isinstance(thing, int):
            return {"cells": [list(tile_cell(thing))]}
        if thing not in self.data["names"]:
            raise ValueError(f"unknown name: {thing}. Known: " + ", ".join(sorted(self.data["names"])))
        return self.data["names"][thing]

    def block(self, thing):
        """A name as a grid of tiles; several single cells come back as a row to choose from."""
        entry = self.entry(thing)
        if "block" in entry:
            column, row, width, height = entry["block"]
            return numpy.array([[cell_tile(column + x, row + y) for x in range(width)] for y in range(height)])
        if "grid" in entry:  # tiles from different places of the sheet; null is a hole
            return numpy.array([[cell_tile(*cell) if cell else NOTHING for cell in row] for row in entry["grid"]])
        if "level" in entry:
            title = entry["level"].lower()
            if title not in self.levels:
                path = self.assets.find(title)
                if not path:
                    raise ValueError(f"level not found: {title}")
                self.levels[title] = Level.read(path)
            x, y, width, height = entry["rect"]
            if x < 0 or y < 0 or x + width > SIDE or y + height > SIDE:
                raise ValueError(f"the rectangle {entry['rect']} is not inside {title}")
            return self.levels[title].layer(entry.get("layer", 0))[y:y + height, x:x + width].copy()
        if "cells" in entry:
            return numpy.array([[cell_tile(*cell) for cell in entry["cells"]]])
        raise ValueError(f"{thing} needs cells, block, grid or level")

    def tiles(self, thing):
        return set(self.block(thing).ravel().tolist()) - {NOTHING}

    def skip(self, thing):
        """Tiles of a stamp that are not painted: a name, or a list of cells."""
        name = self.entry(thing).get("skip")
        return self.tiles({"cells": name} if isinstance(name, list) else name) if name else set()


def neighbours(mask):
    """For each place, a byte that tells which of its eight neighbours are in the mask."""
    padded = numpy.pad(mask, 1, mode="edge")
    key, (height, width) = numpy.zeros(mask.shape, dtype=int), mask.shape
    for bit, (dx, dy) in enumerate(AROUND):
        key |= padded[1 + dy:1 + dy + height, 1 + dx:1 + dx + width].astype(int) << bit
    return key


def learn(names, terrain, pattern):
    """Which tiles stand around a terrain in finished levels, for each arrangement of its neighbours."""
    inside, seen, found = names.tiles(terrain), collections.defaultdict(collections.Counter), 0
    files = sorted({f for index in names.assets.index for f in index if f.endswith(".nw") and fnmatch.fnmatch(f, pattern + "*")})
    for name in files:
        grid = Level.read(names.assets.find(name)).layers[0]
        mask = numpy.isin(grid, list(inside))
        found += int(mask.sum())
        key = neighbours(mask)
        ring = ~mask & (key > 0)
        ring[[0, -1], :] = ring[:, [0, -1]] = False  # the neighbours beyond the edge are not known
        for k, tile in zip(key[ring].tolist(), grid[ring].tolist()):
            seen[k][tile] += 1
    edges = {}
    for key, tiles in sorted(seen.items()):
        best = tiles.most_common(1)[0][1]
        if best >= 3 or best == 2 and len(tiles) == 1:
            edges[str(key)] = [list(tile_cell(t)) for t, n in tiles.most_common(4)
                               if n == best or n >= 3 and n * 4 >= best * 3]
    if not edges:
        raise ValueError(f"no edges of {terrain} found in {len(files)} level(s)")
    names.data.setdefault("edges", {})[terrain] = edges
    return len(files), found, len(edges)


def nearest(edges, key):
    """The learned arrangement for a key; without one, one that has the same four sides."""
    if str(key) in edges:
        return edges[str(key)]
    sides = key & 0b01010101
    if sides:
        close = [k for k in edges if int(k) & 0b01010101 == sides]
        if close:
            return edges[min(close, key=lambda k: bin(int(k) ^ key).count("1"))]
    return None


class Canvas:
    def __init__(self, columns, rows, names, seed):
        self.width, self.height = columns * SIDE, rows * SIDE
        self.layers, self.names, self.random = {}, names, random.Random(seed)
        self.notes = []

    def layer(self, index):
        if index not in self.layers:
            self.layers[index] = numpy.full((self.height, self.width), NOTHING, dtype=numpy.int32)
        return self.layers[index]

    def mask(self, step):
        """The places of rect, ellipse, path (with width) and mask rows; everything without a shape."""
        shapes = step.get("shapes", [step])
        total = numpy.zeros((self.height, self.width), dtype=bool)
        ys, xs = numpy.mgrid[0:self.height, 0:self.width]
        for shape in shapes:
            if "rect" in shape:
                x, y, width, height = shape["rect"]
                total |= (xs >= x) & (xs < x + width) & (ys >= y) & (ys < y + height)
            elif "ellipse" in shape:
                x, y, width, height = shape["ellipse"]
                total |= ((xs + .5 - x - width / 2) / (width / 2)) ** 2 + ((ys + .5 - y - height / 2) / (height / 2)) ** 2 <= 1
            elif "path" in shape:
                radius = shape.get("width", 4) / 2
                for (ax, ay), (bx, by) in zip(shape["path"], shape["path"][1:]):
                    long = (bx - ax) ** 2 + (by - ay) ** 2 or 1
                    along = (((xs + .5 - ax) * (bx - ax) + (ys + .5 - ay) * (by - ay)) / long).clip(0, 1)
                    total |= (xs + .5 - ax - along * (bx - ax)) ** 2 + (ys + .5 - ay - along * (by - ay)) ** 2 <= radius ** 2
            else:
                total[:] = True
        return total

    def fill(self, step):
        grid, block, entry = self.layer(step.get("layer", 0)), self.names.block(step["fill"]), self.names.entry(step["fill"])
        mask = self.mask(step)
        if "cells" in entry:
            # The first cell is the plain one; "often" says how much of the area gets one of the others.
            others = entry.get("often", 0.0) if block.shape[1] > 1 else 0
            for y, x in numpy.argwhere(mask):
                pick = self.random.randrange(1, block.shape[1]) if others and self.random.random() < others else 0
                grid[y, x] = block[0, pick]
            return
        top, left = numpy.argwhere(mask).min(axis=0) if mask.any() else (0, 0)
        ys, xs = numpy.nonzero(mask)
        grid[ys, xs] = block[(ys - top) % block.shape[0], (xs - left) % block.shape[1]]

    def terrain(self, step):
        """An area with the edges that were learned from finished levels."""
        name = step["terrain"]
        edges = self.names.data.get("edges", {}).get(name)
        if not edges:
            raise ValueError(f"the terrain {name} has no edges yet: run --learn {name} first")
        grid, plain = self.layer(step.get("layer", 0)), self.names.tiles(name)
        mask = self.mask(step) | numpy.isin(grid, list(plain))
        # Shapes that no level has, such as a gap of one tile, are filled up.
        for _ in range(12):
            key = neighbours(mask)
            odd = [(y, x) for y, x in numpy.argwhere(~mask & (key > 0)) if nearest(edges, int(key[y, x])) is None
                   and bin(int(key[y, x]) & 0b01010101).count("1") >= 2]
            if not odd:
                break
            for y, x in odd:
                mask[y, x] = True
        first, unknown = self.names.block(name)[0, 0], 0
        fresh = mask & ~numpy.isin(grid, list(plain))
        grid[fresh] = first
        key = neighbours(mask)
        for y, x in numpy.argwhere(~mask & (key > 0)):
            choice = nearest(edges, int(key[y, x]))
            if choice:
                grid[y, x] = cell_tile(*choice[(x + y) % len(choice)])
            else:
                unknown += 1
        if unknown:
            self.notes.append(f"terrain {name}: {unknown} places at the edge have no learned tile; look at the picture")

    def stamp(self, step, at=None):
        block, skip = self.names.block(step["stamp"]), self.names.skip(step["stamp"])
        entry = self.names.entry(step["stamp"])
        if "cells" in entry:
            block = block[:, [self.random.randrange(block.shape[1])]]
        grid, (left, top) = self.layer(step.get("layer", entry.get("tolayer", 0))), at or step["at"]
        across, down = step.get("repeat", (1, 1))
        for y in range(block.shape[0] * down):
            for x in range(block.shape[1] * across):
                tile = int(block[y % block.shape[0], x % block.shape[1]])
                if 0 <= left + x < self.width and 0 <= top + y < self.height and tile >= 0 and tile not in skip:
                    grid[top + y, left + x] = tile

    def scatter(self, step):
        """Puts names at random free places; "on" limits them to places that only have that tile."""
        chosen = step["scatter"] if isinstance(step["scatter"], list) else [step["scatter"]]
        free, space = self.mask(step), step.get("space", 1)
        if step.get("on"):
            free &= numpy.isin(self.layer(0), list(self.names.tiles(step["on"])))
        placed = 0
        for _ in range(step.get("count", 10) * 60):
            if placed == step.get("count", 10):
                break
            thing = self.random.choice(chosen)
            entry = self.names.entry(thing)
            height, width = (1, 1) if "cells" in entry else self.names.block(thing).shape
            if width > self.width or height > self.height:
                continue
            x, y = self.random.randrange(self.width - width + 1), self.random.randrange(self.height - height + 1)
            if not free[y:y + height, x:x + width].all():
                continue
            self.stamp({"stamp": thing, "layer": step.get("layer", entry.get("tolayer", 0))}, (x, y))
            free[max(0, y - space):y + height + space, max(0, x - space):x + width + space] = False
            placed += 1
        if placed < step.get("count", 10):
            self.notes.append(f"scatter {chosen}: only {placed} of {step.get('count', 10)} found a place")


def level_title(prefix, column, row, columns):
    letters = chr(97 + column % 26)
    return f"{prefix}_{chr(97 + column // 26 - 1) + letters if columns > 26 else letters}{row + 1}.nw"


def add_objects(recipe, levels, folder):
    """Positions count from the top left of the whole map; each object goes to the level that holds it."""
    def home(at):
        column, row = int(at[0] // SIDE), int(at[1] // SIDE)
        if (column, row) not in levels:
            raise ValueError(f"the position {at} is outside the map")
        return levels[column, row], at[0] - column * SIDE, at[1] - row * SIDE

    for item in recipe.get("links", []):
        level, x, y = home(item["rect"])
        width, height = item["rect"][2:]
        if x + width > SIDE or y + height > SIDE:
            raise ValueError(f"the link to {item['to']} crosses the edge of a level")
        level.links.append((0, item["to"], x, y, width, height, str(item["newx"]), str(item["newy"])))
    for item in recipe.get("signs", []):
        level, x, y = home(item["at"])
        level.signs.append((0, x, y, item["text"]))
    for item in recipe.get("chests", []):
        if item["item"].lower() not in CHESTS:
            raise ValueError(f"unknown chest item {item['item']}")
        level, x, y = home(item["at"])
        level.chests.append((0, x, y, item["item"].lower(), item.get("sign", 0)))
    for item in recipe.get("baddies", []):
        level, x, y = home(item["at"])
        level.baddies.append((0, x, y, item["type"], (item.get("says", []) + ["", "", ""])[:3]))
    for item in recipe.get("npcs", []):
        level, x, y = home(item["at"])
        script = item.get("script", "")
        if "scriptfile" in item:
            script = (folder / item["scriptfile"]).read_text("utf-8")
        level.npcs.append((0, item.get("image", ""), x, y, "\n".join(script) if isinstance(script, list) else script.strip("\n")))


def build(recipe, folder, assets):
    names = Names(find_names(recipe["names"], folder), assets)
    columns, rows = recipe.get("size", (1, 1))
    title = recipe["title"].lower()
    if not re.fullmatch(r"[a-z0-9_-]+", title):
        raise ValueError("title takes only letters, digits, _ and -")
    canvas = Canvas(columns, rows, names, recipe.get("seed", 1))
    if "base" in recipe:
        path = assets.find(recipe["base"])
        if not path:
            raise ValueError(f"base level not found: {recipe['base']}")
        base = Level.read(path)
        for index, grid in base.layers.items():
            canvas.layer(index)[:SIDE, :SIDE] = grid
    for step in recipe["draw"]:
        kinds = [k for k in ("fill", "terrain", "stamp", "scatter") if k in step]
        if len(kinds) != 1:
            raise ValueError(f"a step needs exactly one of fill, terrain, stamp or scatter: {step}")
        getattr(canvas, kinds[0])(step)
    levels = {}
    for row in range(rows):
        for column in range(columns):
            level = Level(f"{title}.nw" if columns == rows == 1 else level_title(title, column, row, columns))
            level.layers = {i: g[row * SIDE:(row + 1) * SIDE, column * SIDE:(column + 1) * SIDE].copy()
                            for i, g in canvas.layers.items()}
            level.layer(0)
            level.layers = {i: g for i, g in level.layers.items() if i == 0 or (g >= 0).any()}
            holes = int((level.layers[0] < 0).sum())
            if holes:
                canvas.notes.append(f"{level.title}: {holes} places of layer 0 have no tile, they are walls in the game")
            levels[column, row] = level
    if "base" in recipe:
        for kind in ("links", "signs", "chests", "baddies", "npcs"):
            getattr(levels[0, 0], kind).extend(getattr(base, kind))
    add_objects(recipe, levels, folder)
    files = {level.title: level.text() for level in levels.values()}
    if len(levels) > 1:
        lines = ["GRMAP001", f"WIDTH {columns}", f"HEIGHT {rows}", "LEVELNAMES"]
        lines += [",".join(f'"{levels[c, r].title}"' for c in range(columns)) for r in range(rows)]
        files[f"{title}.gmap"] = "\r\n".join([*lines, "LEVELNAMESEND"]) + "\r\n"
    return files, canvas.notes, names.tileset


def find_names(name, folder):
    for place in (folder / name, TILENAMES / name):
        if place.is_file():
            return place
    raise ValueError(f"names file not found: {name}")


def dump_names(data):
    """One name per line, so that the file stays easy to edit."""
    def part(entries):
        return "{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v)}" for k, v in entries.items()) + "\n }"
    head = ",\n".join(f" {json.dumps(k)}: {json.dumps(v)}" for k, v in data.items() if k not in ("names", "edges"))
    edges = ",\n".join(f"  {json.dumps(k)}: " + json.dumps(v) for k, v in data.get("edges", {}).items())
    return "{\n" + head + ',\n "names": ' + part(data["names"]) + ',\n "edges": {\n' + edges + "\n }\n}\n"


def main():
    cli = argparse.ArgumentParser(description="Build levels from a JSON recipe.", allow_abbrev=False)
    cli.add_argument("recipe", nargs="?", help="the recipe, a .json file")
    cli.add_argument("--out", default=".", metavar="FOLDER", help="where to write the levels")
    cli.add_argument("--force", action="store_true", help="overwrite levels that exist")
    cli.add_argument("--learn", metavar="TERRAIN", help="learn the edges of this name from finished levels")
    cli.add_argument("--names", metavar="FILE", help="with --learn: the names file to update")
    cli.add_argument("--levels", metavar="PATTERN", help='with --learn: the levels, for example "town_*"')
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    assets = Assets([*args.root, *DEFAULT_ROOTS])
    try:
        if args.learn:
            if not args.names or not args.levels:
                cli.error("--learn needs --names and --levels")
            names = Names(find_names(args.names, Path(".")), assets)
            count, found, kinds = learn(names, args.learn, args.levels)
            Path(names.path).write_text(dump_names(names.data), "utf-8")
            return print(f"{args.learn}: {found} tiles in {count} level(s), {kinds} arrangements -> {names.path}")
        if not args.recipe:
            cli.error("give a recipe, or --learn")
        source = Path(args.recipe)
        files, notes, tileset = build(json.loads(source.read_text("utf-8")), source.resolve().parent, assets)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    except (KeyError, IndexError, TypeError) as error:
        sys.exit(f"the recipe or the names file is not complete: {type(error).__name__} {error}")
    out = Path(args.out)
    taken = [n for n in files if (out / n).exists()]
    if taken and not args.force:
        sys.exit(f"already there: {', '.join(taken[:6])}. Use another title or --force.")
    out.mkdir(parents=True, exist_ok=True)
    for name, text in files.items():
        (out / name).write_bytes(text.encode("utf-8"))
    print(f"{len(files)} file(s) -> {out.resolve()}: {', '.join(list(files)[:8])}" + (" ..." if len(files) > 8 else ""))
    print(f"  the names belong to the tileset {tileset}: the level needs that tiledef")
    for note in notes:
        print("  note: " + note)
    target = next((n for n in files if n.endswith(".gmap")), next(iter(files)))
    print(f"  look: python '{(TOOLS / 'render_level.py').as_posix()}' '{(out / target).as_posix()}' --tileset {tileset}")
    print(f"  test: python '{(TOOLS / 'check_level.py').as_posix()}' '{(out / target).as_posix()}' --tileset {tileset}")


if __name__ == "__main__":
    main()

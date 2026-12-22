# Checks .nw levels and .gmap files for what the server drops silently and for places that do not work in the game.
# Usage:   python check_level.py town.gmap
# Manual:  docs/tools/levels.md. Exit code 1 when there are errors.
import argparse
import sys
from pathlib import Path

import numpy

from level_format import EMPTY, SIDE, Gmap, blocks, open_world, tile_types, world_arguments


def number(text):
    try:
        return float(text)
    except ValueError:
        return None


class Report:
    def __init__(self):
        self.errors, self.warnings = [], []

    def error(self, where, text):
        self.errors.append(f"{where}: {text}")

    def warn(self, where, text):
        self.warnings.append(f"{where}: {text}")


def flood(open_tiles, starts):
    """Every open tile that can be walked to from the starts, in the four directions."""
    reached, stack = numpy.zeros_like(open_tiles), [s for s in starts if open_tiles[s]]
    while stack:
        y, x = stack.pop()
        if reached[y, x] or not open_tiles[y, x]:
            continue
        reached[y, x] = True
        for ny, nx in ((y - 1, x), (y + 1, x), (y, x - 1), (y, x + 1)):
            if 0 <= ny < open_tiles.shape[0] and 0 <= nx < open_tiles.shape[1] and not reached[ny, nx]:
                stack.append((ny, nx))
    return reached


def body_places(walls):
    """Where the player fits: the body is 2 x 2 tiles. The place [y, x] has the body on the tiles x-1, x and y-1, y."""
    open_tiles = ~numpy.pad(walls, 1, mode="edge")
    return open_tiles[:-1, :-1] & open_tiles[1:, :-1] & open_tiles[:-1, 1:] & open_tiles[1:, 1:]


def body_tiles(places):
    """The tiles of the level that the body covers from these places."""
    return places[:-1, :-1] | places[1:, :-1] | places[:-1, 1:] | places[1:, 1:]


def can_touch(fits, x, y, width, height):
    """A link works when the point one tile ahead of the middle of the player is in it."""
    for row, column in numpy.argwhere(fits):
        for px, py in ((column - 1, row), (column + 1, row), (column, row - 1), (column, row + 1)):
            if x <= px <= x + width and y <= py <= y + height:
                return True
    return False


def rectangle(x, y, width, height):
    """The part of a rectangle that is inside the level, as slices."""
    return (slice(max(0, y), min(SIDE, y + max(1, height))), slice(max(0, x), min(SIDE, x + max(1, width))))


def check(world, level, report, seams=()):
    """seams: the sides that touch another level of the same gmap."""
    tileset, name = world.tileset(level), level.title
    for line, text in level.problems:
        report.error(f"{name}:{line}", text)
    walls, floor = level.walls(tileset.types), level.layers[0]
    fits = body_places(walls)
    if tileset.missing:
        report.error(name, f"tileset image {tileset.image} not found")
    empty = int((floor == EMPTY).sum())
    if empty:
        report.warn(name, f"{empty} places of layer 0 are empty (tile 2047)")
    for index, grid in sorted(level.layers.items()):
        used = numpy.unique(grid[(grid >= 0) & (grid != EMPTY)])
        blank = [t for t in used.tolist() if tileset.empty[t]]
        if blank and not tileset.missing:
            report.warn(name, f"layer {index} uses {len(blank)} tile(s) that are empty in {tileset.image}: "
                        + ", ".join(map(str, blank[:8])))
        if index and blocks(tileset.types[used]).any():
            report.warn(name, f"layer {index} has blocking tiles: they stop the player too, also under what looks like a roof")
    if tileset.kind in (1, 2):
        other = blocks(tile_types(0))
        differs = int((other[floor.clip(0)] != blocks(tileset.types)[floor.clip(0)]).sum())
        if differs:
            report.warn(name, f"tileset type {tileset.kind}: the server knows only the walls of type 0, {differs} places of "
                        "layer 0 differ for server-side onwall, onwater and tiletype")

    for line, target, x, y, width, height, newx, newy in level.links:
        where = f"{name}:{line}"
        if not (0 <= x < SIDE and 0 <= y < SIDE and x + width > 0 and y + height > 0):
            report.error(where, f"LINK to {target} is outside the level")
            continue
        if width < 1 or height < 1:
            report.warn(where, f"LINK to {target} has no size")
        if not can_touch(fits, x, y, width, height):
            report.warn(where, f"LINK to {target} cannot be touched: the player is 2 x 2 tiles and does not fit in front of it")
        path = world.find_level(target)
        if not path:
            report.error(where, f"LINK to {target}: the level does not exist")
            continue
        to = (number(newx), number(newy))
        if target.lower().endswith(".gmap") or None in to or -1 in to:
            continue
        try:
            other = world.level(target.lower())
        except ValueError as error:
            report.error(where, str(error))
            continue
        # The feet of the player are at x + 1.5, y + 2.
        column, row = int(to[0] + 1.5), int(to[1] + 2)
        if not (0 <= column < SIDE and 0 <= row < SIDE):
            report.error(where, f"LINK arrives outside {target} at {newx}, {newy}")
        elif other.walls(world.tileset(other).types)[row, column]:
            report.warn(where, f"LINK arrives inside a wall of {target} at {newx}, {newy}")

    for line, x, y, item, _ in level.chests:
        if not (0 <= x < SIDE and 0 <= y < SIDE):
            report.error(f"{name}:{line}", f"CHEST {item} is outside the level")
    for line, x, y, words in level.signs:
        if not words.strip():
            report.warn(f"{name}:{line}", "SIGN without text")
    missing = {}
    for line, image, x, y, script in level.npcs:
        where = f"{name}:{line}"
        if image and not world.assets.find(image):
            missing.setdefault(image, []).append(line)
        if not (0 <= x < SIDE and 0 <= y < SIDE):
            report.warn(where, f"NPC {image or '-'} is outside the level at {x:g}, {y:g}")
        if not image and not script.strip():
            report.warn(where, "NPC without image and script")
        if "//#GS2" in script or "//#GS1" in script:
            report.warn(where, "the script has a //#GS2 or //#GS1 line; the only header is //#CLIENTSIDE")

    for image, lines in missing.items():
        report.warn(f"{name}:{lines[0]}", f"NPC image not found: {image}"
                    + (f" ({len(lines)} NPCs)" if len(lines) > 1 else ""))

    # Places that nobody can walk to.
    starts = []
    for _, _, x, y, width, height, _, _ in level.links:
        rows, columns = rectangle(x - 1, y - 1, width + 2, height + 2)
        starts += [(r, c) for r in range(rows.start, rows.stop) for c in range(columns.start, columns.stop)]
    edge = {"left": [(i, 0) for i in range(SIDE)], "right": [(i, SIDE - 1) for i in range(SIDE)],
            "up": [(0, i) for i in range(SIDE)], "down": [(SIDE - 1, i) for i in range(SIDE)]}
    starts += [place for side in seams for place in edge[side]]
    if starts:
        walked = flood(~walls, starts)
        lost = ~walls & ~walked
        begin = [(r + dy, c + dx) for r, c in starts for dy in (0, 1) for dx in (0, 1)]
        rooms = body_tiles(fits & ~flood(fits, begin)) & walked
        if rooms.sum() >= 16:
            y, x = map(int, numpy.argwhere(rooms)[0])
            report.warn(name, f"{int(rooms.sum())} open tiles are behind passages of 1 tile, the first at {x}, {y}: "
                        "the player needs 2")
        for line, x, y, item, _ in level.chests:
            near = lost[rectangle(x - 1, y - 1, 4, 4)] | walls[rectangle(x - 1, y - 1, 4, 4)]
            if near.size and near.all():
                report.error(f"{name}:{line}", f"CHEST {item} at {x}, {y} cannot be reached")
        if lost.sum() >= 16:
            y, x = map(int, numpy.argwhere(lost)[0])
            report.warn(name, f"{int(lost.sum())} open tiles cannot be reached from a link or an edge, the first at {x}, {y}")


def check_gmap(world, path, report):
    gmap = Gmap(path)
    for line, text in gmap.problems:
        report.error(f"{gmap.title}:{line}" if line else gmap.title, text)
    places, levels = {}, {}
    for column, row, title in gmap.cells():
        if title in places:
            report.error(gmap.title, f"{title} is listed twice, at {places[title]} and {(column, row)}")
        places[title] = (column, row)
        try:
            level = world.level(title)
        except ValueError as error:
            report.error(gmap.title, str(error))
            continue
        if not level:
            report.error(gmap.title, f"level not found: {title} (column {column}, row {row})")
        else:
            levels[column, row] = level
    for (column, row), level in levels.items():
        sides = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}
        check(world, level, report, [s for s, (dx, dy) in sides.items() if (column + dx, row + dy) in levels])
        mine = level.walls(world.tileset(level).types)
        for side, (dx, dy), a, b in (("right", (1, 0), numpy.s_[:, -1], numpy.s_[:, 0]),
                                     ("bottom", (0, 1), numpy.s_[-1, :], numpy.s_[0, :])):
            other = levels.get((column + dx, row + dy))
            if not other:
                continue
            differ = numpy.flatnonzero(mine[a] != other.walls(world.tileset(other).types)[b])
            if len(differ) >= 8:
                report.warn(level.title, f"at the {side} edge {len(differ)} of 64 places are open on one side and a wall in "
                            f"{other.title}, the first at {int(differ[0])}")
    kinds = {world.tileset(l).image + f", type {world.tileset(l).kind}" for l in levels.values()}
    if len(kinds) > 1:
        report.warn(gmap.title, "its levels use different tilesets (" + "; ".join(sorted(kinds))
                    + "): the client draws the whole screen with the one of the level the player is in")
    return len(levels)


def main():
    cli = argparse.ArgumentParser(description="Check levels and gmaps.", allow_abbrev=False)
    cli.add_argument("target", nargs="+", help="levels or gmaps: paths, or names that are searched")
    cli.add_argument("--quiet", action="store_true", help="only errors")
    world_arguments(cli)
    args = cli.parse_args()
    failed = False
    for target in args.target:
        report = Report()
        try:
            world = open_world(target, args)
            if world.path.lower().endswith(".gmap"):
                count = check_gmap(world, world.path, report)
            else:
                check(world, world.level(Path(world.path).name.lower()), report)
                count = 1
        except ValueError as error:
            report.error(target, str(error))
            count = 0
        print(f"{target}: {count} level(s), {len(report.errors)} error(s), {len(report.warnings)} warning(s)")
        for text in report.errors:
            print("  ERROR " + text)
        if not args.quiet:
            for text in report.warnings:
                print("  warning " + text)
        failed |= bool(report.errors)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

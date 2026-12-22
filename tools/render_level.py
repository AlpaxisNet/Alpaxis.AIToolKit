# Draws a .nw level or a whole .gmap to a PNG, with the tileset (type 0 or 1) and the collision of the client.
# Usage:   python render_level.py town.gmap --scale 0.25
#          python render_level.py town_b2 --collision --objects
# Manual:  docs/tools/levels.md.
import argparse
import sys
from pathlib import Path

import numpy
from PIL import Image, ImageDraw

from level_format import (SIDE, TILE, TYPE_COLORS, TYPE_NAMES, Gmap, blocks, open_world, paint, world_arguments)

MAX_SIDE = 16384


def shade_types(image, level, types):
    """Tints every tile that is not plain floor with the colour of its type; walls also get a cross."""
    cover = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw, wall, used = ImageDraw.Draw(cover), level.walls(types), set()
    for y in range(SIDE):
        for x in range(SIDE):
            kinds = [int(types[g[y, x]]) for g in level.layers.values() if g[y, x] >= 0]
            solid = [k for k in kinds if blocks(numpy.uint8(k))]
            kind = solid[0] if solid else next((k for k in kinds if k), 0)
            if wall[y, x] and not solid:
                kind = 22
            if not kind:
                continue
            used.add(kind)
            left, top = x * TILE, y * TILE
            color = TYPE_COLORS.get(kind, (255, 255, 255))
            draw.rectangle((left, top, left + TILE - 1, top + TILE - 1), fill=(*color, 110))
            if wall[y, x]:
                draw.line((left, top, left + TILE - 1, top + TILE - 1), fill=(*color, 230))
    return Image.alpha_composite(image.convert("RGBA"), cover).convert("RGB"), used


def draw_npcs(image, level, assets, notes):
    for _, name, x, y, _ in sorted(level.npcs, key=lambda n: n[3]):
        if not name:
            continue
        frames = assets.image(name)
        if not frames:
            notes.append(f"{level.title}: NPC image not found: {name}")
            continue
        picture = frames[0][0]
        image.paste(picture, (int(x * TILE), int(y * TILE)), picture)


def draw_objects(image, level):
    draw = ImageDraw.Draw(image)

    def box(x, y, width, height, color, text):
        at = (x * TILE, y * TILE, (x + width) * TILE - 1, (y + height) * TILE - 1)
        draw.rectangle(at, outline=color, width=2)
        left, top = max(0, min(at[0], image.width - 6 * len(text))), max(0, at[1] - 12)
        draw.rectangle((left, top, left + 6 * len(text) + 2, top + 11), fill=(0, 0, 0))
        draw.text((left + 1, top), text, fill=color)

    for _, target, x, y, width, height, _, _ in level.links:
        box(x, y, max(width, 1), max(height, 1), (90, 220, 255), "> " + target)
    for _, x, y, _ in level.signs:
        box(x, y, 2, 1, (255, 230, 120), "sign")
    for _, x, y, item, _ in level.chests:
        box(x, y, 2, 2, (255, 170, 60), item)
    for _, x, y, kind, _ in level.baddies:
        box(x, y, 2, 2, (255, 90, 90), f"baddy {kind}")
    for _, name, x, y, _ in level.npcs:
        box(x, y, 2, 2, (190, 140, 255), name or "npc")


def draw_grid(image, step):
    draw = ImageDraw.Draw(image)
    for at in range(0, image.width, step * TILE):
        draw.line((at, 0, at, image.height), fill=(255, 255, 255))
        draw.text((at + 2, 1), str(at // TILE), fill=(255, 255, 255))
    for at in range(0, image.height, step * TILE):
        draw.line((0, at, image.width, at), fill=(255, 255, 255))
        draw.text((2, at + 1), str(at // TILE), fill=(255, 255, 255))


def picture(world, level, args, step, used):
    tileset = world.tileset(level)
    image = paint(level, tileset, step, args.layers)
    if args.npcs:
        draw_npcs(image, level, world.assets, world.notes)
    if args.collision:
        image, kinds = shade_types(image, level, tileset.types)
        used |= kinds
    if args.objects:
        draw_objects(image, level)
    return image


def shrink(image, scale):
    size = (max(1, round(image.width * scale)), max(1, round(image.height * scale)))
    if size == image.size:
        return image
    return image.resize(size, Image.Resampling.NEAREST if scale > 1 else Image.Resampling.BOX)


def draw_target(world, args, step, used):
    if not world.path.lower().endswith(".gmap"):
        level = world.level(Path(world.path).name.lower())
        image = picture(world, level, args, step, used)
        if args.grid:
            draw_grid(image, args.grid)
        if args.crop:
            x, y, width, height = args.crop
            image = image.crop((x * TILE, y * TILE, (x + width) * TILE, (y + height) * TILE))
        return shrink(image, args.scale)
    gmap = Gmap(world.path)
    world.notes += [f"line {line}: {text}" for line, text in gmap.problems]
    x0, y0, width, height = args.crop or (0, 0, gmap.width * SIDE, gmap.height * SIDE)
    side = round(SIDE * TILE * args.scale)
    if max(width, height) * TILE * args.scale > MAX_SIDE:
        sys.exit(f"The picture would be larger than {MAX_SIDE} pixels. Use --scale "
                 f"{MAX_SIDE / (max(width, height) * TILE):.3f} or less, or --crop.")
    canvas = Image.new("RGB", (round(width * TILE * args.scale), round(height * TILE * args.scale)))
    for column, row, title in gmap.cells():
        if not (column * SIDE < x0 + width and (column + 1) * SIDE > x0
                and row * SIDE < y0 + height and (row + 1) * SIDE > y0):
            continue
        level = world.level(title)
        if not level:
            world.notes.append(f"level not found: {title}")
            continue
        image = picture(world, level, args, step, used)
        if args.grid:
            draw_grid(image, args.grid)
        canvas.paste(image if side == image.width else shrink(image, side / image.width),
                     (round((column * SIDE - x0) * TILE * args.scale), round((row * SIDE - y0) * TILE * args.scale)))
    return canvas


def main():
    cli = argparse.ArgumentParser(description="Draw a level or a gmap to a PNG.", allow_abbrev=False)
    cli.add_argument("target", help="level or gmap: a path, or a name that is searched in the known folders")
    cli.add_argument("--out", help="picture to write (default: <name>.png, or .gif with --animate)")
    cli.add_argument("--scale", type=float, default=1.0, help="0.25 for a quarter of the size, 2 to enlarge")
    cli.add_argument("--crop", metavar="X,Y,W,H", help="only this rectangle, in tiles (of the gmap for a gmap)")
    cli.add_argument("--layers", metavar="0,1", help="only these layers")
    cli.add_argument("--collision", action="store_true", help="show the tile types; walls are crossed")
    cli.add_argument("--objects", action="store_true", help="outline links, signs, chests, baddies and NPCs")
    cli.add_argument("--npcs", action="store_true", help="draw the images of the NPCs (their scripts do not run)")
    cli.add_argument("--grid", type=int, metavar="TILES", help="a line every so many tiles")
    cli.add_argument("--animate", action="store_true", help="save a GIF of the four steps of the animated tiles")
    world_arguments(cli)
    args = cli.parse_args()
    try:
        args.layers = {int(n) for n in args.layers.split(",")} if args.layers else None
        args.crop = tuple(int(n) for n in args.crop.split(",")) if args.crop else None
        if args.crop and (len(args.crop) != 4 or min(args.crop[2:]) < 1):
            cli.error("--crop takes X,Y,W,H")
        if args.scale <= 0:
            cli.error("--scale must be above 0")
        world, used = open_world(args.target, args), set()
        images = [draw_target(world, args, step, used) for step in range(4 if args.animate else 1)]
    except ValueError as error:
        sys.exit(str(error))
    out = Path(args.out or Path(world.path).stem + (".gif" if args.animate else ".png"))
    out.parent.mkdir(parents=True, exist_ok=True)
    if args.animate:
        images[0].save(out, save_all=True, append_images=images[1:], duration=150, loop=0)
    else:
        images[0].save(out)
    print(f"{Path(world.path).name}: {images[0].width}x{images[0].height} px -> {out.resolve()}")
    for image, kind, overlays in world.tilesets:
        print(f"  tileset {image}, type {kind}" + "".join(f", overlay {o[0]} at {o[1]},{o[2]}" for o in overlays))
    if len({key[:2] for key in world.tilesets}) > 1:
        print("  note: the client draws everything on the screen with the tileset of the level the player stands in,")
        print("        so near the edge between two tilesets the neighbour looks different from this picture")
    for kind in sorted(used):
        print(f"  colour {'#%02x%02x%02x' % TYPE_COLORS.get(kind, (255, 255, 255))}: type {kind}, {TYPE_NAMES.get(kind, '?')}")
    for note in dict.fromkeys(world.notes):
        print("  note: " + note)


if __name__ == "__main__":
    main()

# Compares a screenshot of the game with a picture of render_level.py: finds the place, then marks what is different.
# Usage:   python compare_image.py screenshot.png level.png
# Manual:  docs/tools/levels.md.
import argparse
import sys
from pathlib import Path

import numpy
from PIL import Image

TILE = 16


def grey(image):
    return numpy.asarray(image.convert("L"), dtype=numpy.float64)


def locate(big, small):
    """Best place of small in big, and how well it fits (1 is the same), by normalised correlation."""
    height, width = small.shape
    shape = [n + m - 1 for n, m in zip(big.shape, small.shape)]
    shape = [2 ** int(numpy.ceil(numpy.log2(n))) for n in shape]
    pattern = small - small.mean()
    power = numpy.sqrt((pattern ** 2).sum())
    if not power:
        raise ValueError("the part of the screenshot has only one colour; choose another one with --part")
    spectrum = numpy.fft.rfft2(big, shape)
    match = numpy.fft.irfft2(spectrum * numpy.conj(numpy.fft.rfft2(pattern, shape)), shape)
    match = match[:big.shape[0] - height + 1, :big.shape[1] - width + 1]

    def sums(values):
        total = numpy.pad(values.cumsum(0).cumsum(1), ((1, 0), (1, 0)))
        return total[height:, width:] - total[:-height, width:] - total[height:, :-width] + total[:-height, :-width]

    spread = numpy.sqrt(numpy.maximum(sums(big ** 2) - sums(big) ** 2 / (height * width), 1e-3))
    score = match / (spread * power)
    y, x = numpy.unravel_index(int(score.argmax()), score.shape)
    return int(x), int(y), float(score[y, x])


def main():
    cli = argparse.ArgumentParser(description="Compare a screenshot with a render.", allow_abbrev=False)
    cli.add_argument("screenshot")
    cli.add_argument("render", help="a picture at full size (--scale 1), larger than the screenshot shows")
    cli.add_argument("--zoom", type=float, help="how much the game enlarges its pixels (default: tries 1, 1.25, 1.5, 2 and 3)")
    cli.add_argument("--crop", metavar="X,Y,W,H", help="only this part of the screenshot, to leave out windows and the HUD")
    cli.add_argument("--part", metavar="X,Y,W,H", help="the part that is searched for (default: a third in the middle)")
    cli.add_argument("--tolerance", type=int, default=12, help="allowed difference of a colour value (default 12)")
    cli.add_argument("--out", default="compare.png")
    args = cli.parse_args()
    try:
        shot, render = (Image.open(p).convert("RGB") for p in (args.screenshot, args.render))
        if args.crop:
            x, y, width, height = map(int, args.crop.split(","))
            shot = shot.crop((x, y, x + width, y + height))
        big, best = grey(render), None
        for zoom in [args.zoom] if args.zoom else (1, 1.25, 1.5, 2, 3):
            view = shot if zoom == 1 else shot.resize((round(shot.width / zoom), round(shot.height / zoom)), Image.Resampling.BOX)
            if args.part:
                x, y, width, height = (round(int(v) / zoom) for v in args.part.split(","))
            else:
                x, y, width, height = view.width // 3, view.height // 3, view.width // 3, view.height // 3
            width, height = min(width, render.width), min(height, render.height)
            if width < 8 or height < 8:
                continue
            left, top, score = locate(big, grey(view)[y:y + height, x:x + width])
            if best is None or score > best[0] + 1e-6:
                best = (score, zoom, view, left - x, top - y)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    if not best:
        sys.exit("the screenshot is too small")
    score, zoom, view, left, top = best
    box = (max(0, left), max(0, top), min(render.width, left + view.width), min(render.height, top + view.height))
    mine, game = render.crop(box), view.crop((box[0] - left, box[1] - top, box[2] - left, box[3] - top))
    differs = (numpy.abs(numpy.asarray(mine, dtype=int) - numpy.asarray(game, dtype=int)).max(axis=2) > args.tolerance)
    marked = numpy.asarray(game, dtype=int) // 3
    marked[differs] = (255, 40, 40)
    sheet = Image.new("RGB", (mine.width * 3 + 8, mine.height), (255, 255, 255))
    for place, image in enumerate((game, mine, Image.fromarray(marked.astype(numpy.uint8), "RGB"))):
        sheet.paste(image, (place * (mine.width + 4), 0))
    sheet.save(args.out)
    print(f"place {left},{top} in the render (tile {left / TILE:.1f},{top / TILE:.1f}), zoom {zoom:g}, fit {score:.2f}")
    print(f"{100 * (1 - differs.mean()):.1f}% of {mine.width}x{mine.height} pixels are the same -> {Path(args.out).resolve()}")
    if score < 0.6:
        print("note: the fit is poor, the place is probably wrong. Give --crop, --part or --zoom.")
    tiles = {}
    for y, x in numpy.argwhere(differs):
        key = (int(x + box[0]) // TILE, int(y + box[1]) // TILE)
        tiles[key] = tiles.get(key, 0) + 1
    worst = sorted((t for t in tiles.items() if t[1] >= TILE * TILE // 4), key=lambda t: -t[1])
    if worst:
        print(f"{len(worst)} tiles differ clearly: " + " ".join(f"{x},{y}" for (x, y), _ in worst[:20]))


if __name__ == "__main__":
    main()

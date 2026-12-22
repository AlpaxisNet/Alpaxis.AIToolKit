# Draws the pictures of the examples in demo/. They are simple on purpose, and free to use for anything.
# Usage:   python make_demo.py
import random
from pathlib import Path

from PIL import Image, ImageDraw

OUT, T = Path(__file__).resolve().parent / "demo", 16
random.seed(4)


def ground(size, base, specks, count):
    image = Image.new("RGBA", size, base)
    for _ in range(count):
        x, y = random.randrange(size[0]), random.randrange(size[1])
        image.putpixel((x, y), random.choice(specks))
        image.putpixel((x, max(0, y - 1)), random.choice(specks))
    return image


GRASS = ((92, 148, 72, 255), [(76, 128, 60, 255), (112, 168, 84, 255)])
sheet = Image.new("RGBA", (16 * T, 8 * T))
for column in range(3):
    sheet.paste(ground((T, T), *GRASS, 4 + 3 * column), (column * T, 0))
sheet.paste(ground((T, T), (176, 136, 88, 255), [(156, 116, 72, 255), (196, 156, 104, 255)], 8), (3 * T, 0))
for step in range(4):  # water: four steps in a row
    tile = Image.new("RGBA", (T, T), (56, 112, 176, 255))
    draw = ImageDraw.Draw(tile)
    draw.line(((step * 4) % 16, 5, (step * 4) % 16 + 5, 5), fill=(120, 176, 224, 255))
    draw.line(((step * 4 + 8) % 16, 12, (step * 4 + 8) % 16 + 4, 12), fill=(120, 176, 224, 255))
    sheet.paste(tile, ((4 + step) * T, 0))
for step in range(4):  # flower: four steps in a row, transparent around it
    tile = Image.new("RGBA", (T, T))
    draw = ImageDraw.Draw(tile)
    lean = (0, 1, 0, -1)[step]
    draw.line((8, 14, 8 + lean, 8), fill=(48, 96, 48, 255))
    draw.ellipse((5 + lean, 4, 11 + lean, 10), fill=(224, 80, 96, 255), outline=(136, 32, 56, 255))
    draw.rectangle((7 + lean, 6, 9 + lean, 8), fill=(248, 216, 96, 255))
    sheet.paste(tile, ((8 + step) * T, 0))
tree = Image.new("RGBA", (3 * T, 4 * T))
draw = ImageDraw.Draw(tree)
draw.rectangle((18, 38, 29, 61), fill=(112, 72, 40, 255), outline=(56, 32, 24, 255))
draw.ellipse((1, 1, 46, 46), fill=(48, 112, 56, 255), outline=(24, 56, 32, 255))
draw.ellipse((9, 6, 32, 26), fill=(80, 148, 72, 255))
sheet.paste(tree, (0, T))
rock = Image.new("RGBA", (T, T))
ImageDraw.Draw(rock).ellipse((1, 3, 14, 14), fill=(136, 136, 144, 255), outline=(64, 64, 80, 255))
sheet.paste(rock, (3 * T, T))
house = Image.new("RGBA", (6 * T, 5 * T))
draw = ImageDraw.Draw(house)
draw.rectangle((0, 40, 95, 79), fill=(208, 184, 144, 255), outline=(80, 56, 40, 255))
draw.polygon(((0, 44), (12, 2), (83, 2), (95, 44)), fill=(168, 64, 56, 255), outline=(80, 24, 32, 255))
for y in range(10, 44, 8):
    draw.line((10 - y // 8, y, 85 + y // 8, y), fill=(128, 40, 48, 255))
draw.rectangle((32, 56, 63, 79), fill=(96, 56, 32, 255), outline=(48, 24, 16, 255))
sheet.paste(house, (4 * T, T))

smoke = Image.new("RGBA", (24, 24))
draw = ImageDraw.Draw(smoke)
for size, alpha in ((11, 50), (9, 90), (6, 140)):
    draw.ellipse((12 - size, 12 - size, 11 + size, 11 + size), fill=(208, 208, 216, alpha))
spark = Image.new("RGBA", (4 * 32, 32))
draw = ImageDraw.Draw(spark)
for frame, size in enumerate((5, 14, 11, 6)):
    x, small = 16 + 32 * frame, size // 4 + 1
    draw.polygon(((x, 16 - size), (x + small, 16 - small), (x + size, 16), (x + small, 16 + small), (x, 16 + size),
                  (x - small, 16 + small), (x - size, 16), (x - small, 16 - small)), fill=(255, 208, 96, 255))
    draw.ellipse((x - small, 16 - small, x + small, 16 + small), fill=(255, 255, 240, 255))

OUT.mkdir(exist_ok=True)
for name, image in (("demo_art.png", sheet), ("demo_smoke.png", smoke), ("demo_spark.png", spark)):
    image.save(OUT / name)
print(f"{OUT}: demo_art.png, demo_smoke.png, demo_spark.png")

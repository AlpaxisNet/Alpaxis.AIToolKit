# Shared code of the level tools: tilesets (types 0 and 1), .nw levels and .gmap files, read as the client reads them.
# Manual: docs/tools/levels.md. Needs Python 3.10+, Pillow and numpy.
import json
import re
import sys
from pathlib import Path

import numpy
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from kit_config import DEFAULT_ROOTS, place, tiledef_settings  # noqa: E402
from render_animation import Assets  # noqa: E402

SIDE, TILE = 64, 16
EMPTY, NOTHING = 0x7FF, -1  # empty place of layer 0, and of the layers above
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"
CODE = {c: i for i, c in enumerate(B64)}
END = {"SIGN": "SIGNEND", "BADDY": "BADDYEND", "NPC": "NPCEND", "HEIGHTS": "HEIGHTSEND"}
CHESTS = ("greenrupee bluerupee redrupee bombs darts heart glove1 bow bomb shield sword fullheart superbomb battleaxe "
          "goldensword mirrorshield glove2 lizardshield lizardsword goldrupee fireball fireblast nukeshot joltbomb "
          "spinattack").split()
FLOWERS = (0x10, 0x835, 0x836, 0x837)  # the animated tile of tileset type 0

TYPE_NAMES = {0: "walkable", 2: "hurt underground", 3: "chair", 4: "bed, upper half", 5: "bed, lower half", 6: "swamp",
              7: "lava swamp", 8: "near water", 9: "near lava", 10: "type 10", 11: "water", 12: "lava",
              20: "throw-through", 21: "jump stone", 22: "blocking"}
TYPE_COLORS = {0: (70, 70, 70), 2: (200, 0, 120), 3: (200, 160, 60), 4: (220, 120, 60), 5: (240, 180, 120),
               6: (90, 120, 60), 7: (140, 60, 30), 8: (90, 160, 200), 9: (200, 110, 60), 10: (240, 240, 240),
               11: (30, 90, 220), 12: (230, 60, 20), 20: (230, 220, 60), 21: (160, 90, 220), 22: (200, 40, 40)}

_tables = json.loads((Path(__file__).parent / "tiletypes.json").read_text("utf-8"))
_tables = {int(k): numpy.frombuffer(bytes.fromhex(v), dtype=numpy.uint8) for k, v in _tables.items()}


def tile_types(kind):
    """Type of each of the 4096 tiles. Types 1 and 2 share a table; type 5 has none, everything is walkable."""
    if kind == 5:
        return numpy.zeros(4096, dtype=numpy.uint8)
    return _tables[0 if kind == 0 else 1]


def blocks(types):
    return (types == 4) | (types >= 20)


def tile_cell(tile):
    """Column and row in the 128 x 32 tileset picture."""
    return tile // 512 * 16 + tile % 16, tile % 512 // 16


def cell_tile(column, row):
    if not (0 <= column < 128 and 0 <= row < 32):
        raise ValueError(f"the tileset has no tile at column {column}, row {row}")
    return column // 16 * 512 + row * 16 + column % 16


def outside_tile(kind):
    return 632 if kind == 0 else 32


# ---------------------------------------------------------------- tilesets


class Tiledefs:
    """The list that addtiledef and addtiledef2 fill. For a level the longest matching prefix wins."""

    def __init__(self):
        self.items = []  # (image, prefix, type, x, y); type 4 is an overlay

    def add(self, image, prefix, kind, x=0, y=0):
        image, prefix = (t.replace("\\", "/").rsplit("/", 1)[-1].lower() for t in (image, prefix))
        # As the client: a tileset removes every definition of the same prefix, an overlay only the one at its place.
        self.items = [d for d in self.items
                      if d[1] != prefix or (kind == 4 and (d[2] != 4 or d[3:] != (x, y)))]
        self.items.append((image, prefix, kind, x, y))

    def load(self, path):
        """A tiledefs<server>.txt of the client."""
        for line in Path(path).read_text("latin-1").splitlines():
            fields = [f.strip().strip('"') for f in line.split(",")]
            if len(fields) >= 3 and re.fullmatch(r"\d+", fields[2]):
                place = [int(f) if re.fullmatch(r"-?\d+", f) else 0 for f in fields[3:5]]
                self.items.append((fields[0].lower(), fields[1].lower(), int(fields[2]), *(place if len(place) == 2 else (0, 0))))

    def read_script(self, text, level=""):
        """The addtiledef calls of a script that have plain values. this.level and #L stand for the level."""
        text = re.sub(r"//[^\n]*", "", text)
        for two, bracket, plain in re.findall(r"\baddtiledef(2?)\s*(?:\(([^;\n]*)\)|\s([^;\n(]*))\s*;?", text, re.I):
            fields = [f.strip().strip('"') for f in (bracket or plain).split(",")]
            if len(fields) < (4 if two else 3) or not all(re.fullmatch(r"-?\d+", f) for f in fields[2:4 if two else 3]):
                continue
            prefix = level if re.fullmatch(r"(this\.|player\.)?level(\.name)?|#L", fields[1], re.I) else fields[1]
            if not re.fullmatch(r"[\w .()'-]*\.\w+", fields[0]):
                continue
            if two:
                self.add(fields[0], prefix, 4, int(fields[2]), int(fields[3]))
            else:
                self.add(fields[0], prefix, int(fields[2]))

    def tileset(self, level):
        best, found = -1, ("pics1.png", 0)
        for image, prefix, kind, _, _ in self.items:
            if kind in (0, 1, 2, 5) and level.lower().startswith(prefix) and len(prefix) > best:
                best, found = len(prefix), (image, kind)
        return found

    def overlays(self, level):
        chosen = {}
        for image, prefix, kind, x, y in self.items:
            if kind == 4 and level.lower().startswith(prefix):
                old = chosen.get((x, y), [])
                if old and len(old[0][1]) > len(prefix):
                    continue
                chosen[x, y] = [d for d in old if len(d[1]) == len(prefix)] + [(image, prefix, x, y)]
        return [(d[0], d[2], d[3]) for group in chosen.values() for d in group]


def default_tiledefs(path):
    """The tile definitions of alpaxiskit.json for this file."""
    defs, own = Tiledefs(), tiledef_settings(path)
    if own.get("tiledefs_file") and place(own["tiledefs_file"]).is_file():
        defs.load(place(own["tiledefs_file"]))
    if own.get("tiledefs_script") and place(own["tiledefs_script"]).is_file():
        defs.read_script(place(own["tiledefs_script"]).read_text("utf-8", "replace"))
    for image, prefix, kind, *at in own.get("tiledefs", []):
        defs.add(image, prefix, int(kind), *at)
    return defs


class Tileset:
    """The 4096 tiles of a level's tileset, with its overlays, and their types."""

    def __init__(self, assets, image, kind, overlays=(), notes=None):
        self.image, self.kind, self.types = image, kind, tile_types(kind)
        self.notes = notes if notes is not None else []
        pictures = [(image, 0, 0, self.picture(assets, image))]
        pictures += [(name, x, y, self.picture(assets, name)) for name, x, y in overlays]
        self.missing = pictures[0][3] is None
        self.tiles = numpy.zeros((4096, TILE, TILE, 4), dtype=numpy.uint8)
        self.floor = self.tiles.copy()  # layer 0: a palette picture is drawn without its transparent colour
        self.tiles[..., 3] = self.floor[..., 3] = 255  # what the picture does not have is black
        for tile in range(4096):
            column, row = tile_cell(tile)
            x, y, best = column * TILE, row * TILE, pictures[0]
            for piece in pictures[1:]:
                _, left, top, found = piece
                if found is None or not (left <= x and x + TILE <= left + found[0].shape[1]
                                         and top <= y and y + TILE <= top + found[0].shape[0]):
                    continue
                size = found[0].shape
                if best is pictures[0] or (size[1] < best[3][0].shape[1] and size[0] < best[3][0].shape[0]):
                    best = piece
            _, left, top, found = best
            x, y = x - left, y - top
            if found and y + TILE <= found[0].shape[0] and x + TILE <= found[0].shape[1]:
                self.tiles[tile] = found[0][y:y + TILE, x:x + TILE]
                self.floor[tile] = found[1][y:y + TILE, x:x + TILE]
        self.empty = (self.tiles[..., 3] == 0).all(axis=(1, 2))

    def picture(self, assets, name):
        path = assets.find(name) or next((p for p in (assets.find(name + e) for e in (".png", ".gif")) if p), None)
        if not path:
            self.notes.append(f"tileset image not found: {name}")
            return None
        image = Image.open(path)
        pixels = numpy.asarray(image.convert("RGBA"))
        floor = pixels
        if image.mode == "P":
            floor = pixels.copy()
            floor[..., 3] = 255
        return pixels, floor


# ---------------------------------------------------------------- levels


class Level:
    def __init__(self, title):
        self.title = title.lower()
        self.layers = {0: numpy.full((SIDE, SIDE), EMPTY, dtype=numpy.int32)}
        self.links, self.signs, self.chests, self.baddies, self.npcs = [], [], [], [], []
        self.problems = []  # (line, text): what the server drops without a message

    @classmethod
    def read(cls, path):
        path = Path(path)
        data = path.read_bytes()
        if data[:3] in (b"GR-", b"Z3-"):
            raise ValueError(f"{path.name} is a binary level; save it as .nw text first")
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("latin-1")
        level = cls(path.name)
        level.parse(text)
        return level

    def layer(self, index):
        if index not in self.layers:
            self.layers[index] = numpy.full((SIDE, SIDE), NOTHING, dtype=numpy.int32)
        return self.layers[index]

    def parse(self, text):
        rows = re.split(r"\r\n|\n|\r", text)
        if rows[0].strip() != "GLEVNW01":
            raise ValueError(f"{self.title}: the first line is not GLEVNW01")
        i = 1
        while i < len(rows):
            number, (word, _, rest) = i + 1, rows[i].strip().partition(" ")
            body, i = [], i + 1
            if word in END:
                while i < len(rows) and rows[i].strip() != END[word]:
                    body.append(rows[i])
                    i += 1
                if i >= len(rows):
                    self.problems.append((number, f"{word} without {END[word]} swallows the rest of the file"))
                i += 1
            if word in ("BOARD", "LINK", "SIGN", "CHEST", "BADDY", "NPC"):
                problem = getattr(self, "read_" + word.lower())(number, rest.strip(), body)
                if problem:
                    self.problems.append((number, f"{word} is dropped: {problem}"))
            elif word and word != "HEIGHTS":
                self.problems.append((number, f"unknown line is ignored: {word[:30]}"))

    def read_board(self, _number, rest, _body):
        fields = rest.split(None, 4)
        if len(fields) != 5 or not all(re.fullmatch(r"-?\d+", f) for f in fields[:4]):
            return "needs x y width layer data"
        x, y, width, index = map(int, fields[:4])
        if not (0 <= x < SIDE and 0 <= y < SIDE and width > 0 and x + width <= SIDE and 0 <= index <= 255):
            return "position, width or layer out of range"
        data = fields[4][:width * 2]
        if len(data) < width * 2 or not all(c in CODE for c in data):
            return "too little data or a character that is no tile code"
        for i in range(width):
            tile = CODE[data[2 * i]] * 64 + CODE[data[2 * i + 1]]
            self.layer(index)[y, x + i] = NOTHING if index and tile == 0xFFF else tile

    def read_link(self, number, rest, _body):
        fields = rest.split()
        if len(fields) < 7:
            return "needs destination x y width height newx newy"
        if not all(re.fullmatch(r"-?\d+", f) for f in fields[-6:-2]):
            return "x y width height must be whole numbers"
        self.links.append((number, " ".join(fields[:-6]), *map(int, fields[-6:-2]), *fields[-2:]))

    def read_sign(self, number, rest, body):
        fields = rest.split()
        if len(fields) != 2 or not all(re.fullmatch(r"-?\d+", f) for f in fields):
            return "needs x y"
        self.signs.append((number, *map(int, fields), "\n".join(body)))

    def read_chest(self, number, rest, _body):
        fields = rest.split()
        if len(fields) < 4 or not all(re.fullmatch(r"\d+", fields[i]) and int(fields[i]) < 256 for i in (0, 1, 3)):
            return "needs x y item signindex"
        if fields[2].lower() not in CHESTS:
            return f"unknown item {fields[2]}"
        self.chests.append((number, int(fields[0]), int(fields[1]), fields[2].lower(), int(fields[3])))

    def read_baddy(self, number, rest, body):
        fields = rest.split()
        if len(fields) != 3 or not all(re.fullmatch(r"-?\d+(\.\d+)?", f) for f in fields):
            return "needs x y type"
        if len(self.baddies) >= 50:
            return "a level holds 50 baddies"
        self.baddies.append((number, float(fields[0]), float(fields[1]), int(float(fields[2])), body[:3]))

    def read_npc(self, number, rest, body):
        fields = rest.split()
        if len(fields) < 3 or not all(re.fullmatch(r"-?(\d+\.?\d*|\.\d+)", f) for f in fields[-2:]):
            return "needs image x y"
        script = []
        for offset, line in enumerate(body, 1):
            if line.strip().startswith("LINK "):  # a link of the level, not a line of the script
                problem = self.read_link(number + offset, line.strip()[5:], None)
                if problem:
                    self.problems.append((number + offset, f"LINK is dropped: {problem}"))
            else:
                script.append(line)
        image = " ".join(fields[:-2])
        self.npcs.append((number, "" if image == "-" else image, float(fields[-2]), float(fields[-1]), "\n".join(script)))

    def text(self):
        """The level as .nw text, in the order the server writes."""
        rows = ["GLEVNW01"]
        for index in sorted(self.layers):
            for y, row in enumerate(self.layers[index]):
                x = 0
                while x < SIDE:
                    if row[x] < 0:
                        x += 1
                        continue
                    start = x
                    while x < SIDE and row[x] >= 0:
                        x += 1
                    data = "".join(B64[t >> 6] + B64[t & 63] for t in row[start:x])
                    rows.append(f"BOARD {start} {y} {x - start} {index} {data}")
        rows += ["LINK " + " ".join(map(str, link[1:])) for link in self.links]
        for _, x, y, words in self.signs:
            rows += [f"SIGN {x} {y}", *words.split("\n"), "SIGNEND"]
        rows += ["CHEST " + " ".join(map(str, chest[1:])) for chest in self.chests]
        for _, x, y, kind, verses in self.baddies:
            rows += [f"BADDY {x:g} {y:g} {kind}", *verses, "BADDYEND"]
        for _, image, x, y, script in self.npcs:
            rows += [f"NPC {image or '-'} {x:g} {y:g}", *(script.split("\n") if script else []), "NPCEND"]
        return "\r\n".join(rows) + "\r\n"

    def walls(self, types):
        """Every layer blocks, not only the first (TServerLevel.IsWallAt)."""
        solid = blocks(types)
        wall = self.layers[0] < 0
        for grid in self.layers.values():
            wall = wall | ((grid >= 0) & solid[grid.clip(0)])
        return wall

    def tileset(self, defs):
        """Image, type and overlays; the level's own scripts can add definitions."""
        own = Tiledefs()
        own.items = list(defs.items)
        for npc in self.npcs:
            if "addtiledef" in npc[4].lower():
                own.read_script(npc[4], self.title)
        return (*own.tileset(self.title), tuple(own.overlays(self.title)))


def animate(grid, kind, step):
    """The animated tiles of layer 0 start one step apart, in reading order, and change every 150 ms."""
    grid, flat = grid.copy(), None
    flat = grid.reshape(-1)
    if kind == 0:
        places = numpy.flatnonzero(flat == FLOWERS[0])
        flat[places] = numpy.take(FLOWERS, (numpy.arange(len(places)) + step) % 4)
    elif kind in (1, 2):
        places = numpy.flatnonzero((flat >= 0) & (flat < 64) & (flat % 16 >= 1))
        flat[places] = (numpy.arange(len(places)) + step) % 4 * 16 + flat[places] % 16
    return grid


def paint(level, tileset, step=0, only=None):
    """The tiles of a level, 1024 x 1024 pixels over black."""
    canvas = numpy.zeros((SIDE * TILE, SIDE * TILE, 3), dtype=numpy.float32)
    for index in sorted(level.layers):
        if only is not None and index not in only:
            continue
        grid = level.layers[index]
        if index == 0:
            grid = animate(grid, tileset.kind, step)
        source = tileset.floor if index == 0 else tileset.tiles
        cells = source[grid.clip(0)]
        cells = numpy.where((grid < 0)[..., None, None, None], 0, cells)
        layer = cells.transpose(0, 2, 1, 3, 4).reshape(SIDE * TILE, SIDE * TILE, 4).astype(numpy.float32)
        alpha = layer[..., 3:] / 255
        canvas = canvas * (1 - alpha) + layer[..., :3] * alpha
    return Image.fromarray(numpy.rint(canvas).astype(numpy.uint8), "RGB")


# ---------------------------------------------------------------- gmaps


class Gmap:
    def __init__(self, path):
        self.path, self.title = Path(path), Path(path).name.lower()
        self.width = self.height = 0
        self.rows, self.problems = [], []
        self.parse(self.path.read_bytes().decode("latin-1"))

    def parse(self, text):
        lines = re.split(r"\r\n|\n|\r", text)
        if lines[0] != "GRMAP001":
            self.problems.append((1, "the first line must be exactly GRMAP001, the client ignores the file"))
        i, generated = 1, ""
        while i < len(lines):
            key, _, value = lines[i].strip().partition(" ")
            if key in ("WIDTH", "HEIGHT"):
                if not re.fullmatch(r"\d+", value.strip()) or int(value) < 1:
                    self.problems.append((i + 1, f"{key} must be a number above 0, the server does not load the map"))
                else:
                    setattr(self, key.lower(), int(value))
            elif key == "GENERATED":
                generated = value.strip()
            elif key == "LEVELNAMES":
                start, i = i + 1, i + 1
                while i < len(lines) and lines[i].strip() != "LEVELNAMESEND":
                    if not lines[i].strip():
                        self.problems.append((i + 1, "blank line inside LEVELNAMES: server and client disagree on the rows"))
                    else:
                        self.rows.append([n.strip().strip('"').lower() for n in lines[i].split(",")])
                        if len(self.rows[-1]) != self.width:
                            self.problems.append((i + 1, f"the row has {len(self.rows[-1])} levels, WIDTH is {self.width}"))
                    i += 1
                if i >= len(lines):
                    self.problems.append((start, "LEVELNAMES without LEVELNAMESEND"))
            i += 1
        if generated and not self.rows:
            self.generate(generated)
        if self.rows and len(self.rows) != self.height:
            self.problems.append((0, f"{len(self.rows)} rows of levels, HEIGHT is {self.height}"))

    def generate(self, word):
        word, dot, extension = word.partition(".")
        if "_" not in word:
            return self.problems.append((0, "GENERATED needs a name like town_c-2.nw"))
        prefix = word.split("_")[0].lower()
        if prefix != self.title.removesuffix(".gmap"):
            self.problems.append((0, f"GENERATED: the client uses the prefix {prefix}, not the name of the gmap; use LEVELNAMES"))
        digits = 3 if self.height >= 100 else 2 if self.height >= 10 else 1
        for row in range(self.height):
            names = []
            for column in range(self.width):
                letters = chr(97 + column % 26)
                if self.width >= 26:
                    letters = chr(97 + column // 26 % 26) + letters
                names.append(f"{prefix}_{letters}-{row + 1:0{digits}}{dot}{extension}".lower())
            self.rows.append(names)

    def cells(self):
        for row, titles in enumerate(self.rows[:self.height]):
            for column, title in enumerate(titles[:self.width]):
                if title:
                    yield column, row, title


class World:
    """Loads levels and tilesets once and keeps them."""

    def __init__(self, target, roots=(), tiledefs=None, extra=(), overlays=(), force=None):
        self.assets = Assets([*roots, *DEFAULT_ROOTS])
        target = str(target)
        self.path = self.assets.find(target) or next(
            (p for p in (self.assets.find(target + e) for e in (".nw", ".gmap")) if p), None)
        if not self.path:
            raise ValueError(f"not found: {target}")
        if not roots:
            self.assets.prefer(self.path)
        self.defs = Tiledefs() if tiledefs else default_tiledefs(self.path)
        if tiledefs:
            self.defs.load(tiledefs)
        for item in extra:
            image, prefix, kind = [p.strip() for p in item.split(",")]
            self.defs.add(image, prefix, int(kind))
        for item in overlays:
            image, prefix, x, y = [p.strip() for p in item.split(",")]
            self.defs.add(image, prefix, 4, int(x), int(y))
        self.force, self.notes, self.tilesets, self.levels = force, [], {}, {}

    def find_level(self, title):
        beside = Path(self.path).parent / title
        return str(beside) if beside.is_file() else self.assets.find(title)

    def level(self, title):
        if title not in self.levels:
            path = self.find_level(title)
            self.levels[title] = Level.read(path) if path else None
        return self.levels[title]

    def tileset(self, level):
        key = level.tileset(self.defs)
        if self.force:
            key = (*self.force, key[2])
        if key not in self.tilesets:
            self.tilesets[key] = Tileset(self.assets, *key, notes=self.notes)
        return self.tilesets[key]


def world_arguments(cli):
    cli.add_argument("--tileset", metavar="IMAGE,TYPE", help="use this tileset for every level, for example new.png,1")
    cli.add_argument("--tiledef", action="append", default=[], metavar="IMAGE,PREFIX,TYPE",
                     help="like addtiledef; the prefix can be empty; can be repeated")
    cli.add_argument("--overlay", action="append", default=[], metavar="IMAGE,PREFIX,X,Y",
                     help="like addtiledef2; can be repeated")
    cli.add_argument("--tiledefs", metavar="FILE", help="a tiledefs<server>.txt of the client, instead of the default")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")


def open_world(target, args):
    force = None
    if args.tileset:
        image, _, kind = args.tileset.rpartition(",")
        if kind not in ("0", "1", "2", "5") or not image:
            raise ValueError("--tileset takes IMAGE,TYPE with type 0 or 1, for example pics1.png,0")
        force = (image.strip().lower(), int(kind))
    return World(target, args.root, args.tiledefs, args.tiledef, args.overlay, force)

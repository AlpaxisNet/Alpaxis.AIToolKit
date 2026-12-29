# Renders an animation (.apa) to PNG frames, one folder per direction, following docs/gs2/formats/apa-animations.md.
# Usage:   python render_animation.py idle --head head_hero.png --body body_hero.png --attr1 hat_wizard.png
#          python render_animation.py idle --info
# Manual:  docs/tools/animations.md. Needs Python 3.10+, Pillow and numpy.
import argparse
import copy
import json
import math
import os
import re
import shutil
import subprocess
import sys
from io import BytesIO
from pathlib import Path

import numpy
from PIL import Image, ImageColor, ImageSequence

from kit_config import DEFAULT_ROOTS

DIRS = ("up", "left", "down", "right")
TICK_MS = 50
ANI_EXTS = (".apa", ".gani")  # the client also reads the second, older format; the first wins
IMAGE_EXTS = (".dds", ".gif", ".mng", ".png", ".jp2", ".jpg", ".jpeg", ".tga", ".bmp", ".dib")
PARTS = ("HEAD", "BODY", "SWORD", "SHIELD", "HORSE", "SPRITES", "PICS")
SHIELD_SIZE = (38, 20)
MAX_DEPTH = 6
# Colours of the classic body images that the client replaces: skin, coat, sleeves, shoes, belt.
BODY_COLORS = ((255, 173, 107), (255, 255, 255), (255, 0, 0), (206, 24, 41), (0, 0, 255))

warnings = []


def warn(text):
    if text not in warnings:
        warnings.append(text)


# ---------------------------------------------------------------- reading


def read_int(text):
    """The client's integer reader: stops at the first non-digit, -1 when there is no number."""
    text = text.lstrip()
    if text.lower().startswith("true"):
        return 1
    if text.lower().startswith("false"):
        return 0
    found = re.match(r"([+-]?)(0[xX][0-9a-fA-F]+|\d+)", text)
    if not found:
        return -1
    value = int(found[2], 16) if found[2][:2].lower() == "0x" else int(found[2])
    return -value if found[1] == "-" else value


def read_float(text):
    found = re.match(r"[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?", text.lstrip())
    return float(found[0]) if found else 0.0


def words(text):
    return [w for w in re.split(r"[ ,]+", text) if w]


def bare(name):
    """The name of an animation without its ending."""
    return next((name[:-len(e)] for e in ANI_EXTS if name.lower().endswith(e)), name)


def is_animation(text):
    return text.lower().endswith(ANI_EXTS)


def is_image(text):
    return text.lower().endswith(IMAGE_EXTS)


def blend_mode(color, mode):
    """Mode 0 only adds light when alpha is between 0 and 1 (TColorTransform.SetFromColor)."""
    if mode == 0 and 0 < color[3] < 1 and max(color[:3]) > 0:
        return 0
    return mode if mode in (2, 3) else 1


class Element:
    """A line of an Alpaxis text format: its name, values, named values and block."""

    def __init__(self, name):
        self.name, self.values, self.named, self.block = name, [], {}, []

    def value(self, index):
        return self.values[index] if index < len(self.values) else ""

    def whole(self, key, default=0):
        return max(0, read_int(self.named[key])) if key in self.named else default

    def number(self, key, default):
        return read_float(self.named[key]) if key in self.named else default

    def numbers(self, key, count):
        return numbers(self.named.get(key, ""), count)


def numbers(text, count):
    return [read_float(p) for p in (text.split(",") + [""] * count)[:count]]


def read_line(line, number):
    """(element, whether a block follows), as docs/gs2/formats/alpaxis-formats.md describes it."""
    element, at = None, 0

    def word():
        nonlocal at
        if line[at:at + 1] != '"':
            found = re.compile(r'[^ \t=:"]*').match(line, at)
            if not found[0] and at < len(line) and line[at] not in " \t":
                raise ValueError(f"line {number} has an unexpected {line[at]}")
            at = found.end()
            return found[0]
        found = re.compile(r'"((?:\\.|[^"\\])*)"').match(line, at)
        if not found:
            raise ValueError(f"line {number} has a text without its closing quote")
        at = found.end()
        return re.sub(r"\\(.)", lambda m: "\n" if m[1] == "n" else m[1], found[1])

    while True:
        while line[at:at + 1] in (" ", "\t"):
            at += 1
        if at >= len(line):
            return element, False
        if line[at] == ":" and not line[at + 1:].strip(" \t"):
            return element, True
        quoted, text = line[at] == '"', word()
        if element is None:
            element = Element(text)
        elif not quoted and line[at:at + 1] == "=":
            at += 1
            element.named.setdefault(text, word())
        else:
            element.values.append(text)


def read_elements(text, header):
    lines = text.removeprefix("\ufeff").replace("\r\n", "\n").split("\n")
    if lines[0].rstrip(" \t") != f"{header} 1":
        raise ValueError(f"the file does not begin with {header} 1")
    elements, block = [], None
    for number, line in enumerate(lines[1:], 2):
        if block is not None:
            if line == "end":
                block = None
            else:
                block.append(line.removeprefix("\t"))
        elif line.strip(" \t"):
            element, opens = read_line(line, number)
            if element is None:
                raise ValueError(f"line {number} has no word")
            elements.append(element)
            block = element.block if opens else None
    if block is not None:
        raise ValueError(f"the block of {elements[-1].name} has no end")
    return elements


class Sprite:
    def __init__(self, source, left, top, width, height, label=""):
        self.source, self.rect, self.label = source, (left, top, width, height), label
        self.above, self.below = [], []  # ATTACHSPRITE, ATTACHSPRITE2
        self.color = (1.0, 1.0, 1.0, 1.0)
        self.zoom = self.stretch_x = self.stretch_y = 1.0
        self.rotation, self.mode = 0.0, 0

    @property
    def blend(self):
        """The client's blend mode: 0 adds light, 1 normal, 2 darkens, 3 both adds and covers."""
        return blend_mode(self.color, self.mode)

    @property
    def tint(self):
        """The colour only counts when a part is below 1 or the mode is above 1."""
        return self.color if min(self.color) < 1 or self.mode in (2, 3) else (1.0, 1.0, 1.0, 1.0)


class Frame:
    def __init__(self):
        self.dirs, self.wait, self.time = [], 0, 0
        self.sounds, self.marks = [], []  # (file, place or None, tick); lines with hit boxes, points and events

    @property
    def ms(self):
        return self.time or max(1, 1 + self.wait) * TICK_MS


class Animation:
    def __init__(self, path, find=None):
        self.path, self.name, self.find = Path(path), Path(path).stem.lower(), find
        self.sprites, self.frames, self.defaults, self.actors = {}, [], {}, []
        self.loop = self.continuous = self.single = self.antialias = self.smooth = False
        self.movie = self.has_script = self.rotate_projectile = False
        self.next, self.layer, self.layer_number, self.length = "", 0, None, 100
        data = self.path.read_bytes()
        if re.match(rb"(\xef\xbb\xbf)?APXANI ", data):
            try:
                self.read(read_elements(data.decode("utf-8", "replace"), "APXANI"))
            except ValueError as error:
                warn(f"{self.name}: {error}; the client shows nothing")
        else:
            self.parse(data.decode("cp1252", "replace"))
        self.sprites_in_use = {n for f in self.frames for d in f.dirs for n, _, _ in d}

    def set_layer(self, number):
        self.layer_number, self.layer = number, number - 1 if number < 3 else 8 if number == 3 else number + 6

    def read(self, elements):
        """The Alpaxis format."""
        self.single = any(e.name == "onedirection" for e in elements)
        attached = self.read_sprites(elements)
        for element in elements:
            if element.name == "use":
                path = self.find and not element.value(0).lower().endswith(ANI_EXTS[1]) and self.find(bare(element.value(0)) + ANI_EXTS[0])
                if path:
                    attached += self.read_sprites(read_elements(Path(path).read_text("utf-8-sig"), "APXANI"))
                else:
                    warn(f"{self.name}: use {element.value(0)}: not found, or not an {ANI_EXTS[0]}")
        for element in attached:
            host, other = read_int(element.value(0)), read_int(element.value(1))
            if host in self.sprites and other in self.sprites:
                x, y = element.numbers("at", 2)
                sprite = self.sprites[host]
                (sprite.below if "behind" in element.values else sprite.above).append((other, int(x), int(y)))
        for element in elements:
            if element.name in ("loop", "continuous", "antialias", "smooth", "movie"):
                setattr(self, element.name, True)
                if element.name == "movie":
                    self.length = max(1, element.whole("length", 100))
            elif element.name == "rotateprojectile":
                self.rotate_projectile = True
            elif element.name == "layer":
                self.set_layer(read_int(element.value(0)))
            elif element.name == "next":
                self.next = element.value(0)
            elif element.name == "default":
                self.defaults[element.value(0)] = element.value(1)
            elif element.name == "script":
                self.has_script = True
            elif element.name == "frame":
                self.frames.append(self.read_frame(element))
            elif element.name == "actor":
                actor = {"kind": element.value(0).upper(), "name": element.value(1), "keys": []}
                for row in element.block:
                    time, _, pairs = row.strip().partition(" ")
                    values = dict(p.split("=", 1) for p in pairs.split(",") if "=" in p)
                    if pairs:
                        actor["keys"].append((read_int(time), {k.strip(): v.strip() for k, v in values.items()}))
                self.actors.append(actor)

    def read_sprites(self, elements):
        """Takes the sprites whose numbers are still free and returns what is attached to them."""
        new = set()
        for element in elements:
            ident = read_int(element.value(0))
            if element.name != "sprite" or len(element.values) < 2 or ident in self.sprites:
                continue
            rect = [int(v) for v in element.numbers("at", 2) + element.numbers("size", 2)]
            sprite = self.sprites[ident] = Sprite(element.value(1), *rect, element.named.get("name", ""))
            sprite.zoom, sprite.rotation = element.number("zoom", 1.0), element.number("rotate", 0.0)
            sprite.stretch_x, sprite.stretch_y = element.number("stretchx", 1.0), element.number("stretchy", 1.0)
            sprite.mode = element.whole("mode")
            if "color" in element.named:
                sprite.color = tuple(element.numbers("color", 4))
            new.add(ident)
        return [e for e in elements if e.name == "attach" and read_int(e.value(0)) in new]

    def read_frame(self, element):
        frame, names = Frame(), ("all",) if self.single else DIRS
        frame.wait, frame.time, frame.dirs = element.whole("wait"), element.whole("time"), [[] for _ in names]
        for text in element.block:
            row = read_line(text, 0)[0]
            if row is None:
                continue
            if row.name == "sound":
                frame.sounds.append((row.value(0), row.numbers("at", 2) if "at" in row.named else None, row.whole("after")))
            elif row.name in ("hit", "point", "event"):
                frame.marks.append(text)
            elif row.name in names or row.name == "all":
                for token, at in zip(row.values[::2], row.values[1::2]):
                    if not re.fullmatch(r"(PARAM|ATTR)[1-9]\d*", token):
                        token = read_int(token)
                        if token not in self.sprites:
                            warn(f"{self.name}: a frame places sprite {token}, which does not exist")
                            continue
                    x, y = numbers(at, 2)
                    frame.dirs[0 if row.name == "all" else names.index(row.name)].append((token, int(x), int(y)))
            else:
                warn(f"{self.name}: a frame has the unknown word {row.name}")
        return frame

    def parse(self, text):
        """The older format, which the client still reads."""
        if text and not text.endswith("\n"):
            warn(f"{self.name}: no newline at the end of the file; the client loses the last frame")
        state, frame, actor = "out", None, None

        def close(current):
            if current and len(current.dirs) == (1 if self.single else 4):
                self.frames.append(current)
            elif current and current.dirs:
                warn(f"{self.name}: a frame with {len(current.dirs)} direction line(s) was dropped, as the client does")

        for number, line in enumerate(text.replace("\r\n", "\n").split("\n"), 1):
            bare = line.rstrip(" ")
            key, _, rest = line.partition(" ")
            if state == "script":
                if bare == "SCRIPTEND":
                    state = "out"
            elif state == "ani":
                if bare == "ANIEND":
                    close(frame)
                    state, frame = "out", None
                elif key == "WAIT" and rest.strip():
                    if frame:
                        frame.wait += read_int(rest)
                elif key == "PLAYSOUND" and rest.strip():
                    if frame:
                        sound = words(rest)
                        place = [read_float(v) for v in sound[1:3]] if len(sound) > 2 else None
                        frame.sounds.append((sound[0], place, frame.wait))
                elif line.strip():
                    placements = self.direction_line(line)
                    if not placements:
                        warn(f"{self.name}: line {number} has no valid sprite and is skipped, as the client does")
                        continue
                    if frame is None or len(frame.dirs) == (1 if self.single else 4):
                        close(frame)
                        frame = Frame()
                    frame.dirs.append(placements)
            elif state == "movie":
                inner = line.strip()
                if bare == "MOVIEEND":
                    state = "out"
                elif bare == "ACTOREND":
                    actor = None
                elif inner.startswith("ACTOR "):
                    parts = inner.split(None, 2)
                    actor = None
                    if len(parts) >= 3:
                        actor = {"kind": parts[1], "name": parts[2], "keys": []}
                        self.actors.append(actor)
                elif inner.startswith("FRAME ") and actor:
                    time, _, pairs = inner[6:].strip().partition(" ")
                    if pairs:
                        values = dict(p.split("=", 1) for p in pairs.split(",") if "=" in p)
                        actor["keys"].append((read_int(time), {k.strip(): v.strip() for k, v in values.items()}))
            elif bare in ("SCRIPT", "ANI", "MOVIE"):
                state = {"SCRIPT": "script", "ANI": "ani", "MOVIE": "movie"}[bare]
                self.has_script |= bare == "SCRIPT"
                if bare != "SCRIPT":
                    self.movie = bare == "MOVIE"
            else:
                self.outside(key, rest, bare)
        if state == "ani":
            warn(f"{self.name}: ANI is not closed by a line ANIEND; the client may show nothing")
            close(frame)

    def outside(self, key, rest, bare):
        args = words(rest)[:150]
        if key == "SPRITE" and len(args) >= 6:
            self.sprites.setdefault(read_int(args[0]), Sprite(args[1], *map(read_int, args[2:6]), " ".join(args[6:])))
        elif key in ("ATTACHSPRITE", "ATTACHSPRITE2") and len(args) >= 4:
            host, attached = read_int(args[0]), read_int(args[1])
            if host in self.sprites and attached in self.sprites:
                target = self.sprites[host]
                (target.above if key == "ATTACHSPRITE" else target.below).append(
                    (attached, read_int(args[2]), read_int(args[3])))
        elif key == "COLOREFFECT" and len(args) >= 5 and read_int(args[0]) in self.sprites:
            self.sprites[read_int(args[0])].color = tuple(read_float(a) for a in args[1:5])
        elif key in ("ZOOMEFFECT", "ROTATEEFFECT", "STRETCHXEFFECT", "STRETCHYEFFECT") and len(args) >= 2:
            field = {"ZOOMEFFECT": "zoom", "ROTATEEFFECT": "rotation",
                     "STRETCHXEFFECT": "stretch_x", "STRETCHYEFFECT": "stretch_y"}[key]
            if read_int(args[0]) in self.sprites:
                setattr(self.sprites[read_int(args[0])], field, read_float(args[1]))
        elif key == "EFFECTMODE" and len(args) >= 2 and read_int(args[0]) in self.sprites:
            self.sprites[read_int(args[0])].mode = read_int(args[1])
        elif bare == "LOOP":
            self.loop = True
        elif bare == "CONTINUOUS":
            self.continuous = True
        elif bare == "SINGLEDIRECTION":
            self.single = True
        elif bare == "ANTIALIAS":
            self.antialias = True
        elif bare == "ROTATEPROJECTILE":
            self.rotate_projectile = True
        elif key == "SETBACKTO":
            self.next = rest.strip()
        elif key == "FRAMES" and rest.strip():
            self.length = read_int(rest)
        elif key == "LAYER" and rest.strip():
            self.set_layer(read_int(rest))
        elif key.startswith("DEFAULT") and rest.strip():
            self.defaults[key[7:]] = rest.strip()

    def direction_line(self, line):
        tokens, found = words(line)[:150], []
        for i in range(0, len(tokens) - 2, 3):
            token = tokens[i]
            if not re.fullmatch(r"(PARAM|ATTR)[1-9]\d*", token):
                token = read_int(token)
                if token not in self.sprites:
                    continue
            found.append((token, read_int(tokens[i + 1]), read_int(tokens[i + 2])))
        return found

    @property
    def ms(self):
        return max(1, self.length) * TICK_MS if self.movie else sum(f.ms for f in self.frames)

    @property
    def ticks(self):
        """The length in ticks; not a whole number when frames have a time in milliseconds."""
        return self.ms // TICK_MS if self.ms % TICK_MS == 0 else self.ms / TICK_MS

    @property
    def step(self):
        """The longest time in milliseconds that every change of the animation falls on."""
        return math.gcd(TICK_MS, *(f.ms for f in self.frames))

    def frame_at(self, tick):
        return self.moment(tick)[0]

    def moment(self, tick):
        """The frame at a tick, and how much of it has passed, from 0 to 1."""
        if not self.frames:
            return -1, 0.0
        time = round(tick * TICK_MS)
        time = time % self.ms if self.loop else min(time, self.ms - 1)
        for index, frame in enumerate(self.frames):
            if time < frame.ms:
                return index, time / frame.ms
            time -= frame.ms

    def placements(self, tick, direction):
        """What the frame at a tick draws. With smooth, sprites slide to their place in the next frame."""
        index, passed = self.moment(tick)
        row = self.frames[index].dirs[0 if self.single else direction]
        if not self.smooth or (index + 1 == len(self.frames) and not self.loop):
            return row
        following, seen, moved = {}, {}, []
        for token, x, y in self.frames[(index + 1) % len(self.frames)].dirs[0 if self.single else direction]:
            following.setdefault(token, []).append((x, y))
        for token, x, y in row:
            nth = seen[token] = seen.get(token, -1) + 1
            to = following.get(token, [])
            to = to[nth] if nth < len(to) else (x, y)
            moved.append((token, round(x + (to[0] - x) * passed), round(y + (to[1] - y) * passed)))
        return moved

    def sources(self):
        """Every part, attribute and parameter that the animation can take, in order of first use."""
        found = {}
        for sprite in self.sprites.values():
            if re.fullmatch(r"(PARAM|ATTR)[1-9]\d*", sprite.source) or sprite.source in PARTS:
                found[sprite.source] = "image or .apa" if sprite.source.startswith("ATTR") else "image"
        for token in self.sprites_in_use:
            if isinstance(token, str):
                found[token] = found[token] + " or sprite number" if token in found else "sprite number"
        return found


# ---------------------------------------------------------------- files


class Assets:
    """Finds game files by name only, as the server does. The first folder that has the file wins."""

    def __init__(self, roots):
        self.roots, self.index = [], []
        for root in roots:
            self.add(root)
        self.images, self.animations, self.used = {}, {}, {}

    def add(self, root):
        root = Path(root)
        if not root.is_dir() or root in self.roots:
            return
        names, stack = {}, [str(root)]
        while stack:
            folders = []
            with os.scandir(stack.pop()) as entries:
                for entry in sorted(entries, key=lambda e: e.name):
                    if entry.is_dir(follow_symlinks=False):
                        folders.append(entry.path)
                    else:
                        names.setdefault(entry.name.lower(), entry.path)
            stack.extend(reversed(folders))
        self.roots.append(root)
        self.index.append(names)

    def prefer(self, path):
        """Search the folder tree that holds this file right after the first folder of the project, so an animation keeps its own server's images."""
        place = 1 if self.roots and DEFAULT_ROOTS and self.roots[0] == DEFAULT_ROOTS[0] else 0
        for i, root in enumerate(self.roots):
            if i > place and Path(path).resolve().is_relative_to(root.resolve()):
                self.roots.insert(place, self.roots.pop(i))
                self.index.insert(place, self.index.pop(i))
                return

    def find(self, name):
        if os.path.isfile(name):
            return name
        name = name.replace("\\", "/").rsplit("/", 1)[-1].lower()
        return next((names[name] for names in self.index if name in names), None)

    def animation(self, name):
        path = name if os.path.isfile(name) else next(filter(None, (self.find(bare(name) + e) for e in ANI_EXTS)), None)
        if not path:
            warn(f"animation not found: {bare(name)}{ANI_EXTS[0]}")
            return None
        if path not in self.animations:
            self.animations[path] = Animation(path, self.find)
            self.used[os.path.basename(path)] = path
        return self.animations[path]

    def image(self, name):
        """List of (RGBA image, milliseconds): one entry, or one per frame of an animated image."""
        key = name.lower()
        if key not in self.images:
            path = self.find(name)
            if not path and not is_image(name):
                path = next((p for p in map(self.find, (name + e for e in IMAGE_EXTS)) if p), None)
                if path:
                    warn(f"{name} has no extension; {os.path.basename(path)} is used, not confirmed in the client")
            self.images[key] = self.load(path) if path else None
            if path:
                self.used[name] = path
            else:
                warn(f"image not found: {name}")
        return self.images[key]

    @staticmethod
    def load(path):
        try:
            image = Image.open(path)
            return [(f.convert("RGBA"), max(int(f.info.get("duration", 0)), 10))
                    for f in ImageSequence.Iterator(image)]
        except Exception as error:
            if shutil.which("magick"):  # MNG and other formats Pillow does not read: first frame only
                run = subprocess.run(["magick", f"{path}[0]", "png:-"], capture_output=True)
                if run.returncode == 0 and run.stdout:
                    warn(f"only the first frame of {os.path.basename(path)} is used")
                    return [(Image.open(BytesIO(run.stdout)).convert("RGBA"), 100)]
            warn(f"cannot read image {path}: {error}")
            return None


class Look:
    """What the object that plays the animation wears: parts, attributes and the five body colours."""

    def __init__(self):
        self.parts, self.attrs, self.colors = {"SPRITES": "sprites.png", "PICS": "pics1.png"}, {}, None

    def value(self, source, params):
        found = re.fullmatch(r"(PARAM|ATTR)([1-9]\d*)", source)
        if found:
            return (params if found[1] == "PARAM" else self.attrs).get(int(found[2]), "")
        return self.parts.get(source, "") if source in PARTS else source


# ---------------------------------------------------------------- playing


class Player:
    def __init__(self, assets, look, params):
        self.assets, self.look, self.params = assets, look, params
        self.total = 1  # grows with the length of every worn animation and animated image that is met
        self.shadow = True

    def commands(self, animation, tick, direction):
        """Everything drawn at a tick, back to front: (layer, image name, image frame, sprite, x, y, antialias, body colours)."""
        out = []
        self.play(animation, self.look, self.params, tick, direction, 0, 0, 0, out, ())
        return sorted(out, key=lambda c: c[0])

    def play(self, animation, look, params, tick, direction, x, y, layer, out, parents):
        if len(parents) > MAX_DEPTH:
            return warn("worn animations are nested too deeply")
        if animation.has_script:
            warn(f"{animation.name}: has a script; what the script draws (showimg...) is not rendered")
        parents = parents + (animation.name,)
        if animation.movie:
            return self.play_movie(animation, look, params, tick, direction, x, y, layer, out, parents)
        index = animation.frame_at(tick)
        if index < 0:
            return warn(f"{animation.name}: has no frames")
        for token, dx, dy in animation.placements(tick, direction):
            self.place(animation, token, look, params, tick, direction, x + dx, y + dy, layer, out, parents)

    def place(self, animation, token, look, params, tick, direction, x, y, layer, out, parents, chain=()):
        if isinstance(token, str):
            token = read_int(look.value(token, params))
        if token not in animation.sprites or token in chain or (token == 0 and not self.shadow):
            return
        sprite, chain = animation.sprites[token], chain + (token,)
        args = (look, params, tick, direction)
        for attached, dx, dy in reversed(sprite.below):
            self.place(animation, attached, *args, x + dx, y + dy, layer, out, parents, chain)
        self.draw(animation, sprite, *args, x, y, layer, out, parents)
        for attached, dx, dy in sprite.above:
            self.place(animation, attached, *args, x + dx, y + dy, layer, out, parents, chain)

    def draw(self, animation, sprite, look, params, tick, direction, x, y, layer, out, parents):
        name = look.value(sprite.source, params)
        if re.fullmatch(r"(PARAM|ATTR)\d+", sprite.source):
            child_name, *child_params = [p.strip() for p in name.split(",")]
            if sprite.source.startswith("ATTR") and is_animation(child_name):
                child = self.assets.animation(child_name)
                if child and child.name not in parents:
                    self.total = max(self.total, child.ticks)
                    numbered = {i: p for i, p in enumerate(child_params, 1)}
                    self.play(child, look, numbered, tick, direction, x, y, layer + child.layer, out, parents)
                return
            if not is_image(name) or read_int(name) >= 0:  # "3abc.png" is the number 3 to the client
                if is_image(name):
                    warn(f"{sprite.source} = {name}: the client reads it as a number because it starts with a digit")
                return
        if not name:
            return
        frames = self.assets.image(name)
        if not frames:
            return
        index = 0
        if len(frames) > 1:
            cycle = sum(ms for _, ms in frames)
            self.total = max(self.total, math.ceil(cycle / TICK_MS))
            time = round(tick * TICK_MS) % cycle
            while time >= frames[index][1]:
                time -= frames[index][1]
                index += 1
        body = look.colors if sprite.source == "BODY" else None
        out.append((layer, name, index, sprite, x, y, animation.antialias, body))

    def play_movie(self, animation, look, params, tick, direction, x, y, layer, out, parents):
        tick = tick % animation.ticks if animation.loop else min(tick, animation.ticks - 1)
        placed = []
        for order, actor in enumerate(animation.actors):
            state, started = {}, 0
            for time, values in actor["keys"]:
                if time <= tick:
                    if values.get("ani", state.get("ani")) != state.get("ani"):
                        started = time
                    state.update(values)
            if state.get("visible", "true").lower() == "false" or not state:
                continue
            dx, dy = (self.between(actor["keys"], key, tick) for key in ("dx", "dy"))
            placed.append((read_int(state.get("layer", "1")), order, actor["kind"], state, started, dx, dy))
        for _, _, kind, state, started, dx, dy in sorted(placed, key=lambda p: p[:2]):
            at = (x + round(dx), y + round(dy), layer)
            if kind == "SPRITE" and "sprite #" in state:
                token = state["sprite #"]
                token = token if re.fullmatch(r"(PARAM|ATTR)[1-9]\d*", token) else read_int(token)
                self.place(animation, token, look, params, tick, direction, *at, out, parents)
            elif kind == "CHAR":
                actor_look = copy.deepcopy(look)
                if state.get("playerlook", "false").lower() != "true":
                    actor_look.attrs, actor_look.colors = {}, None
                    for part in ("HEAD", "BODY", "SWORD", "SHIELD", "HORSE"):
                        actor_look.parts[part] = state.get(part.lower(), "")
                    actor_look.attrs = {int(k[4:]): v for k, v in state.items() if re.fullmatch(r"attr\d+", k)}
                numbered = {int(k[5:]): v for k, v in state.items() if re.fullmatch(r"param\d+", k)}
                child = self.assets.animation(state.get("ani") or "idle")
                if child and child.name not in parents:
                    self.play(child, actor_look, numbered, tick - started, read_int(state.get("dir", "2")) % 4,
                              *at, out, parents)
            elif kind == "TEXT":
                warn(f"{animation.name}: movie TEXT actors are not rendered")

    @staticmethod
    def between(keys, key, tick):
        points = [(time, read_float(values[key])) for time, values in keys if key in values]
        before = [p for p in points if p[0] <= tick]
        after = [p for p in points if p[0] > tick]
        if not before:
            return after[0][1] if after else 0.0
        if not after:
            return before[-1][1]
        (t0, v0), (t1, v1) = before[-1], after[0]
        return v0 + (v1 - v0) * (tick - t0) / (t1 - t0)

    def turns(self, animation, depth=0):
        """True when the picture depends on the direction, also through a worn animation."""
        if animation.movie:
            return False
        if not animation.single:
            return True
        names = [self.look.value(s.source, {}) for s in animation.sprites.values() if s.source.startswith("ATTR")]
        children = [self.assets.animation(n.split(",")[0].strip()) for n in names if is_animation(n.split(",")[0].strip())]
        return depth < MAX_DEPTH and any(c and c.name != animation.name and self.turns(c, depth + 1) for c in children)

    def timeline(self, animation, direction, own_frames):
        """[(tick, ticks, animation frame, draw commands)]: a new entry whenever the animation frame or the picture changes."""
        entries, tick, last, step = [], 0, None, animation.step / TICK_MS
        self.total = animation.ticks
        while tick < self.total:
            index = -1 if animation.movie else animation.frame_at(tick)
            commands = self.commands(animation, tick, direction)
            if own_frames:
                self.total = animation.ticks
            elif animation.loop and animation.ticks:
                self.total = math.ceil(self.total / animation.ticks) * animation.ticks
            self.total = min(self.total, self.limit)
            key = index if own_frames and index >= 0 else (index, commands)
            if entries and key == last:
                entries[-1][1] += step
            else:
                entries.append([tick, step, index, commands])
                last = key
            tick += step
        return entries


# ---------------------------------------------------------------- drawing


class Painter:
    def __init__(self, assets):
        self.assets, self.cache = assets, {}

    def piece(self, command):
        """The transformed picture of one command and its top-left corner."""
        _, name, index, sprite, x, y, smooth, colors = command
        key = (name.lower(), index, id(sprite), smooth, colors)
        if key not in self.cache:
            self.cache[key] = self.cut(name, index, sprite, smooth, colors)
        image, dx, dy = self.cache[key]
        return image, x + dx, y + dy

    def cut(self, name, index, sprite, smooth, colors):
        sheet = self.assets.image(name)[index][0]
        left, top, width, height = sprite.rect
        if width <= 0 or height <= 0:
            return None, 0, 0
        if sprite.source == "SHIELD" and sheet.size != SHIELD_SIZE:
            fx, fy = sheet.width / SHIELD_SIZE[0], sheet.height / SHIELD_SIZE[1]
            left, width = int(left * fx), max(1, int(width * fx))
            top, height = int(top * fy), max(1, int(height * fy))
        # A shield of another size moves by half of the difference.
        shift_x, shift_y = (sprite.rect[2] - width) / 2, (sprite.rect[3] - height) / 2
        image = sheet.crop((left, top, left + width, top + height))
        if colors:
            image = recolor(image, colors)
        if sprite.tint != (1.0, 1.0, 1.0, 1.0):
            bands = [band.point([min(255, max(0, round(v * f))) for v in range(256)])
                     for band, f in zip(image.split(), sprite.tint)]
            image = Image.merge("RGBA", bands)
        zoom_x, zoom_y = sprite.zoom * sprite.stretch_x, sprite.zoom * sprite.stretch_y
        filters = (Image.Resampling.BILINEAR if smooth else Image.Resampling.NEAREST)
        if (zoom_x, zoom_y) != (1.0, 1.0):
            size = (round(width * abs(zoom_x)), round(height * abs(zoom_y)))
            if 0 in size:
                return None, 0, 0
            image = image.resize(size, filters)
            if zoom_x < 0:
                image = image.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
            if zoom_y < 0:
                image = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        if sprite.rotation % (2 * math.pi):
            image = image.rotate(-math.degrees(sprite.rotation), filters, expand=True)
        # Every effect turns around the centre of the sprite.
        return (image, math.floor(shift_x + (width - image.width) / 2),
                math.floor(shift_y + (height - image.height) / 2))

    def bounds(self, commands):
        """Box of the visible pixels of a list of commands."""
        boxes = []
        for command in commands:
            image, x, y = self.piece(command)
            box = image and image.getchannel("A").getbbox()
            if box:
                boxes.append((x + box[0], y + box[1], x + box[2], y + box[3]))
        return union(boxes)

    def paint(self, commands, box, background=None):
        size = (box[2] - box[0], box[3] - box[1])
        canvas = Image.new("RGBA", size, background + (255,) if background else (0, 0, 0, 0))
        for command in commands:
            image, x, y = self.piece(command)
            if not image:
                continue
            layer = Image.new("RGBA", size, (0, 0, 0, 0))
            layer.paste(image, (x - box[0], y - box[1]))
            if command[3].blend == 1:
                canvas.alpha_composite(layer)
            else:
                canvas = blend(canvas, layer, command[3].blend)
                if not background:
                    warn("has sprites that add or take away light; use --background to see them as over the ground")
        return canvas


def blend(canvas, layer, mode):
    """The client's blend factors. A transparent canvas gets the half-transparent colour that comes closest."""
    under, over = (numpy.asarray(i, dtype=numpy.float32) / 255 for i in (canvas, layer))
    alpha, cover = under[..., 3:], over[..., 3:]
    color, light = under[..., :3] * alpha, over[..., :3] * cover
    if mode == 2:
        color = color * (1 - light)
        alpha = alpha + (1 - alpha) * light.max(axis=2, keepdims=True)
    else:
        color = numpy.clip(color * (1 - cover if mode == 3 else 1) + (over[..., :3] * (cover > 0) if mode == 3 else light), 0, 1)
        alpha = alpha + (1 - alpha) * cover if mode == 3 else alpha
        alpha = numpy.maximum(alpha, color.max(axis=2, keepdims=True))
    color = numpy.divide(color, alpha, out=numpy.zeros_like(color), where=alpha > 0)
    return Image.fromarray(numpy.rint(numpy.concatenate([color, alpha], axis=2) * 255).astype(numpy.uint8), "RGBA")


def union(boxes):
    boxes = [b for b in boxes if b]
    if not boxes:
        return None
    return (min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes))


def recolor(image, colors):
    table = {old: new for old, new in zip(BODY_COLORS, colors) if new}
    pixels = image.load()
    for y in range(image.height):
        for x in range(image.width):
            red, green, blue, alpha = pixels[x, y]
            if alpha and (red, green, blue) in table:
                pixels[x, y] = table[red, green, blue] + (alpha,)
    return image


# ---------------------------------------------------------------- output


def clean(folder):
    """Remove only what an earlier run wrote there, as listed in its manifest."""
    manifest = folder / "manifest.json"
    if not manifest.is_file():
        if folder.is_dir() and any(folder.iterdir()):
            sys.exit(f"{folder} is not empty and was not made by this tool. Choose another --out.")
        return
    base = folder.resolve()
    for name in json.loads(manifest.read_text("utf-8")).get("files", []):
        path = (folder / name).resolve()
        if path.is_relative_to(base) and path.is_file():
            path.unlink()
    manifest.unlink()
    for name in DIRS:
        if (folder / name).is_dir() and not any((folder / name).iterdir()):
            (folder / name).rmdir()


def enlarge(image, scale):
    return image if scale == 1 else image.resize((image.width * scale, image.height * scale), Image.Resampling.NEAREST)


def save_gif(path, images, durations, loop):
    options = {"loop": 0} if loop else {}
    paletted = []
    for image in images:
        flat = image.convert("RGB").quantize(255, dither=Image.Dither.NONE)
        mask = image.getchannel("A").point(lambda a: 255 if a < 128 else 0)
        flat.paste(255, mask=mask)
        flat.info["transparency"] = 255
        paletted.append(flat)
    paletted[0].save(path, save_all=True, append_images=paletted[1:], duration=durations, disposal=2,
                     transparency=255, optimize=False, **options)


def save_sheet(path, rows):
    width, height = rows[0][0].size
    sheet = Image.new("RGBA", (width * max(map(len, rows)), height * len(rows)), (0, 0, 0, 0))
    for row, images in enumerate(rows):
        for column, image in enumerate(images):
            sheet.paste(image, (column * width, row * height))
    sheet.save(path)


def render(animation, assets, look, params, args):
    player, painter = Player(assets, look, params), Painter(assets)
    player.shadow, player.limit = not args.no_shadow, args.max_ticks
    if not animation.movie and not animation.frames:
        sys.exit(f"{animation.name}: the file has no frames"
                 + (", its script draws everything.\n" if animation.has_script else ".\n") + "\n".join(warnings))
    turning = player.turns(animation)
    chosen = [d for d in range(4) if DIRS[d] in args.dirs] if turning else [2]
    timelines = {d: player.timeline(animation, d, args.own_frames) for d in chosen}
    if player.total >= args.max_ticks:
        warn(f"stopped at {args.max_ticks} ticks (--max-ticks)")
    # One box for all directions and frames, so every picture lines up with the others.
    box = union([painter.bounds(entry[3]) for line in timelines.values() for entry in line])
    if not box:
        sys.exit(f"{animation.name}: nothing to draw with these parameters. Try --info.\n" + "\n".join(warnings))

    folder = Path(args.out) / animation.name if args.out else Path("animation_frames") / animation.name
    clean(folder)
    folder.mkdir(parents=True, exist_ok=True)
    files, directions, rows = [], {}, []
    for direction, entries in timelines.items():
        label = DIRS[direction] if turning else ""
        (folder / label).mkdir(exist_ok=True)
        images, listed = [], []
        for number, (tick, ticks, index, commands) in enumerate(entries):
            image = enlarge(painter.paint(commands, box, args.background), args.scale)
            name = f"{label}/{number:03}.png" if label else f"{number:03}.png"
            image.save(folder / name)
            images.append(image)
            files.append(name)
            entry = {"file": name, "at": round(tick * TICK_MS), "ms": round(ticks * TICK_MS)}
            if index >= 0:
                entry["frame"] = index
                if animation.frames[index].sounds:
                    entry["sounds"] = animation.frames[index].sounds
                if animation.frames[index].marks:
                    entry["marks"] = animation.frames[index].marks
            listed.append(entry)
        directions[label or "all"] = listed
        rows.append(images)
        if args.gif:
            name = f"{label or animation.name}.gif"
            save_gif(folder / name, images, [e["ms"] for e in listed], animation.loop)
            files.append(name)
    if args.sheet:
        save_sheet(folder / "sheet.png", rows)
        files.append("sheet.png")
    manifest = {
        "animation": str(animation.path), "size": [(box[2] - box[0]) * args.scale, (box[3] - box[1]) * args.scale],
        "scale": args.scale,
        "origin": [-box[0] * args.scale, -box[1] * args.scale],
        "loop": animation.loop, "continuous": animation.continuous, "single_direction": animation.single,
        "smooth": animation.smooth, "next": animation.next, "parts": look.parts,
        "attr": look.attrs, "param": params, "images": assets.used,
        "directions": directions, "warnings": warnings, "files": files,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), "utf-8")
    print(f"{animation.name}: {', '.join(f'{k} {len(v)}' for k, v in directions.items())} frame(s), "
          f"{manifest['size'][0]}x{manifest['size'][1]} px -> {folder.resolve()}")


def show_info(animation):
    kind = "movie" if animation.movie else "1 direction" if animation.single else "4 directions"
    flags = [n for n, on in (("loop", animation.loop), ("continuous", animation.continuous), ("antialias", animation.antialias), ("smooth", animation.smooth),
                             ("rotateprojectile", animation.rotate_projectile), ("script", animation.has_script)) if on]
    print(f"{animation.name}  ({animation.path})")
    count = f"{animation.ticks} ticks" if animation.movie else f"{len(animation.frames)} frames"
    print(f"  {kind}, {count}, {animation.ms} ms  {' '.join(flags)}"
          + (f"  next {animation.next}" if animation.next else ""))
    print("  Accepts:")
    for source, kind in animation.sources().items():
        default = animation.defaults.get(source) or {"SPRITES": "sprites.png", "PICS": "pics1.png"}.get(source)
        print(f"    --{source.lower():<9} {kind}" + (f"  (default {default})" if default else ""))
    fixed = sorted({s.source for s in animation.sprites.values()
                    if s.source not in PARTS and not re.fullmatch(r"(PARAM|ATTR)\d+", s.source)})
    if fixed:
        print("  Fixed images: " + ", ".join(fixed))


# ---------------------------------------------------------------- command line


def parse_color(text):
    try:
        return ImageColor.getrgb(text if text.startswith("#") or not re.fullmatch(r"[0-9a-fA-F]{6}", text)
                                 else "#" + text)[:3]
    except ValueError as error:
        raise argparse.ArgumentTypeError(str(error))


def main():
    # --attr3 X and --param3 X (any number) are taken out first; argparse reads the rest.
    argv, numbered, i = sys.argv[1:], {"attr": {}, "param": {}}, 0
    rest = []
    while i < len(argv):
        found = re.fullmatch(r"--(attr|param)([1-9]\d*)(?:=(.*))?", argv[i])
        if not found:
            rest.append(argv[i])
        elif found[3] is not None:
            numbered[found[1]][int(found[2])] = found[3]
        elif i + 1 < len(argv):
            i += 1
            numbered[found[1]][int(found[2])] = argv[i]
        else:
            sys.exit(f"{argv[i]} needs a value")
        i += 1

    cli = argparse.ArgumentParser(
        description="Render animations to PNG frames, one folder per direction.", allow_abbrev=False,
        epilog="Also --attr1 .. --attr255 and --param1 .. --param30. Use 'none' as a value to leave a part out.")
    cli.add_argument("animation", nargs="+", help="animation names or paths; * and ? work on the names of all folders")
    for part in PARTS:
        cli.add_argument("--" + part.lower(), metavar="IMAGE")
    cli.add_argument("--colors", metavar="C,C,C,C,C", help="skin,coat,sleeves,shoes,belt of a classic body image")
    cli.add_argument("--no-defaults", action="store_true",
                     help="do not fill missing parts from the default lines; show exactly what the client would")
    cli.add_argument("--info", action="store_true", help="only list what the animation accepts")
    cli.add_argument("--out", metavar="FOLDER", help="where the <animation> folder goes (default: animation_frames)")
    cli.add_argument("--dirs", default=",".join(DIRS), help="for example down,left")
    cli.add_argument("--own-frames", action="store_true",
                     help="exactly one picture per frame of the animation, also when a worn animation or a GIF changes in between")
    cli.add_argument("--gif", action="store_true", help="also save an animated preview per direction")
    cli.add_argument("--sheet", action="store_true", help="also save sheet.png: a row per direction")
    cli.add_argument("--scale", type=int, default=1, help="enlarge the pixels, for example 4")
    cli.add_argument("--background", type=parse_color, metavar="COLOR", help="solid colour instead of transparent")
    cli.add_argument("--no-shadow", action="store_true", help="leave sprite 0 out")
    cli.add_argument("--max-ticks", type=int, default=600, help="longest animation, in ticks of 50 ms")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER",
                     help="search this folder first; can be repeated")
    args = cli.parse_args(rest)
    args.dirs = [d.strip() for d in args.dirs.split(",")]
    if not args.dirs or set(args.dirs) - set(DIRS):
        cli.error("--dirs takes " + ", ".join(DIRS))
    if args.scale < 1 or args.max_ticks < 1:
        cli.error("--scale and --max-ticks must be 1 or more")

    assets = Assets([*args.root, *DEFAULT_ROOTS])
    names = []
    for name in args.animation:
        if any(c in name for c in "*?"):
            pattern = re.escape(bare(name.lower())).replace(r"\*", ".*").replace(r"\?", ".")
            matches = sorted({bare(f) for index in assets.index for f in index if is_animation(f) and re.fullmatch(pattern, bare(f))})
            if not matches:
                cli.error(f"no animation matches {name}")
            names += matches
        else:
            names.append(name)

    failed, order = False, (list(assets.roots), list(assets.index))
    for name in names:
        warnings.clear()
        assets.used, assets.images, assets.animations = {}, {}, {}
        animation = assets.animation(name)
        if not animation:
            print(warnings[0], file=sys.stderr)
            failed = True
            continue
        if args.info:
            show_info(animation)
        else:
            if not args.root:
                assets.roots, assets.index = list(order[0]), list(order[1])
                assets.prefer(animation.path)
            look, params = Look(), {}
            if not args.no_defaults:
                for key, value in animation.defaults.items():
                    found = re.fullmatch(r"(ATTR|PARAM)(\d+)", key)
                    if found:
                        (look.attrs if found[1] == "ATTR" else params)[int(found[2])] = value
                    elif key in PARTS:
                        look.parts[key] = value
            look.parts.update({p: getattr(args, p.lower()) for p in PARTS if getattr(args, p.lower()) is not None})
            look.attrs.update(numbered["attr"])
            params.update(numbered["param"])
            for values in (look.parts, look.attrs, params):
                for key in [k for k, v in values.items() if v.lower() == "none"]:
                    values[key] = ""
            if args.colors:
                parts = args.colors.split(",")
                look.colors = tuple(parse_color(c.strip()) if c.strip() else None for c in parts[:5])
            try:
                render(animation, assets, look, params, args)
            except SystemExit as error:
                print(error, file=sys.stderr)
                failed = True
                continue
        for text in warnings:
            print("  note: " + text)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

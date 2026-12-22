# Renders a gani to PNG frames, one folder per direction, following docs/gs2/formats/gani.md.
# Usage:   python render_gani.py idle --head head_hero.png --body body_hero.png --attr1 hat_wizard.png
#          python render_gani.py idle --info
# Manual:  docs/tools/ganis.md. Needs Python 3.10+, Pillow and numpy.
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


def is_image(text):
    return text.lower().endswith(IMAGE_EXTS)


def blend_mode(color, mode):
    """Mode 0 only adds light when alpha is between 0 and 1 (TColorTransform.SetFromColor)."""
    if mode == 0 and 0 < color[3] < 1 and max(color[:3]) > 0:
        return 0
    return mode if mode in (2, 3) else 1


class Sprite:
    def __init__(self, source, left, top, width, height):
        self.source, self.rect = source, (left, top, width, height)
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
        self.dirs, self.wait, self.sounds = [], 0, []

    @property
    def ticks(self):
        return max(1, 1 + self.wait)


class Gani:
    def __init__(self, path):
        self.path, self.name = Path(path), Path(path).stem.lower()
        self.sprites, self.frames, self.defaults, self.actors = {}, [], {}, []
        self.loop = self.continuous = self.single = self.antialias = False
        self.movie = self.has_script = self.rotate_projectile = False
        self.setbackto, self.layer, self.length = "", 0, 100
        self.parse(self.path.read_bytes().decode("cp1252", "replace"))

    def parse(self, text):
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
                        frame.sounds.append(words(rest)[0])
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
        self.sprites_in_use = {n for f in self.frames for d in f.dirs for n, _, _ in d}

    def outside(self, key, rest, bare):
        args = words(rest)[:150]
        if key == "SPRITE" and len(args) >= 6:
            self.sprites.setdefault(read_int(args[0]), Sprite(args[1], *map(read_int, args[2:6])))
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
            self.setbackto = rest.strip()
        elif key == "FRAMES" and rest.strip():
            self.length = read_int(rest)
        elif key == "LAYER" and rest.strip():
            n = read_int(rest)
            self.layer = n - 1 if n < 3 else 8 if n == 3 else n + 6
        elif key.startswith("DEFAULT") and rest.strip():
            self.defaults[key[7:]] = rest.strip()  # the client ignores these; they are the gani editor's preview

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
    def ticks(self):
        return max(1, self.length) if self.movie else sum(f.ticks for f in self.frames)

    def frame_at(self, tick):
        if not self.frames:
            return -1
        tick = tick % self.ticks if self.loop else min(tick, self.ticks - 1)
        for index, frame in enumerate(self.frames):
            tick -= frame.ticks
            if tick < 0:
                return index
        return len(self.frames) - 1

    def sources(self):
        """Every part, attribute and parameter that the gani can take, in order of first use."""
        found = {}
        for sprite in self.sprites.values():
            if re.fullmatch(r"(PARAM|ATTR)[1-9]\d*", sprite.source) or sprite.source in PARTS:
                found[sprite.source] = "image or .gani" if sprite.source.startswith("ATTR") else "image"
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
        self.images, self.ganis, self.used = {}, {}, {}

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
        """Search the folder tree that holds this file right after the first folder of the project, so a gani keeps its own server's images."""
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

    def gani(self, name):
        if name.lower().endswith(".gani"):
            path, name = self.find(name), name[:-5]
        else:
            path = self.find(name + ".gani")
        if not path:
            warn(f"animation not found: {name}.gani")
            return None
        if path not in self.ganis:
            self.ganis[path] = Gani(path)
            self.used[os.path.basename(path)] = path
        return self.ganis[path]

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
    """What the object that plays the gani wears: parts, attributes and the five body colours."""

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
        self.total = 1  # grows with the length of every worn gani and animated image that is met
        self.shadow = True

    def commands(self, gani, tick, direction):
        """Everything drawn at a tick, back to front: (layer, image name, image frame, sprite, x, y, antialias, body colours)."""
        out = []
        self.play(gani, self.look, self.params, tick, direction, 0, 0, 0, out, ())
        return sorted(out, key=lambda c: c[0])

    def play(self, gani, look, params, tick, direction, x, y, layer, out, parents):
        if len(parents) > MAX_DEPTH:
            return warn("worn ganis are nested too deeply")
        if gani.has_script:
            warn(f"{gani.name}: has a SCRIPT block; what the script draws (showimg...) is not rendered")
        parents = parents + (gani.name,)
        if gani.movie:
            return self.play_movie(gani, look, params, tick, direction, x, y, layer, out, parents)
        index = gani.frame_at(tick)
        if index < 0:
            return warn(f"{gani.name}: has no frames")
        lines = gani.frames[index].dirs
        for token, dx, dy in lines[0 if gani.single else direction]:
            self.place(gani, token, look, params, tick, direction, x + dx, y + dy, layer, out, parents)

    def place(self, gani, token, look, params, tick, direction, x, y, layer, out, parents, chain=()):
        if isinstance(token, str):
            token = read_int(look.value(token, params))
        if token not in gani.sprites or token in chain or (token == 0 and not self.shadow):
            return
        sprite, chain = gani.sprites[token], chain + (token,)
        args = (look, params, tick, direction)
        for attached, dx, dy in reversed(sprite.below):
            self.place(gani, attached, *args, x + dx, y + dy, layer, out, parents, chain)
        self.draw(gani, sprite, *args, x, y, layer, out, parents)
        for attached, dx, dy in sprite.above:
            self.place(gani, attached, *args, x + dx, y + dy, layer, out, parents, chain)

    def draw(self, gani, sprite, look, params, tick, direction, x, y, layer, out, parents):
        name = look.value(sprite.source, params)
        if re.fullmatch(r"(PARAM|ATTR)\d+", sprite.source):
            child_name, *child_params = [p.strip() for p in name.split(",")]
            if sprite.source.startswith("ATTR") and child_name.lower().endswith(".gani"):
                child = self.assets.gani(child_name)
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
            time = tick * TICK_MS % cycle
            while time >= frames[index][1]:
                time -= frames[index][1]
                index += 1
        body = look.colors if sprite.source == "BODY" else None
        out.append((layer, name, index, sprite, x, y, gani.antialias, body))

    def play_movie(self, gani, look, params, tick, direction, x, y, layer, out, parents):
        tick = tick % gani.ticks if gani.loop else min(tick, gani.ticks - 1)
        placed = []
        for order, actor in enumerate(gani.actors):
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
                self.place(gani, token, look, params, tick, direction, *at, out, parents)
            elif kind == "CHAR":
                actor_look = copy.deepcopy(look)
                if state.get("playerlook", "false").lower() != "true":
                    actor_look.attrs, actor_look.colors = {}, None
                    for part in ("HEAD", "BODY", "SWORD", "SHIELD", "HORSE"):
                        actor_look.parts[part] = state.get(part.lower(), "")
                    actor_look.attrs = {int(k[4:]): v for k, v in state.items() if re.fullmatch(r"attr\d+", k)}
                numbered = {int(k[5:]): v for k, v in state.items() if re.fullmatch(r"param\d+", k)}
                child = self.assets.gani(state.get("ani") or "idle")
                if child and child.name not in parents:
                    self.play(child, actor_look, numbered, tick - started, read_int(state.get("dir", "2")) % 4,
                              *at, out, parents)
            elif kind == "TEXT":
                warn(f"{gani.name}: movie TEXT actors are not rendered")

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

    def turns(self, gani, depth=0):
        """True when the picture depends on the direction, also through a worn gani."""
        if gani.movie:
            return False
        if not gani.single:
            return True
        names = [self.look.value(s.source, {}) for s in gani.sprites.values() if s.source.startswith("ATTR")]
        children = [self.assets.gani(n.split(",")[0].strip()) for n in names if ".gani" in n.lower()]
        return depth < MAX_DEPTH and any(c and c.name != gani.name and self.turns(c, depth + 1) for c in children)

    def timeline(self, gani, direction, gani_frames_only):
        """[(tick, ticks, gani frame, draw commands)]: a new entry whenever the gani frame or the picture changes."""
        entries, tick, last = [], 0, None
        self.total = gani.ticks
        while tick < self.total:
            index = -1 if gani.movie else gani.frame_at(tick)
            commands = self.commands(gani, tick, direction)
            if gani_frames_only:
                self.total = gani.ticks
            elif gani.loop and gani.ticks:
                self.total = math.ceil(self.total / gani.ticks) * gani.ticks
            self.total = min(self.total, self.limit)
            key = index if gani_frames_only and index >= 0 else (index, commands)
            if entries and key == last:
                entries[-1][1] += 1
            else:
                entries.append([tick, 1, index, commands])
                last = key
            tick += 1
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


def render(gani, assets, look, params, args):
    player, painter = Player(assets, look, params), Painter(assets)
    player.shadow, player.limit = not args.no_shadow, args.max_ticks
    if not gani.movie and not gani.frames:
        sys.exit(f"{gani.name}: the file has no frames"
                 + (", its SCRIPT block draws everything.\n" if gani.has_script else ".\n") + "\n".join(warnings))
    turning = player.turns(gani)
    chosen = [d for d in range(4) if DIRS[d] in args.dirs] if turning else [2]
    timelines = {d: player.timeline(gani, d, args.gani_frames) for d in chosen}
    if player.total >= args.max_ticks:
        warn(f"stopped at {args.max_ticks} ticks (--max-ticks)")
    # One box for all directions and frames, so every picture lines up with the others.
    box = union([painter.bounds(entry[3]) for line in timelines.values() for entry in line])
    if not box:
        sys.exit(f"{gani.name}: nothing to draw with these parameters. Try --info.\n" + "\n".join(warnings))

    folder = Path(args.out) / gani.name if args.out else Path("gani_frames") / gani.name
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
            entry = {"file": name, "tick": tick, "ms": ticks * TICK_MS}
            if index >= 0:
                entry["gani_frame"] = index
                if gani.frames[index].sounds:
                    entry["sounds"] = gani.frames[index].sounds
            listed.append(entry)
        directions[label or "all"] = listed
        rows.append(images)
        if args.gif:
            name = f"{label or gani.name}.gif"
            save_gif(folder / name, images, [e["ms"] for e in listed], gani.loop)
            files.append(name)
    if args.sheet:
        save_sheet(folder / "sheet.png", rows)
        files.append("sheet.png")
    manifest = {
        "gani": str(gani.path), "size": [(box[2] - box[0]) * args.scale, (box[3] - box[1]) * args.scale],
        "scale": args.scale,
        "origin": [-box[0] * args.scale, -box[1] * args.scale],
        "loop": gani.loop, "continuous": gani.continuous, "single_direction": gani.single,
        "setbackto": gani.setbackto, "parts": look.parts,
        "attr": look.attrs, "param": params, "images": assets.used,
        "directions": directions, "warnings": warnings, "files": files,
    }
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False), "utf-8")
    print(f"{gani.name}: {', '.join(f'{k} {len(v)}' for k, v in directions.items())} frame(s), "
          f"{manifest['size'][0]}x{manifest['size'][1]} px -> {folder.resolve()}")


def show_info(gani):
    kind = "movie" if gani.movie else "1 direction" if gani.single else "4 directions"
    flags = [n for n, on in (("LOOP", gani.loop), ("CONTINUOUS", gani.continuous), ("ANTIALIAS", gani.antialias),
                             ("ROTATEPROJECTILE", gani.rotate_projectile), ("SCRIPT", gani.has_script)) if on]
    print(f"{gani.name}  ({gani.path})")
    count = f"{gani.ticks} ticks" if gani.movie else f"{len(gani.frames)} frames"
    print(f"  {kind}, {count}, {gani.ticks * TICK_MS} ms  {' '.join(flags)}"
          + (f"  SETBACKTO {gani.setbackto}" if gani.setbackto else ""))
    print("  Accepts:")
    for source, kind in gani.sources().items():
        default = gani.defaults.get(source) or {"SPRITES": "sprites.png", "PICS": "pics1.png"}.get(source)
        print(f"    --{source.lower():<9} {kind}" + (f"  (default {default})" if default else ""))
    fixed = sorted({s.source for s in gani.sprites.values()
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
        description="Render ganis to PNG frames, one folder per direction.", allow_abbrev=False,
        epilog="Also --attr1 .. --attr255 and --param1 .. --param30. Use 'none' as a value to leave a part out.")
    cli.add_argument("gani", nargs="+", help="gani names or paths; * and ? work on the names of all folders")
    for part in PARTS:
        cli.add_argument("--" + part.lower(), metavar="IMAGE")
    cli.add_argument("--colors", metavar="C,C,C,C,C", help="skin,coat,sleeves,shoes,belt of a classic body image")
    cli.add_argument("--no-defaults", action="store_true",
                     help="do not fill missing parts from the DEFAULT lines; show exactly what the client would")
    cli.add_argument("--info", action="store_true", help="only list what the gani accepts")
    cli.add_argument("--out", metavar="FOLDER", help="where the <gani> folder goes (default: gani_frames)")
    cli.add_argument("--dirs", default=",".join(DIRS), help="for example down,left")
    cli.add_argument("--gani-frames", action="store_true",
                     help="exactly one picture per frame of the gani, also when a worn gani or a GIF changes in between")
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
    for name in args.gani:
        if any(c in name for c in "*?"):
            pattern = re.escape(name.lower().removesuffix(".gani")).replace(r"\*", ".*").replace(r"\?", ".")
            matches = sorted({f for index in assets.index for f in index if re.fullmatch(pattern + r"\.gani", f)})
            if not matches:
                cli.error(f"no gani matches {name}")
            names += matches
        else:
            names.append(name)

    failed, order = False, (list(assets.roots), list(assets.index))
    for name in names:
        warnings.clear()
        assets.used, assets.images, assets.ganis = {}, {}, {}
        gani = assets.gani(name)
        if not gani:
            print(warnings[0], file=sys.stderr)
            failed = True
            continue
        if args.info:
            show_info(gani)
        else:
            if not args.root:
                assets.roots, assets.index = list(order[0]), list(order[1])
                assets.prefer(gani.path)
            look, params = Look(), {}
            if not args.no_defaults:
                for key, value in gani.defaults.items():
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
                render(gani, assets, look, params, args)
            except SystemExit as error:
                print(error, file=sys.stderr)
                failed = True
                continue
        for text in warnings:
            print("  note: " + text)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

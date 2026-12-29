# Simulates a particle emitter as the client does, from a JSON description, and writes the GS2 code for it.
# Usage:   python render_particles.py smoke.json
# Manual:  docs/tools/particles.md. The rules come from the client's particle code.
import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

import numpy
from PIL import Image, ImageColor, ImageDraw, ImageFont

import render_animation
from render_animation import DEFAULT_ROOTS, Assets, Look, Painter, Player, blend_mode, clean, save_gif, save_sheet

TICK = 0.05
START = 1000.0  # any time that is not 0
FIELDS = ("x y z movex movey movez angle zangle speed rotation spin stretchx stretchy red green blue alpha zoom").split()
PARTICLE = {"lifetime": 0, "angle": 0, "zangle": 0, "speed": 1, "rotation": 0, "spin": 0, "stretchx": 1, "stretchy": 1,
            "red": 1, "green": 1, "blue": 1, "alpha": 1, "zoom": 1, "mode": 0, "image": "", "layer": None,
            "partx": 0, "party": 0, "partw": 0, "parth": 0, "uniqueparticle": False, "ani": "", "dir": 2, "playerlook": True,
            "text": None, "font": "", "style": "", "textshadow": False, "shadowoffset": None, "shadowcolor": None}
EMITTER = {"nrofparticles": 0, "delaymin": 1, "delaymax": 1, "maxparticles": 100000, "movementfactor": 1,
           "firstinfront": True, "emitautomatically": True, "attachposition": False, "autorotation": False,
           "wraptoclippingbox": False, "emissionoffset": [0, 0, 0], "clippingbox": [-64, -64, -64, 64, 64, 64]}
MODIFIERS = {"local": "addlocalmodifier", "global": "addglobalmodifier", "emit": "addemitmodifier"}
notes = []


def note(text):
    if text not in notes:
        notes.append(text)


def shows(kind):
    """What a particle type shows: "ani", "text" or "image"."""
    return "ani" if kind.get("ani") else "text" if kind.get("text") is not None else "image"


def missing(kind, assets):
    """The name of the file that this particle type needs and that was not found, or nothing."""
    if shows(kind) == "ani":
        name = kind["ani"].split(",")[0].strip()
        return "" if assets.animation(name) else name
    return kind.get("image") or "(no image)" if shows(kind) == "image" and not assets.image(kind.get("image", "")) else ""


def look_for(animation, own=True):
    """The look of the owner, here the preview images of the animation, or the client's plain look."""
    look = Look()
    if own:
        for part, value in animation.defaults.items():
            if re.fullmatch(r"ATTR\d+", part):
                look.attrs.setdefault(int(part[4:]), value)
            else:
                look.parts.setdefault(part, value)
    else:
        look.colors = PLAIN_COLORS
        look.parts.update(SWORD="sword1.png", SHIELD="shield1.png", BODY="body.png", HEAD="head26.png")
    return look


# Skin, coat, sleeves, shoes and belt when playerlook is false (TShowImgContent.DefaultColorNames).
PLAIN_COLORS = ((255, 173, 107), (206, 24, 41), (0, 0, 0), (206, 24, 41), (0, 0, 0))


class Worn:
    """The animation of a particle type. Every particle plays it from its own first frame."""

    def __init__(self, kind, assets):
        name, *params = [p.strip() for p in kind["ani"].split(",")]
        self.animation, self.assets, self.dir, self.own = assets.animation(name), assets, int(kind["dir"]) % 4, kind["playerlook"]
        self.params, self.painter, self.seen = dict(enumerate(params, 1)), Painter(assets), {}

    def at(self, age):
        """The draw commands after this many ticks, and the middle that the animation turns around."""
        animation, chain = self.animation, 0
        while animation.next and not animation.loop and age >= animation.ticks and chain < 5:
            after = self.assets.animation(animation.next)
            if not after:
                break
            age, animation, chain = age - animation.ticks, after, chain + 1
        if animation.ticks:
            age = age % animation.ticks if animation.loop else min(age, animation.ticks - 1)
        # Worn animations and animated images may be longer than the animation itself; they are cut at its end here.
        key = (animation.name, age)
        if key not in self.seen:
            player = Player(self.assets, look_for(animation, self.own), self.params)
            self.seen[key] = (player.commands(animation, age, self.dir), self.middle(animation))
        return self.seen[key]

    @staticmethod
    def middle(animation):
        boxes = []

        def add(number, x, y, depth=0):
            sprite = animation.sprites.get(number)
            width, height = sprite.rect[2:] if sprite else (32, 32)
            grow = (sprite.zoom - 1) / 2 if sprite else 0
            left, top = int(x - width * grow), int(y - height * grow)
            boxes.append((left, top, left + int(width * (1 + 2 * grow)), top + int(height * (1 + 2 * grow))))
            for attached, dx, dy in (sprite.above + sprite.below if sprite and depth < 6 else []):
                add(attached, x + dx, y + dy, depth + 1)

        for line in ([] if animation.movie else [line for frame in animation.frames for line in frame.dirs]):
            for number, x, y in line:
                add(number, x, y)
        if not boxes:
            return 24, 24
        # The client takes half of the size and leaves the start of the box out.
        return ((max(b[2] for b in boxes) - min(b[0] for b in boxes)) // 2,
                (max(b[3] for b in boxes) - min(b[1] for b in boxes)) // 2)


class Particle:
    def __init__(self, kind):
        self.kind, self.age = kind, 0
        self.mode, self.lifetime = kind["mode"], kind["lifetime"]
        self.x = self.y = self.z = 0.0
        for field in FIELDS[6:]:
            setattr(self, field, float(kind[field]))
        for field in ("stretchx", "stretchy"):
            self.change(field, "replace", getattr(self, field), 1)
        self.born, self.states, self.fresh = 0.0, [], False
        self.aim()

    def aim(self):
        """Angle pi/2 is up; y counts down."""
        flat = math.cos(self.zangle) * self.speed
        self.movex, self.movey = flat * math.cos(self.angle), -flat * math.sin(self.angle)
        self.movez = math.sin(self.zangle) * self.speed

    def change(self, field, operation, value, factor):
        old = getattr(self, field)
        if operation == "add":
            value = old + value * (factor if field in ("x", "y", "z") else 1)
        elif operation == "multiply":
            value = old * value
        if field in ("red", "green", "blue"):
            value = max(0.0, value)
        elif field in ("stretchx", "stretchy"):
            value = math.copysign(min(32.0, max(0.001, abs(value))), value)
        elif field == "zangle":
            value = min(math.pi / 2, max(-math.pi / 2, value))
        elif field == "angle":
            value %= 2 * math.pi
        setattr(self, field, value)
        if field in ("angle", "zangle", "speed"):
            self.aim()
        elif field in ("movex", "movey", "movez"):
            self.speed = math.sqrt(self.movex ** 2 + self.movey ** 2 + self.movez ** 2)
            self.angle = math.atan2(-self.movey, self.movex) % (2 * math.pi)
            self.zangle = math.asin(self.movez / self.speed) if self.speed else 0.0


class Modifier:
    def __init__(self, row):
        self.kind, self.low, self.high = row[0], float(row[1]), float(row[2])
        self.changes = [tuple(row[3:7]), *(tuple(extra) for extra in row[7:])]
        if self.kind not in ("once", "impulse", "range"):
            raise ValueError(f"unknown modifier {self.kind}: use once, impulse or range")
        for field, operation, _, _ in self.changes:
            if field not in FIELDS or operation not in ("replace", "add", "multiply"):
                raise ValueError(f"unknown change {field} {operation}")
        if self.kind == "range":
            if any(c[1] == "multiply" for c in self.changes):
                note("a range modifier ignores multiply; use replace")
            if len(self.changes) > 1:
                note("a range modifier only does its first change; addmod has no effect there, add another modifier")
            if self.changes[0][1] == "add":
                note("add in a range modifier is an amount for each second, not a total")

    def begin(self, now, rng):
        return now if self.kind == "range" else now + rng.uniform(self.low, self.high)

    def apply(self, particle, start, now, seconds, rng, factor, keep):
        """Returns the new start time of this modifier for the particle."""
        if self.kind == "range":
            passed = now - start
            if self.low <= passed + 1e-6 and passed <= self.high + 0.1 + 1e-6:
                for field, operation, first, last in self.changes:
                    if operation == "multiply":
                        continue
                    share = (passed - self.low) / (self.high - self.low) if self.high > self.low else 1
                    if operation == "add":
                        if passed > self.high + 1e-6:
                            continue
                        particle.change(field, "add", (first + (last - first) * share) * seconds, factor)
                    else:
                        particle.change(field, "replace", first + (last - first) * min(1, share), factor)
                    break
            return start
        if start is None or now + 1e-6 < start:
            return start
        for field, operation, first, last in self.changes:
            particle.change(field, operation, rng.uniform(first, last), factor)
        if keep:
            return start
        return None if self.kind == "once" else now + rng.uniform(self.low, self.high)


class Emitter:
    def __init__(self, spec, rng, assets):
        unknown = set(spec.get("emitter", {})) - set(EMITTER)
        if unknown:
            raise ValueError("this tool does not simulate the emitter option " + ", ".join(sorted(unknown)))
        self.set, self.rng = {**EMITTER, **spec.get("emitter", {})}, rng
        self.kinds = []
        for kind in spec["particles"]:
            if set(kind) - set(PARTICLE):
                raise ValueError("this tool does not simulate the particle option " + ", ".join(sorted(set(kind) - set(PARTICLE))))
            self.kinds.append({**PARTICLE, **kind})
            if self.kinds[-1]["lifetime"] <= 0:
                note("lifetime is 0: the particle is never seen")
            if missing(self.kinds[-1], assets):
                raise ValueError(f"not found: {missing(self.kinds[-1], assets)}")
            if shows(self.kinds[-1]) == "ani":
                self.kinds[-1]["worn"] = Worn(self.kinds[-1], assets)
        first = self.kinds[0]
        # One plain image type is drawn in one batch by the client; everything else particle by particle.
        self.batch = len(self.kinds) == 1 and shows(first) == "image" and not first["uniqueparticle"]
        if self.batch and first["partw"] > 0 and first["parth"] > 0:
            note("partx, party, partw and parth do nothing with one particle type: the whole image is drawn. "
                 "Set uniqueparticle = true to use them")
        self.animations = shows(first) == "ani"
        if not self.animations and any(shows(k) == "ani" for k in self.kinds):
            note("an animation is only drawn when the first particle type is an animation too")
        if self.set["nrofparticles"] < 1:
            note("nrofparticles is 0 by default: nothing is emitted until it is set")
        self.mods = {name: [Modifier(row) for row in spec.get(name, [])] for name in MODIFIERS}
        self.global_starts, self.emit_starts = [], []
        self.living, self.waiting, self.emitted, self.most = [], None, 0, 0
        self.dead = int(spec.get("warmup", 0))  # particles that lived and died before the start
        self.drop = Emitter(spec["dropemitter"], rng, assets) if "dropemitter" in spec else None

    def begin(self, now):
        self.global_starts = [m.begin(now, self.rng) for m in self.mods["global"]]
        self.emit_starts = [m.begin(now, self.rng) for m in self.mods["emit"]]
        if self.drop:
            self.drop.begin(now)

    def emit(self, at, now):
        factor = self.set["movementfactor"]
        for _ in range(int(min(1000, self.set["nrofparticles"], self.set["maxparticles"] - len(self.living)))):
            particle = Particle(self.rng.choice(self.kinds))
            offset = self.set["emissionoffset"]
            base = (0, 0, 0) if self.set["attachposition"] else at
            particle.x, particle.y, particle.z = (b + o * factor for b, o in zip(base, [*offset, 0][:3]))
            # The client uses dead particles again. An animation only shows in such a particle: a new one has no owner
            # yet when the animation is copied into it (TParticle.InitFromType), so nothing is made.
            particle.fresh = not self.dead
            self.dead -= not particle.fresh
            if particle.fresh and shows(particle.kind) == "ani":
                note("an animation particle is invisible until the emitter has a dead particle to use again. Set \"warmup\" "
                     "to the most particles alive at once: the GS2 code then lets that many die first")
            particle.born = now
            particle.states = [m.begin(now, self.rng) for m in self.mods["local"]]
            self.living.append(particle)
            self.emitted += 1
            self.step(particle, at, now, 0.0)

    def step(self, particle, at, now, seconds):
        outcome = self.update(particle, at, now, seconds)
        if outcome:
            self.living.remove(particle)
            self.dead += 1
            if outcome == "finished" and self.drop:
                base = at if self.set["attachposition"] else (0, 0, 0)
                self.drop.emit((particle.x + base[0], particle.y + base[1], particle.z + base[2]), now)

    def update(self, particle, at, now, seconds):
        if len(self.living) > self.set["maxparticles"]:
            return "discarded"
        if now - particle.born >= particle.lifetime - 1e-6:
            return "finished"
        factor = self.set["movementfactor"]
        for index, modifier in enumerate(self.mods["local"]):
            particle.states[index] = modifier.apply(particle, particle.states[index], now, seconds, self.rng, factor, False)
        for modifier, start in zip(self.mods["global"], self.global_starts):
            modifier.apply(particle, start, now, seconds, self.rng, factor, True)
        particle.x += particle.movex * seconds * factor
        particle.y += particle.movey * seconds * factor
        particle.z += particle.movez * seconds * factor
        if self.set["autorotation"]:
            particle.rotation = particle.angle - (math.pi / 2 if shows(particle.kind) == "ani" else 0)
        else:
            particle.rotation += particle.spin * seconds
        base = (0, 0, 0) if self.set["attachposition"] else at
        box, place = self.set["clippingbox"], [particle.x - base[0], particle.y - base[1], particle.z - base[2]]
        for axis, field in enumerate("xyz"):
            low, high = box[axis], box[axis + 3]
            if not low <= place[axis] <= high:
                if not self.set["wraptoclippingbox"] or high <= low:
                    return "discarded"
                setattr(particle, field, getattr(particle, field) + math.floor((high - place[axis]) / (high - low)) * (high - low))
        particle.age += 1
        return None

    def tick(self, at, now, burst):
        due = burst
        if self.set["emitautomatically"]:
            if self.waiting is None:  # the first tick only starts the clock
                self.waiting = now + self.rng.uniform(self.set["delaymin"], self.set["delaymax"])
            elif now + 1e-6 >= self.waiting:
                due = True
                self.waiting = now + self.rng.uniform(self.set["delaymin"], self.set["delaymax"])
        if due:
            for index, modifier in enumerate(self.mods["emit"]):
                start = self.emit_starts[index]
                for kind in self.kinds:
                    model = Particle(kind)
                    self.emit_starts[index] = modifier.apply(model, start, now, TICK, self.rng, 1, False)
                    kind.update({f: getattr(model, f) for f in FIELDS[6:]})
        for particle in reversed(self.living[:]):
            self.step(particle, at, now, TICK)
        if due:
            self.emit(at, now)
        for index, modifier in enumerate(self.mods["global"]):
            start = self.global_starts[index]
            if modifier.kind != "range" and start is not None and now + 1e-6 >= start:
                self.global_starts[index] = None if modifier.kind == "once" else modifier.begin(now, self.rng)
        self.most = max(self.most, len(self.living))
        if self.drop:
            self.drop.tick_dropped(at, now)

    def tick_dropped(self, at, now):
        for particle in reversed(self.living[:]):
            self.step(particle, at, now, TICK)

    def draw(self, canvas, assets, at, corner, ms=0):
        if self.drop:
            self.drop.draw(canvas, assets, at, corner, ms)
        order = reversed(self.living) if self.set["firstinfront"] else self.living
        for p in list(order):
            base = at if self.set["attachposition"] else (0, 0, 0)
            x = math.floor((p.x + base[0] - corner[0]) * 16)
            y = math.floor((p.y + base[1] - p.z - base[2] - corner[1]) * 16)
            mode = p.mode if self.batch else blend_mode((p.red, p.green, p.blue, p.alpha), p.mode)
            what = shows(p.kind)
            if what == "text":
                self.write(canvas, assets, x, y, p)
            elif what == "ani":
                if self.animations and p.alpha > 0 and not p.fresh:
                    self.play(canvas, x, y, p, mode)
            else:
                image, (left, top, width, height) = moment(assets.image(p.kind["image"]), ms), (
                    int(p.kind[k]) for k in ("partx", "party", "partw", "parth"))
                if width > 0 and height > 0 and not self.batch:
                    image = image.crop((left, top, left + width, top + height))
                put(canvas, image, x, y, p, mode)

    @staticmethod
    def play(canvas, x, y, p, mode):
        worn = p.kind["worn"]
        commands, middle = worn.at(p.age)
        for command in commands:
            image, left, top = worn.painter.piece(command)
            if image:
                blend = command[3].blend
                put(canvas, image, x + left, y + top, p, mode if blend == 1 else blend, (x + middle[0], y + middle[1]),
                    smooth=command[6])

    @staticmethod
    def write(canvas, assets, x, y, p):
        """The zoom changes the font size; stretch and rotation turn the text around its place."""
        size, style = math.floor(24 * p.zoom), str(p.kind["style"])
        text = str(p.kind["text"])
        if size <= 0 or not text:
            return
        mask, width = lettering(assets, text, str(p.kind["font"]), style, min(192, size))
        left, top = x, y
        if "c" in style:
            left, top = x - width // 2, y - 8
        elif "r" in style:
            left = x - width
        packed = (((math.floor(p.blue * 255) << 8) + math.floor(p.green * 255)) << 8) + math.floor(p.red * 255)
        color = tuple((packed >> shift & 255) / 255 for shift in (0, 8, 16))
        scale, mode = (p.stretchx, p.stretchy), p.mode or 1
        if p.kind["textshadow"]:
            offset, shade, strength = (1, 1), (*([0.0 if max(color[:2]) > 224 / 255 else 1.0] * 2), color[2]), p.alpha
            if p.kind["shadowoffset"] or p.kind["shadowcolor"]:
                offset = tuple(int(v) for v in numbers_in(p.kind["shadowoffset"] or "1,1", 2))
                *shade, strength = (v / 255 for v in color_in(p.kind["shadowcolor"] or "0,0,0"))
                strength *= p.alpha
            put(canvas, mask, left + offset[0] - EDGE, top + offset[1] - EDGE, p, mode, (x, y), scale, (*shade, strength))
        put(canvas, mask, left - EDGE, top - EDGE, p, mode, (x, y), scale, (*color, p.alpha))


EDGE = 4  # free pixels around a text, for letters that reach out of their place
letters = {}


def numbers_in(value, size):
    found = [float(v) for v in re.findall(r"-?\d+\.?\d*|-?\.\d+", value)] if isinstance(value, str) else list(value)
    return (found + [0.0] * size)[:size]


def color_in(value):
    if isinstance(value, str) and re.fullmatch(r"\s*[A-Za-z]+\s*", value):
        try:
            return (*ImageColor.getrgb(value.strip()), 255)
        except ValueError:
            return 0, 0, 0, 255
    parts = numbers_in(value, len(re.findall(r"[\d.]+", value)) if isinstance(value, str) else len(value))
    return (*parts[:3], parts[3] if len(parts) > 3 else 255) if len(parts) >= 3 else (0, 0, 0, 255)


def font_file(assets, family, style):
    """The client's search: the Windows fonts, then the game files, then the plain style, and Arial at last."""
    ending = ("b" if "b" in style else "") + ("i" if "i" in style else "")
    ending = "bd" if ending == "b" else ending
    family = family.strip() or "Tempus Sans ITC"
    for name in (family, "arial"):
        low = name.lower()
        base = next((f for start, f in (("tempus", "tempsitc"), ("trebuc", "trebuc"), ("courier", "cour")) if low.startswith(start)), low)
        for tail in (ending, "it" if ending == "i" else ending, ""):
            path = Path("C:/Windows/Fonts") / f"{base}{tail}.ttf"
            found = str(path) if path.is_file() else assets.find(f"{base}{tail}.ttf")
            if found:
                return found
        note(f"the font {name} was not found on this computer; " + ("Arial is used, as the client does" if name != "arial" else ""))
    return None


def lettering(assets, text, family, style, size):
    """A white picture of one line of text with EDGE free pixels around it, and the width that the client measures."""
    key = (text, family, style, size)
    if key not in letters:
        path = font_file(assets, family, style)
        # The client asks for the size in points of 1/72 at 64 units: 24 gives letters of 21.33 pixels.
        font = ImageFont.truetype(path, size * 64 / 72, layout_engine=ImageFont.Layout.BASIC) if path else ImageFont.load_default(size)
        ascent, descent = font.getmetrics()
        steps, pen = [], 0
        for letter in text:
            if letter >= " ":
                steps.append((pen, letter))
                pen += math.ceil(font.getlength(letter) - 1e-6)
        mask = Image.new("L", (max(1, pen) + 2 * EDGE, ascent + descent + 2 * EDGE))
        brush = ImageDraw.Draw(mask)
        for at, letter in steps:
            brush.text((EDGE + at, EDGE + ascent), letter, 255, font, "ls")
        for sign, y in (("u", ascent + 2), ("s", ascent - size / 4)):
            if sign in style:
                brush.line((EDGE, EDGE + round(y), EDGE + pen, EDGE + round(y)), 255)
        picture = Image.new("RGBA", mask.size, (255, 255, 255, 0))
        picture.putalpha(mask)
        letters[key] = (picture, pen)
    return letters[key]


def moment(frames, ms):
    """The picture of an animated image at this time."""
    if len(frames) > 1:
        ms %= sum(frame[1] for frame in frames) or 1
        for picture, length in frames:
            ms -= length
            if ms < 0:
                return picture
    return frames[0][0]


def put(canvas, image, x, y, p, mode, pivot=None, scale=None, tint=None, smooth=True):
    """The picture turns and grows around the pivot, or its own centre, counterclockwise. It turns first and is stretched
    afterwards, so a turned picture with stretchx becomes a wide diamond."""
    red, green, blue, strength = tint or (p.red, p.green, p.blue, p.alpha)
    scale_x, scale_y = scale or (p.stretchx * p.zoom, p.stretchy * p.zoom)
    if strength <= 0 or scale_x == 0 or scale_y == 0:
        return
    center_x, center_y = image.width / 2, image.height / 2
    if scale_x != 1 or scale_y != 1 or p.rotation:
        cos, sin = math.cos(p.rotation), math.sin(p.rotation)
        width = abs(scale_x) * (abs(image.width * cos) + abs(image.height * sin))
        height = abs(scale_y) * (abs(image.width * sin) + abs(image.height * cos))
        size = (max(1, math.ceil(width)), max(1, math.ceil(height)))
        if max(size) > 4096:
            return note("a particle larger than 4096 pixels is not drawn")
        half_x, half_y = size[0] / 2, size[1] / 2
        if pivot:
            off_x, off_y = x + center_x - pivot[0], y + center_y - pivot[1]
            x = pivot[0] + (cos * off_x + sin * off_y) * scale_x - center_x
            y = pivot[1] + (cos * off_y - sin * off_x) * scale_y - center_y
        a, b = cos / scale_x, -sin / scale_y
        d, e = sin / scale_x, cos / scale_y
        x, y = round(x + center_x - half_x), round(y + center_y - half_y)
        image = image.transform(size, Image.Transform.AFFINE,
                                (a, b, center_x - a * half_x - b * half_y, d, e, center_y - d * half_x - e * half_y),
                                Image.Resampling.BILINEAR if smooth else Image.Resampling.NEAREST)
    left, top = max(0, x), max(0, y)
    right, bottom = min(canvas.shape[1], x + image.width), min(canvas.shape[0], y + image.height)
    if left >= right or top >= bottom:
        return
    piece = numpy.asarray(image, dtype=numpy.float32)[top - y:bottom - y, left - x:right - x] / 255
    color = piece[..., :3] * numpy.array([min(1, red), min(1, green), min(1, blue)], dtype=numpy.float32)
    alpha = piece[..., 3:] * min(1, strength)
    under = canvas[top:bottom, left:right]
    if mode == 0:
        under += color * alpha
    elif mode == 2:
        under *= 1 - color * alpha
    elif mode == 3:
        under[:] = color * (alpha > 0) + under * (1 - alpha)
    else:
        under[:] = color * alpha + under * (1 - alpha)
    numpy.clip(under, 0, 1, out=under)


# ---------------------------------------------------------------- GS2


def literal(value):
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, str):
        return json.dumps(value)
    if isinstance(value, (list, tuple)):
        return "{" + ", ".join(map(literal, value)) + "}"
    return f"{value:.4f}".rstrip("0").rstrip(".") or "0"


def script(spec, index=200):
    parts = [(part.get("index", index + i), part) for i, part in enumerate(spec.get("emitters", [spec]))]
    return "\n".join([emitter_script(part, i) for i, part in parts] + burst_script(parts))


def burst_script(parts):
    """The moments of "bursts", after all emitters are set up."""
    moments = {}
    for index, part in parts:
        for moment in part.get("bursts", []):
            moments.setdefault(moment, []).append(index)
    times = sorted(moments)
    if not times:
        return []

    def emit(moment, pad=""):
        return [f"{pad}with (findimg({index})) emitter.emit();" for index in moments[moment]]

    rows, gaps = [], [round(b - a, 3) for a, b in zip(times, times[1:])]
    if times[0] > 0:
        rows.append(f"sleep({times[0]:g});")
    if len(times) > 3 and max(gaps) - min(gaps) < 0.002 and len({tuple(moments[t]) for t in times}) == 1:
        rows += [f"for (temp.i = 0; temp.i < {len(times)}; temp.i++) {{", *emit(times[0], "  "), f"  sleep({gaps[0]:g});", "}"]
    else:
        for number, moment in enumerate(times):
            rows += ([f"sleep({gaps[number - 1]:g});"] if number else []) + emit(moment)
    return ["\n".join(rows) + "\n"]


def emitter_script(spec, index):
    rows = [f"with (findimg({index})) {{"]
    rows += [f"  {k} = {literal(v)};" for k, v in spec.get("showimg", {}).items()]

    def emitter(part, name, pad):
        rows.append(f"{pad}with ({name}) {{")
        rows.extend(f"{pad}  {k} = {literal(v)};" for k, v in part.get("emitter", {}).items())
        kinds = part["particles"]
        if len(kinds) > 1:
            rows.append(f"{pad}  particleTypes = {len(kinds)};")
        for number, kind in enumerate(kinds):
            rows.append(f"{pad}  with ({f'particles[{number}]' if len(kinds) > 1 else 'particle'}) {{")
            rows.extend(f"{pad}    {k} = {literal(v)};" for k, v in kind.items())
            rows.append(f"{pad}  }}")
        for group, function in MODIFIERS.items():
            for row in part.get(group, []):
                call = f"{function}({', '.join(map(literal, row[:7]))})"
                if len(row) > 7:
                    rows.append(f"{pad}  with ({call}) {{")
                    rows.extend(f"{pad}    addmod({', '.join(map(literal, extra))});" for extra in row[7:])
                    rows.append(f"{pad}  }}")
                else:
                    rows.append(f"{pad}  {call};")
        if "dropemitter" in part:
            emitter(part["dropemitter"], "dropemitter", pad + "  ")
        rows.append(f"{pad}}}")

    emitter(spec, "emitter", "  ")
    if spec.get("warmup"):
        kinds = spec["particles"]
        types = [f"emitter.particles[{i}]" for i in range(len(kinds))] if len(kinds) > 1 else ["emitter.particle"]
        settings = {**EMITTER, **spec.get("emitter", {})}
        rows.append("  // An animation only shows in a particle that is used again, so let some die first.")
        rows.append("  emitter.emitautomatically = false;")
        rows.append(f"  emitter.nrofparticles = {int(spec['warmup'])};")
        rows += [f"  {name}.lifetime = 0.05;" for name in types]
        rows += ["  emitter.emit();", "  sleep(0.2);"]
        rows += [f"  {name}.lifetime = {literal(kind['lifetime'])};" for name, kind in zip(types, kinds)]
        rows.append(f"  emitter.nrofparticles = {literal(settings['nrofparticles'])};")
        rows.append(f"  emitter.emitautomatically = {literal(settings['emitautomatically'])};")
    return "\n".join([*rows, "}"]) + "\n"


def numbers(value):
    """Texts such as "pi/2" become numbers."""
    if isinstance(value, dict):
        return {k: numbers(v) for k, v in value.items()}
    if isinstance(value, list):
        return [numbers(v) for v in value]
    found = isinstance(value, str) and re.fullmatch(r"(-)?(?:(\d*\.?\d+)\*)?pi(?:/(\d*\.?\d+))?", value.replace(" ", ""))
    if found:
        return (-1 if found[1] else 1) * float(found[2] or 1) * math.pi / float(found[3] or 1)
    return value


PART = {"index", "at", "move", "showimg", "emitter", "particles", "bursts", "dropemitter", "warmup", *MODIFIERS}


def simulate(spec, assets, seconds=None, seed=1, background=None):
    """Runs a description, one emitter or several ("emitters"). Gives a picture for each tick, and the emitters."""
    parts = spec.get("emitters", [spec])
    unknown = set(spec) - {"title", "seconds", "size", "background", "emitters"} - (set() if "emitters" in spec else PART)
    unknown |= {word for part in parts if part is not spec for word in set(part) - PART}
    if unknown:
        raise ValueError("unknown words: " + ", ".join(sorted(unknown)))
    rng, sources = random.Random(seed), []
    width, height = spec.get("size", (12, 12))
    size = (round(width * 16), round(height * 16))
    for part in parts:
        if part.get("bursts"):
            part.setdefault("emitter", {}).setdefault("emitautomatically", False)
        place = [*part.get("at", (width / 2, height / 2)), 0][:3]
        sources.append((Emitter(part, rng, assets), place, part.get("move", (0, 0)),
                        [round(b / TICK) for b in part.get("bursts", [])]))
    ground = background or spec.get("background", "#4a5a3a")
    if isinstance(ground, Image.Image):
        back = ground.convert("RGB")
    elif ground.startswith("#"):
        back = Image.new("RGB", size, ImageColor.getrgb(ground))
    else:
        back = Image.new("RGB", size)
        with Image.open(assets.find(ground) or ground) as image:
            back.paste(image.convert("RGB"))
    render_animation.warnings.clear()
    base, images = numpy.asarray(back, dtype=numpy.float32) / 255, []
    for source, *_ in sources:
        source.begin(START)
    for tick in range(max(1, round((seconds or spec.get("seconds", 3)) / TICK))):
        canvas = base.copy()
        for source, (x, y, z), move, bursts in sources:
            at = (x + move[0] * tick * TICK, y + move[1] * tick * TICK, z)
            source.tick(at, START + tick * TICK, tick in bursts)
            source.draw(canvas, assets, at, (0, 0), tick * 50)
        images.append(Image.fromarray(numpy.rint(canvas * 255).astype(numpy.uint8), "RGB").convert("RGBA"))
    for text in render_animation.warnings:
        note(text)
    return images, [s[0] for s in sources]


def save(folder, title, spec, images, every_tick=False):
    clean(folder)
    folder.mkdir(parents=True, exist_ok=True)
    save_gif(folder / f"{title}.gif", images, [50] * len(images), True)
    picks = [images[round(i * (len(images) - 1) / 11)] for i in range(12)] if len(images) > 6 else images
    save_sheet(folder / "sheet.png", [picks[i:i + 6] for i in range(0, len(picks), 6)])
    files = [f"{title}.gif", "sheet.png", "emitter.gs2"]
    if every_tick:
        for number, image in enumerate(images):
            files.append(f"{number:03}.png")
            image.save(folder / files[-1])
    (folder / "emitter.gs2").write_text(script(spec), "utf-8")
    (folder / "manifest.json").write_text(json.dumps({"files": files, "notes": notes}, indent=1), "utf-8")


def main():
    cli = argparse.ArgumentParser(description="Simulate a particle emitter.", allow_abbrev=False)
    cli.add_argument("spec", help="the description, a .json file")
    cli.add_argument("--out", metavar="FOLDER", help="where to write (default: particles/<title>)")
    cli.add_argument("--seconds", type=float, help="how long (default: the description, or 3)")
    cli.add_argument("--seed", type=int, default=1, help="another number gives another random run")
    cli.add_argument("--background", help="a colour such as #305030, or a picture")
    cli.add_argument("--frames", action="store_true", help="also save every tick as a PNG")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    try:
        spec = numbers(json.loads(Path(args.spec).read_text("utf-8")))
        images, sources = simulate(spec, Assets([*args.root, *DEFAULT_ROOTS]), args.seconds, args.seed, args.background)
    except (ValueError, OSError) as error:
        sys.exit(str(error))
    except (KeyError, IndexError, TypeError) as error:
        sys.exit(f"the description is not complete: {type(error).__name__} {error}")
    title = spec.get("title", Path(args.spec).stem)
    folder = Path(args.out or Path("particles") / title)
    save(folder, title, spec, images, args.frames)
    print(f"{title}: {len(images)} ticks, {sum(s.emitted for s in sources)} particles, "
          f"at most {sum(s.most for s in sources)} at once -> {folder.resolve()}")
    for text in notes:
        print("note: " + text)


if __name__ == "__main__":
    main()

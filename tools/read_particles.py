# Reads the particle emitters of an animation, weapon or class script (GS2) and shows them, without the game.
# Usage:   python read_particles.py some_effect.apa
#          python read_particles.py some_effect --params Fire --player
# Manual:  docs/tools/particles.md. It runs the simple part of GS2: values, if, for, with, functions.
import argparse
import json
import math
import random
import re
import sys
from pathlib import Path

from PIL import Image, ImageColor

import render_particles
from render_animation import ANI_EXTS, DEFAULT_ROOTS, Assets, Painter, Player, bare, read_elements
from render_particles import EMITTER, FIELDS, MODIFIERS, PARTICLE, look_for, missing, save, simulate

MAX_STEPS = 200000
IMAGE_WORDS = set("x y z layer image zoom red green blue alpha mode rotation spin stretchx stretchy angle zangle speed "
                  "attachtoowner attachoffset partx party partw parth ani dir text font style polygon dimension visible "
                  "code playerlook textshadow shadowoffset shadowcolor uniqueparticle useowncenter rotationcenter".split())
# Each of these makes the image or particle show another kind of content; the last one that is set counts.
CONTENT = {"image": "image", "ani": "ani", "dir": "ani", "playerlook": "ani", "text": "text", "font": "text", "style": "text",
           "polygon": "polygon", "dimension": "polygon"}
PARTICLE_WORDS = IMAGE_WORDS | set(PARTICLE) | {"movementvector", "sound", "movex", "movey", "movez"}
EMITTER_WORDS = set(EMITTER) | set("continueafterdestroy checkbelowterrain cliptoscreen emitatterrainheight forceaboveterrain "
                                   "isfrozen noclipping showonground showontop switchyandzaxis particletypes "
                                   "currentparticlecount emittedparticles".split())
SILENT = {"continueafterdestroy", "checkbelowterrain", "emitatterrainheight", "forceaboveterrain", "cliptoscreen",
          "particletypes", "sound", "visible"}


class Unknown:
    """A value that only the game knows."""

    def __init__(self, text):
        self.text = text


class Thing:
    def __init__(self, kind, words=(), **parts):
        self.kind, self.words, self.values, self.show = kind, words, {}, "image"
        self.__dict__.update(parts)


def particle():
    return Thing("particle", PARTICLE_WORDS)


def emitter():
    return Thing("emitter", EMITTER_WORDS, kinds=[particle()], mods=[], bursts=[], drop=None)


class Stop(Exception):
    def __init__(self, kind, value=0):
        super().__init__(kind)
        self.kind, self.value = kind, value


# ---------------------------------------------------------------- reading GS2

TOKEN = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|(?P<number>0[xX][0-9a-fA-F]+|\d+\.?\d*|\.\d+)|(?P<text>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
|(?P<word>[A-Za-z_$][\w$]*)|(?P<sign>\+\+|--|[-+*/%^@|&=!<>]=|:=|&&|\|\||<<|>>|::|[-+*/%^@|&=!<>?:;,.(){}\[\]~#])""", re.S | re.X)
LEVELS = [["||"], ["&&"], ["==", "!=", "=", "in"], ["<", ">", "<=", ">="], ["@", "SPC", "TAB", "NL"], ["+", "-"], ["*", "/", "%"], ["^"]]


class Reader:
    def __init__(self, text):
        self.tokens, at = [], 0
        while at < len(text):
            found = TOKEN.match(text, at)
            if not found:
                raise ValueError(f"line {text.count(chr(10), 0, at) + 1}: cannot read {text[at:at + 20]!r}")
            if found.lastgroup:
                self.tokens.append((found.lastgroup, found.group(), text.count("\n", 0, at) + 1))
            at = found.end()
        self.at, self.functions, self.old = 0, {}, False

    def peek(self, ahead=0):
        place = self.at + ahead
        return self.tokens[place][1] if place < len(self.tokens) and self.tokens[place][0] != "text" else None

    def take(self, wanted=None):
        if self.at >= len(self.tokens):
            raise ValueError("the script ends too early, probably a } is missing")
        kind, text, line = self.tokens[self.at]
        if wanted and (text != wanted or kind == "text"):
            raise ValueError(f"line {line}: {wanted} expected, found {text[:20]}")
        self.at += 1
        return kind, text

    def accept(self, text):
        if self.peek() == text:
            self.at += 1
            return True
        return False

    def program(self):
        rows = []
        while self.at < len(self.tokens):
            rows.append(self.statement())
        return ("block", rows)

    def statement(self):
        word = (self.peek() or "").lower()
        if word == ";":
            self.take()
            return ("block", [])
        if word == "{":
            self.take()
            rows = []
            while not self.accept("}"):
                rows.append(self.statement())
            return ("block", rows)
        if word == "public" and (self.peek(1) or "").lower() == "function":
            self.take()
            word = "function"
        if word == "function":
            self.take()
            name = self.take()[1]
            while self.accept("."):
                name = self.take()[1]
            self.take("(")
            names = []
            while not self.accept(")"):
                names.append(self.expression())
                self.accept(",")
            self.functions[name.lower()] = (names, self.statement())
            return ("block", [])
        if word == "if" or word == "elseif":
            self.take()
            self.take("(")
            test = self.expression()
            self.take(")")
            yes, no = self.statement(), None
            if (self.peek() or "").lower() == "else":
                self.take()
                no = self.statement()
            elif (self.peek() or "").lower() == "elseif":
                no = self.statement()
            return ("if", test, yes, no)
        if word in ("while", "with"):
            self.take()
            self.take("(")
            test = self.expression()
            self.take(")")
            return (word, test, self.statement())
        if word == "for":
            self.take()
            self.take("(")
            first = None if self.peek() == ";" else self.expression()
            if self.accept(":"):
                items = self.expression()
                self.take(")")
                return ("each", first, items, self.statement())
            self.take(";")
            test = None if self.peek() == ";" else self.expression()
            self.take(";")
            step = None if self.peek() == ")" else self.expression()
            self.take(")")
            return ("for", first, test, step, self.statement())
        if word == "switch":
            self.take()
            self.take("(")
            value = self.expression()
            self.take(")")
            self.take("{")
            rows = []
            while not self.accept("}"):
                key = (self.peek() or "").lower()
                if key in ("case", "default"):
                    self.take()
                    rows.append(("case", self.expression() if key == "case" else None))
                    self.take(":")
                else:
                    rows.append(self.statement())
            return ("switch", value, rows)
        if word in ("return", "break", "continue"):
            self.take()
            value = None if self.peek() == ";" else self.expression()
            self.accept(";")
            return (word, value)
        if word in ("const", "enum"):
            self.take()
        if self.at + 1 < len(self.tokens) and self.tokens[self.at][0] == "word" and (
                self.tokens[self.at + 1][0] != "sign" and word not in ("new", "spc")
                and self.tokens[self.at + 1][1].lower() not in ("with", "if", "for", "while", "function", "return")):
            self.take()  # an old command without brackets: setarray this.a,4;
            self.old = True
            return ("do", ("call", ("name", word), self.arguments(";")))
        value = self.expression()
        if not self.accept(";") and self.peek() not in ("}", None):
            self.take(";")
        return ("do", value)

    def expression(self):
        left = self.ternary()
        if self.peek() in ("=", ":=", "+=", "-=", "*=", "/=", "%=", "^=", "@="):
            sign = self.take()[1]
            return ("set", left, sign[0] if sign not in ("=", ":=") else "", self.expression())
        return left

    def ternary(self):
        test = self.binary(0)
        if self.accept("?"):
            yes = self.ternary()
            self.take(":")
            return ("choose", test, yes, self.ternary())
        return test

    def binary(self, level):
        if level == len(LEVELS):
            return self.unary()
        left = self.binary(level + 1)
        while self.peek() in LEVELS[level] and self.peek() != "=":
            sign = self.take()[1]
            if sign == "in" and self.accept("|"):
                low = self.binary(level + 1)
                self.take(",")
                high = self.binary(level + 1)
                self.take("|")
                left = ("within", left, low, high)
            else:
                left = ("two", sign, left, self.binary(level + 1))
        return left

    def unary(self):
        if self.peek() in ("-", "!", "+", "@", "~"):
            sign = self.take()[1]
            return ("one", sign, self.unary())
        if self.peek() in ("++", "--"):
            sign = self.take()[1]
            return ("set", self.unary(), sign[0], ("value", 1))
        return self.postfix()

    def arguments(self, end):
        rows = []
        while not self.accept(end):
            if self.accept(","):
                continue
            rows.append(self.expression())
        return rows

    def postfix(self):
        kind, text = self.take()
        if kind == "number":
            value = ("value", float(int(text, 16)) if text[:2].lower() == "0x" else float(text))
        elif kind == "text":
            value = ("value", re.sub(r"\\(.)", lambda m: {"n": "\n", "t": "\t"}.get(m[1], m[1]), text[1:-1]))
        elif text == "(":
            value = self.expression()
            self.take(")")
        elif text == "{":
            value = ("array", self.arguments("}"))
        elif text.lower() == "new" and kind == "word":
            if self.accept("["):
                self.arguments("]")
            else:
                self.take()
                if self.accept("("):
                    self.arguments(")")
                if self.accept("{"):
                    self.at -= 1
                    self.statement()
            return ("value", Unknown("new object"))
        elif kind == "word":
            value = ("name", text.lower())
        else:
            raise ValueError(f"line {self.tokens[self.at - 1][2]}: cannot read {text!r}")
        while True:
            if self.accept("."):
                if self.accept("("):
                    value = ("item", value, self.expression())
                    self.take(")")
                else:
                    value = ("member", value, self.take()[1].lower())
            elif self.accept("["):
                key = self.arguments("]")
                value = ("item", value, key[0] if key else ("value", 0.0))
            elif self.accept("("):
                value = ("call", value, self.arguments(")"))
            elif self.peek() in ("++", "--"):
                value = ("set", value, self.take()[1][0], ("value", 1.0))
            else:
                return value


# ---------------------------------------------------------------- running it


def number(value):
    if isinstance(value, (bool, int, float)):
        return float(value)
    if isinstance(value, str):
        found = re.match(r"\s*-?(\d+\.?\d*|\.\d+)", value)
        return float(found.group()) if found else 0.0
    return float(len(value)) if isinstance(value, list) else 0.0


def text(value):
    if isinstance(value, bool):
        return str(int(value))
    if isinstance(value, float):
        return f"{value:.6f}".rstrip("0").rstrip(".") or "0"
    return ",".join(map(text, value)) if isinstance(value, list) else str(value)


class Machine:
    def __init__(self, owner, settings, params, seed=1):
        self.owner, self.random = owner, random.Random(seed)
        self.images, self.withs, self.notes, self.time, self.steps, self.depth = {}, [], [], 0.0, 0, 0
        self.timer = None
        self.functions, self.vars = {}, {"this": {}, "temp": {}, "": {}}
        self.settings = {k.lower(): v for k, v in settings.items()}
        for name in ("created", "playerenters", "particleeffectsenabled", "true"):
            self.vars[""][name] = 1.0
        for name in ("timeout", "playertouchsme", "playerleaves", "washit", "playerchats", "keypressed"):
            self.vars[""][name] = 0.0
        self.vars[""].update({"pi": math.pi, "false": 0.0, "null": 0.0, "aniparams": ",".join(params),
                              "params": [self.parse(p) for p in params]})

    @staticmethod
    def parse(value):
        return float(value) if re.fullmatch(r"-?(\d+\.?\d*|\.\d+)", value) else value

    def note(self, message):
        if message not in self.notes:
            self.notes.append(message)

    # names

    def spot(self, name):
        """The object of a with that has this word, from the inside out."""
        for thing in reversed(self.withs):
            if isinstance(thing, Thing) and (name in thing.words or name in thing.values
                                             or thing.kind == "emitter" and name in ("particle", "particles", "dropemitter",
                                                                                     "dropwateremitter")
                                             or thing.kind == "image" and name in ("emitter", "particle")):
                return thing
        return None

    def look(self, name):
        if name in self.settings:
            return self.settings[name]
        thing = self.spot(name)
        if thing:
            return self.member(thing, name)
        for scope in ("temp", "", "this"):
            if name in self.vars[scope]:
                return self.vars[scope][name]
        if name in ("x", "y", "z"):
            return self.owner["xyz".index(name)]
        if name in ("this", "thiso", "temp", "player", "playero", "level", "client", "clientr", "server", "serverr"):
            return Thing("scope", scope=name)
        if name in ("dir", "playerdir"):
            return 2.0
        if name.startswith("player") and name[6:] in ("x", "y", "z"):
            return self.owner["xyz".index(name[6:])]
        return Unknown(name)

    def member(self, thing, name):
        if isinstance(thing, Thing):
            if thing.kind == "scope":
                full = f"{thing.scope}.{name}"
                if full in self.settings:
                    return self.settings[full]
                values = self.vars["temp" if thing.scope == "temp" else "this" if thing.scope in ("this", "thiso") else ""]
                if thing.scope in ("this", "thiso", "temp") and name in values:
                    return values[name]
                if thing.scope != "temp" and name == "dir":
                    return 2.0
                if thing.scope != "temp" and name in ("x", "y", "z"):
                    return self.owner["xyz".index(name)]
                return Unknown(full)
            if thing.kind == "image":
                if name == "emitter":
                    thing.emitter = thing.emitter or emitter()
                    return thing.emitter
                if name in ("x", "y", "z") and name not in thing.values:
                    return self.owner["xyz".index(name)]
            if thing.kind == "emitter":
                if name == "particle":
                    return thing.kinds[0]
                if name in ("particles", "particletypes"):
                    return thing.kinds if name == "particles" else float(len(thing.kinds))
                if name in ("dropemitter", "dropwateremitter"):
                    if name == "dropwateremitter":
                        self.note("dropwateremitter is not shown")
                        return emitter()
                    thing.drop = thing.drop or emitter()
                    return thing.drop
            if name in thing.values:
                return thing.values[name]
            base = PARTICLE if thing.kind == "particle" else EMITTER if thing.kind == "emitter" else {}
            return base.get(name) if base.get(name) is not None else 0.0
        return thing if isinstance(thing, Unknown) else Unknown(name)

    def assign(self, target, value):
        kind = target[0]
        if kind == "name":
            name, thing = target[1], self.spot(target[1])
            if thing:
                return self.give(thing, name, value)
            if any(isinstance(w, Thing) for w in self.withs) and name in ("attachtoowner", "attachoffset", "attachposition"):
                self.note(f"{name} is written inside the wrong with; here it does nothing")
            self.vars["temp" if name in self.vars["temp"] else ""][name] = value
        elif kind == "member":
            thing = self.value(target[1])
            if isinstance(thing, Thing) and thing.kind == "scope":
                self.vars["temp" if thing.scope == "temp" else "this" if thing.scope in ("this", "thiso") else ""][target[2]] = value
            elif isinstance(thing, Thing):
                self.give(thing, target[2], value)
        elif kind == "item":
            items, index = self.value(target[1]), self.value(target[2])
            if isinstance(items, Unknown) and not isinstance(index, Unknown):
                items = []
                self.assign(target[1], items)
            if isinstance(items, list) and not isinstance(index, (Unknown, Thing)) and 0 <= int(number(index)) < 5000:
                items.extend([0.0] * (int(number(index)) + 1 - len(items)))
                items[int(number(index))] = value

    def give(self, thing, name, value):
        if isinstance(value, Unknown):
            return self.note(f"{name} keeps its default: {value.text} is only known in the game (--set {value.text}=...)")
        if thing.kind == "emitter" and name == "particletypes":
            count = min(100, max(1, int(number(value))))
            del thing.kinds[count:]
            thing.kinds.extend(particle() for _ in range(count - len(thing.kinds)))
        elif thing.kind == "image" and name == "attachtoowner":
            on = bool(number(value))
            if on and "x" in thing.values and "y" in thing.values and "attachoffset" not in thing.values:
                thing.values["attachoffset"] = [number(self.member(thing, a)) - self.owner[i] for i, a in enumerate("xyz")]
            thing.values[name] = on
        elif name in thing.words:
            if name in CONTENT and not (name == "image" and (thing.show == "polygon" or text(value).startswith("@"))):
                thing.show = CONTENT[name]
            thing.values[name] = value
            if self.time and thing.kind != "image" and name != "emitautomatically":
                self.note(f"{name} is changed after a sleep; the picture uses the last value from the start")
        elif thing.kind in ("emitter", "particle"):
            self.note(f"{thing.kind}.{name} does not exist in the client and does nothing")
        else:
            thing.values[name] = value

    # expressions

    def value(self, node):
        self.steps += 1
        if self.steps > MAX_STEPS:
            raise ValueError("the script runs too long for this tool")
        return getattr(self, "on_" + node[0])(*node[1:])

    def on_value(self, value):
        return value

    def on_name(self, name):
        return self.look(name)

    def on_array(self, items):
        return [self.value(i) for i in items]

    def on_member(self, node, name):
        thing = self.value(node)
        if isinstance(thing, Thing) and thing.kind in ("image", "particle", "emitter", "scope"):
            return self.member(thing, name)
        return Unknown(name)

    def on_item(self, node, key):
        items, key = self.value(node), self.value(key)
        if isinstance(key, Unknown) or isinstance(items, (Unknown, Thing)):
            return key if isinstance(key, Unknown) else items if isinstance(items, Unknown) else Unknown("array")
        if not isinstance(items, list):
            return items if number(key) == 0 else 0.0
        index = int(number(key))
        return items[index] if 0 <= index < len(items) else 0.0

    def on_set(self, target, sign, node):
        value = self.value(node)
        if sign:
            value = self.join(sign, self.value(target), value)
        self.assign(target, value)
        return value

    def on_one(self, sign, node):
        value = self.value(node)
        if isinstance(value, Unknown):
            return value
        if sign == "@":
            return text(value)
        return float(not self.true(value)) if sign == "!" else -number(value) if sign == "-" else number(value)

    def on_two(self, sign, left, right):
        a = self.value(left)
        if sign in ("&&", "||"):
            if not isinstance(a, Unknown) and self.true(a) == (sign == "||"):
                return float(sign == "||")
            b = self.value(right)
            if isinstance(b, Unknown):
                return b
            return a if isinstance(a, Unknown) and self.true(b) == (sign == "&&") else float(self.true(b))
        return self.join(sign, a, self.value(right))

    def on_choose(self, test, yes, no):
        return self.value(yes if self.sure(self.value(test)) else no)

    def on_within(self, node, low, high):
        value, low, high = self.value(node), self.value(low), self.value(high)
        return value if isinstance(value, Unknown) else float(number(low) <= number(value) <= number(high))

    def join(self, sign, a, b):
        if sign in ("==", "!=") and (isinstance(a, Thing) or isinstance(b, Thing)):
            return float((a is b) == (sign == "=="))  # also a comparison with null
        for value in (a, b):
            if isinstance(value, Unknown):
                return value
        if sign in ("@", "SPC", "TAB", "NL"):
            return text(a) + {"SPC": " ", "TAB": "\t", "NL": "\n"}.get(sign, "") + text(b)
        if sign == "in":
            return float(any(text(a) == text(i) for i in b) if isinstance(b, list) else 0)
        if sign in ("==", "!="):
            strings = isinstance(a, str) and isinstance(b, str)
            same = a.lower() == b.lower() if strings else text(a) == text(b) or (
                not (isinstance(a, str) or isinstance(b, str)) and abs(number(a) - number(b)) < 1e-9)
            return float(same == (sign == "=="))
        a, b = number(a), number(b)
        if sign in ("/", "%") and b == 0:
            return 0.0
        if sign == "^":
            try:
                return float(a ** b)
            except (OverflowError, ZeroDivisionError, TypeError):
                return 0.0
        return float({"+": lambda: a + b, "-": lambda: a - b, "*": lambda: a * b, "/": lambda: a / b, "%": lambda: a % b,
                      "<": lambda: a < b, ">": lambda: a > b, "<=": lambda: a <= b, ">=": lambda: a >= b}[sign]())

    @staticmethod
    def true(value):
        if isinstance(value, str):
            return number(value) != 0 or value.lower() not in ("", "0", "false") and not re.match(r"\s*-?[\d.]", value)
        return True if isinstance(value, Thing) else number(value) != 0

    def sure(self, value):
        if isinstance(value, Unknown):
            self.note(f"a condition with {value.text} counts as false"
                      + (f" (--set {value.text}=1 changes it)" if re.fullmatch(r"[\w.]+", value.text) else ""))
            return False
        return self.true(value)

    # functions

    def on_call(self, node, arguments):
        if node == ("name", "setarray") and len(arguments) == 2:
            size = self.value(arguments[1])
            self.assign(arguments[0], [0.0] * (0 if isinstance(size, Unknown) else min(5000, max(0, int(number(size))))))
            return 0.0
        if node[0] == "member":
            return self.method(self.value(node[1]), node[2], arguments)
        if node[0] != "name":
            return Unknown("call")
        name = node[1]
        for thing in reversed(self.withs):
            if isinstance(thing, Thing) and self.has_method(thing, name):
                return self.method(thing, name, arguments)
        if name in self.functions:
            return self.run(name, [self.value(a) for a in arguments])
        values = [self.value(a) for a in arguments]
        return self.builtin(name, values)

    def has_method(self, thing, name):
        return (thing.kind == "emitter" and (name in MODIFIERS.values() or name in ("emit", "removemodifiers", "removeparticles"))
                or thing.kind == "modifier" and name == "addmod")

    def method(self, thing, name, arguments):
        values = [self.value(a) for a in arguments]
        if isinstance(thing, Thing) and thing.kind == "scope":
            return self.run(name, values) if name in self.functions else self.builtin(name, values)
        if isinstance(thing, Thing) and thing.kind == "emitter":
            if name in MODIFIERS.values():
                group = next(k for k, v in MODIFIERS.items() if v == name)
                modifier = Thing("modifier", rows=[group, *(values + [0.0] * 7)[:3]], changes=[(values + [0.0] * 7)[3:7]])
                thing.mods.append(modifier)
                return modifier
            if name == "emit":
                thing.bursts.append(self.time)
            elif name == "removemodifiers":
                thing.mods.clear()
            elif name not in ("removeparticles", "destroy"):
                self.note(f"emitter.{name}() is not shown")
            return 0.0
        if isinstance(thing, Thing) and thing.kind == "modifier" and name == "addmod":
            thing.changes.append((values + [0.0] * 4)[:4])
            return 0.0
        if isinstance(thing, (str, list)):
            if name == "size":
                return float(len(thing)) if isinstance(thing, list) else 1.0
            if name == "length":
                return float(len(text(thing)))
            if name == "tokenize":
                cut = text(values[0]) if values else " "
                return [self.parse(t) for t in re.split("[" + re.escape(cut + " ") + "]+", text(thing)) if t]
            if name in ("starts", "ends", "pos") and values:
                return {"starts": lambda: float(text(thing).startswith(text(values[0]))),
                        "ends": lambda: float(text(thing).endswith(text(values[0]))),
                        "pos": lambda: float(text(thing).find(text(values[0])))}[name]()
            if name == "add" and isinstance(thing, list) and values:
                thing.append(values[0])
                return 0.0
        return thing if isinstance(thing, Unknown) else Unknown(name + "()")

    def builtin(self, name, values):
        if name in ("findimg", "showimg", "showani", "showtext", "showpoly"):
            if not values or isinstance(values[0], Unknown):
                self.note(f"{name} with an unknown number: 200 is used")
                values = [200.0, *values[1:]]
            index = int(number(values[0]))
            image = self.images.setdefault(index, Thing("image", IMAGE_WORDS, emitter=None))
            if name == "showimg":
                for word, value in zip(("image", "x", "y"), values[1:]):
                    if not isinstance(value, Unknown):
                        image.values[word] = value
            return image
        if name in ("hideimg", "hideimgs"):
            if values and not isinstance(values[0], Unknown) and not self.time:
                last = values[1] if name == "hideimgs" and len(values) > 1 and not isinstance(values[1], Unknown) else values[0]
                for index in range(int(number(values[0])), min(int(number(last)), int(number(values[0])) + 5000) + 1):
                    self.images.pop(index, None)
            return 0.0
        if name in ("sleep", "waitfor", "scheduleevent"):
            if name == "sleep" and values and not isinstance(values[0], Unknown):
                self.time += max(0.0, number(values[0]))
            return 0.0
        if name == "settimer":
            self.timer = None if isinstance(values[0] if values else 0.0, Unknown) else max(0.05, number(values[0]) if values else 0)
            return 0.0
        if name in ("findplayer", "findnearestplayer"):
            self.note(f"{name}() is the player at the place of the effect here")
            return Thing("scope", scope="player")
        for value in values:
            if isinstance(value, Unknown):
                return value
        numbers = [number(v) for v in values] + [0.0, 0.0]
        simple = {"degtorad": lambda a, b: math.radians(a), "radtodeg": lambda a, b: math.degrees(a), "sin": lambda a, b: math.sin(a),
                  "cos": lambda a, b: math.cos(a), "tan": lambda a, b: math.tan(a), "arctan": lambda a, b: math.atan(a),
                  "abs": lambda a, b: abs(a), "int": lambda a, b: float(int(a)), "min": lambda a, b: min(a, b),
                  "max": lambda a, b: max(a, b), "sqrt": lambda a, b: math.sqrt(abs(a)), "float": lambda a, b: a,
                  "vecx": lambda a, b: (0.0, -1.0, 0.0, 1.0)[int(a) % 4], "vecy": lambda a, b: (-1.0, 0.0, 1.0, 0.0)[int(a) % 4],
                  "getangle": lambda a, b: math.atan2(-b, a) % (2 * math.pi)}
        if name in simple:
            return simple[name](*numbers[:2])
        if name == "random":
            self.note("random() in the script has one value here; --seed gives another")
            return self.random.uniform(numbers[0], numbers[1])
        return Unknown(name + "()")

    def run(self, name, values=()):
        names, body = self.functions[name]
        self.depth += 1
        if self.depth > 40:
            raise ValueError("a function calls itself without an end")
        outer, self.vars["temp"] = self.vars["temp"], {}
        withs, self.withs = self.withs, []
        for node, value in zip(names, [*values, *[0.0] * len(names)]):
            self.vars["temp"][node[-1] if isinstance(node[-1], str) else "?"] = value
        try:
            self.do(body)
        except Stop as stop:
            return stop.value
        finally:
            self.vars["temp"], self.withs = outer, withs
            self.depth -= 1
        return 0.0

    # statements

    def do(self, node):
        kind = node[0]
        if kind == "block":
            for row in node[1]:
                self.do(row)
        elif kind == "do":
            self.value(node[1])
        elif kind == "if":
            if self.sure(self.value(node[1])):
                self.do(node[2])
            elif node[3]:
                self.do(node[3])
        elif kind == "with":
            thing = self.value(node[1])
            if isinstance(thing, Unknown):
                self.note(f"with ({thing.text}) is left out")
                return
            self.withs.append(thing)
            try:
                self.do(node[2])
            finally:
                self.withs.pop()
        elif kind in ("for", "while"):
            first, test, step, body = node[1:] if kind == "for" else (None, node[1], None, node[2])
            if first:
                self.value(first)
            while test is None or self.sure(self.value(test)):
                before = self.time
                if self.round(body):
                    break
                if step:
                    self.value(step)
                if self.time > 60 and self.time > before:
                    self.note("a loop with sleep was stopped after 60 seconds")
                    break
        elif kind == "each":
            items = self.value(node[2])
            for item in list(items) if isinstance(items, list) else []:
                self.assign(node[1], item)
                if self.round(node[3]):
                    break
        elif kind == "switch":
            value, running = self.value(node[1]), False
            matches = any(r[0] == "case" and r[1] and self.sure(self.join("==", value, self.value(r[1]))) for r in node[2])
            try:
                for row in node[2]:
                    if row[0] == "case":
                        running = running or (row[1] is None and not matches) or (
                            row[1] is not None and self.sure(self.join("==", value, self.value(row[1]))))
                    elif running:
                        self.do(row)
            except Stop as stop:
                if stop.kind != "break":
                    raise
        elif kind in ("return", "break", "continue"):
            raise Stop(kind, self.value(node[1]) if node[1] else 0.0)

    def round(self, body):
        try:
            self.do(body)
        except Stop as stop:
            if stop.kind == "return":
                raise
            return stop.kind == "break"
        return False


# ---------------------------------------------------------------- from the script to a description


def client_script(path):
    """The part of a file that runs on the client."""
    code = Path(path).read_bytes().decode("utf-8", "replace").replace("\r\n", "\n")
    parts = re.findall(r"^SCRIPT[ \t]*\n(.*?)(?:^SCRIPTEND|\Z)", code, re.S | re.M)
    if parts:
        # Some files have the line SCRIPT twice; the script is what follows the last one.
        code = "\n".join(re.split(r"^SCRIPT[ \t]*$", part, flags=re.M)[-1] for part in parts)
    elif Path(path).suffix.lower() in ANI_EXTS:
        blocks = [e.block for e in read_elements(code, "APXANI") if e.name == "script"] if code.startswith("APXANI ") else []
        if not blocks:
            return ""
        code = "\n".join(blocks[-1])
    if re.search(r"^\s*//#\s*CLIENTSIDE", code, re.M | re.I):
        code = re.split(r"^\s*//#\s*CLIENTSIDE[^\n]*", code, maxsplit=1, flags=re.M | re.I)[1]
    return code


def execute(code, owner, settings, params, calls, seed, seconds=3):
    if len(code) > 400000:
        raise ValueError("the script is too long for this tool; copy the part with the emitter to a file of its own")
    reader = Reader(code)
    program = reader.program()
    machine = Machine(owner, settings, params, seed)
    machine.functions = reader.functions
    if reader.old:
        machine.note("the script has old commands without brackets; they are read as function calls")

    def attempt(action):
        try:
            action()
        except Stop:
            pass

    attempt(lambda: machine.do(program))
    # As in the game, onCreated has run before anything else happens.
    if calls and "oncreated" in machine.functions and not any(c.lower().startswith("oncreated") for c in calls):
        attempt(lambda: machine.run("oncreated"))
    for call in calls:
        name, _, values = call.partition("(")
        if name.lower() not in machine.functions:
            raise ValueError(f"the script has no function {name}; it has " + ", ".join(sorted(machine.functions)))
        machine.run(name.lower(), [machine.parse(v.strip().strip('"')) for v in values.rstrip(")").split(",") if v.strip()])
    if not calls:
        # The usual start of an effect. If both events build it, once is enough for the picture.
        for name in ("oncreated", "onplayerenters", "onplayerlogin"):
            if name in machine.functions and not any(i.emitter for i in machine.images.values()):
                machine.run(name)
        if machine.timer:
            later(machine, program, seconds)
    return machine


def later(machine, program, seconds):
    """The timer of the script. Its first run counts; what it emits is repeated at each step."""
    if any(i.emitter for i in machine.images.values()):
        return machine.note("setTimer: what the script does later is not shown (--call onTimeout runs it once)")
    step, machine.time = machine.timer, 0.0
    if "ontimeout" in machine.functions:
        machine.run("ontimeout")
    else:
        machine.vars[""].update(created=0.0, playerenters=0.0, timeout=1.0)
        try:
            machine.do(program)
        except Stop:
            pass
    found = [i.emitter for i in machine.images.values() if i.emitter]
    for source in found:
        if source.bursts:
            source.bursts = [step * k for k in range(1, int(min(seconds, 60) / step) + 1)]
    if found:
        machine.note(f"the timer builds the emitter every {step:g} s; it is built once here"
                     + (". In the game its modifiers are added again each time" if any(s.mods for s in found) else ""))


def triple(value, size=3):
    if isinstance(value, str):
        value = [v for v in re.split(r"[,\s]+", value.strip("{} ")) if v]
    values = [number(v) for v in value] if isinstance(value, list) else [number(value)]
    return (values + [0.0] * size)[:size]


def neat(value):
    if isinstance(value, float):
        value = round(value, 6)
        return int(value) if value == int(value) else value
    return [neat(v) for v in value] if isinstance(value, list) else value


def describe(source, machine, where):
    """An emitter as a part of a description for render_particles.py. None when it cannot be shown."""
    note, part, settings = lambda t: machine.note(f"{where}: {t}"), {}, {}
    for name, value in source.values.items():
        if name in ("emissionoffset", "clippingbox"):
            settings[name] = neat(triple(value, 3 if name == "emissionoffset" else 6))
        elif name in EMITTER:
            settings[name] = bool(number(value)) if isinstance(EMITTER[name], bool) else neat(number(value))
        elif name == "noclipping" and number(value):
            settings["clippingbox"] = [-9999, -9999, -9999, 9999, 9999, 9999]
        elif name not in SILENT and number(value):
            note(f"{name} is not shown")
    kinds = []
    for thing in source.kinds:
        kind = {}
        for name, value in thing.values.items():
            if name in ("textshadow", "shadowoffset", "shadowcolor") and thing.show == "text":
                kind[name] = bool(number(value)) if name == "textshadow" else text(value)
            elif name in CONTENT or name.startswith(("textshadow", "shadow")):
                if CONTENT.get(name) == thing.show and name in PARTICLE:
                    kind[name] = (int(number(value)) % 4 if name == "dir" else bool(number(value)) if name == "playerlook"
                                  else text(value))
            elif name in ("partx", "party", "partw", "parth"):
                if thing.show == "image" and number(value) > 0:
                    kind[name] = int(number(value))
            elif name == "uniqueparticle":
                kind[name] = bool(number(value))
            elif name == "movementvector":
                x, y, z = triple(value)
                speed = math.sqrt(x * x + y * y + z * z)
                kind.update(speed=neat(speed), angle=neat(math.atan2(-y, x) % (2 * math.pi)),
                            zangle=neat(math.asin(z / speed) if speed else 0.0))
            elif name in PARTICLE:
                kind[name] = neat(number(value))
            elif name not in SILENT and (value if isinstance(value, (str, list)) else number(value)):
                note(f"particle.{name} is not shown")
        if not kind.get(thing.show):
            note({"polygon": "a particle that shows a polygon is left out",
                  "image": "a particle without an image is left out"}.get(thing.show, f"a particle with an empty {thing.show} is left out"))
        else:
            kinds.append(kind)
    if not kinds:
        return None
    part.update(emitter=settings, particles=kinds)
    for modifier in source.mods:
        group, kind, low, high = modifier.rows
        changes, bad = [], None
        for field, operation, first, last in modifier.changes:
            if any(isinstance(v, Unknown) for v in (field, operation, first, last)):
                bad = "a value is only known in the game"
            elif text(field).lower() not in FIELDS or text(operation).lower() not in ("replace", "add", "multiply"):
                bad = f"the client does not know {text(field)} {text(operation)}"
            else:
                changes.append([text(field).lower(), text(operation).lower(), neat(number(first)), neat(number(last))])
        if isinstance(kind, Unknown) or isinstance(low, Unknown) or isinstance(high, Unknown):
            changes, bad = [], "a value is only known in the game"
        elif text(kind).lower() not in ("once", "impulse", "range"):
            changes, bad = [], f"the client does not know the modifier {text(kind)}"
        if bad:
            note(f"a {group} modifier or a part of it does nothing here: {bad}")
        if changes:
            part.setdefault(group, []).append([text(kind).lower(), neat(number(low)), neat(number(high)), *changes[0], *changes[1:]])
    if source.drop:
        drop = describe(source.drop, machine, where + " dropemitter")
        if drop:
            part["dropemitter"] = {k: v for k, v in drop.items() if k != "bursts"}
    if source.bursts:
        part["bursts"] = neat(sorted(set(source.bursts)))
        settings.setdefault("emitautomatically", True)
    return part


def collect(machine, owner):
    parts = []
    for index, image in machine.images.items():
        if not image.emitter:
            continue
        where = f"image {index}"
        part = describe(image.emitter, machine, where)
        if not part:
            continue
        layer = number(image.values.get("layer", 1.0))
        if layer >= 4:
            machine.note(f"{where}: layer {layer:g} counts in screen pixels; it is left out")
            continue
        at = [number(image.values.get(a, owner[i])) for i, a in enumerate("xyz")]
        show = {k: neat(image.values[k]) for k in ("layer", "attachtoowner") if k in image.values}
        if image.values.get("attachtoowner"):
            offset = triple(image.values.get("attachoffset", "0,0,0"))
            at = [o + v for o, v in zip(owner, offset)]
            show["attachoffset"] = neat(offset)
        parts.append((layer, index, {"index": index, "at": neat(at), "showimg": show, **part}))
    return [p for _, _, p in sorted(parts, key=lambda p: p[:2])]


def scenery(size, color, owner, assets, with_player):
    back = Image.new("RGBA", (round(size[0] * 16), round(size[1] * 16)), (*ImageColor.getrgb(color)[:3], 255))
    animation = assets.animation("idle") if with_player else None
    if animation:
        painter = Painter(assets)
        player = Player(assets, look_for(animation), {})
        player.limit = 1
        commands = player.timeline(animation, 2, False)[0][3]
        box = painter.bounds(commands)
        if box:
            image = painter.paint(commands, box)
            back.paste(image, (round(owner[0] * 16) + box[0], round(owner[1] * 16) + box[1]), image)
    return back


def main():
    cli = argparse.ArgumentParser(description="Show the particle emitters of a GS2 script.", allow_abbrev=False)
    cli.add_argument("script", nargs="+", help="an animation, or a text file with a script: a path, or the name of an animation")
    cli.add_argument("--params", default="", help='the parameters of the animation, for example "Fire,2"')
    cli.add_argument("--set", action="append", default=[], metavar="NAME=VALUE", help="a value of the game, for example player.dir=2")
    cli.add_argument("--call", action="append", default=[], metavar="FUNCTION", help='run this function, for example "onHit(2)"')
    cli.add_argument("--player", action="store_true", help="draw a character at the position of the effect")
    cli.add_argument("--size", default="16,16", metavar="W,H", help="size of the picture in tiles")
    cli.add_argument("--seconds", type=float, default=3)
    cli.add_argument("--seed", type=int, default=1)
    cli.add_argument("--background", default="#4a5a3a", metavar="COLOUR")
    cli.add_argument("--out", metavar="FOLDER", help="where to write (default: particles)")
    cli.add_argument("--root", action="append", default=[], metavar="FOLDER", help="search this folder first")
    args = cli.parse_args()
    failed = False
    for target in args.script:
        try:
            assets = Assets([*args.root, *DEFAULT_ROOTS])
            path = target if Path(target).is_file() else assets.find(target) or next(filter(None, (assets.find(bare(target) + e) for e in ANI_EXTS)), None)
            if not path:
                raise ValueError("not found")
            if not args.root:
                assets.prefer(path)
            size = tuple(float(v) for v in args.size.split(","))
            owner = (size[0] / 2 - 1.5, size[1] / 2 - 1.5, 0.0)
            settings = {k: Machine.parse(v) for k, v in (s.split("=", 1) for s in args.set)}
            code = client_script(path)
            if "emitter" not in code.lower():
                raise ValueError("its client script has no emitter")
            machine = execute(code, owner, settings, [p for p in args.params.split(",") if p], args.call,
                              args.seed, args.seconds)
            parts = collect(machine, owner)
            for part in list(parts):
                lost = [missing(k, assets) for k in part["particles"] if missing(k, assets)]
                if lost:
                    machine.note(f"image {part['index']}: left out, not found: {', '.join(lost)}")
                    parts.remove(part)
            if not parts:
                usable = sorted(n for n, f in machine.functions.items() if "emitter" in str(f))
                raise ValueError("\n  ".join(["no emitter can be shown", *machine.notes,
                                              *(["functions with emitters, try --call: " + ", ".join(usable)] if usable else [])]))
            title = re.sub(r"[^\w-]+", "_", Path(path).stem.lower())
            spec = {"title": title, "seconds": args.seconds, "size": list(size), "emitters": parts}
            render_particles.notes.clear()
            images, sources = simulate(spec, assets, args.seconds, args.seed,
                                       scenery(size, args.background, owner, assets, args.player))
            folder = Path(args.out or "particles") / title
            render_particles.notes.extend(machine.notes)
            save(folder, title, spec, images)
            (folder / f"{title}.json").write_text(json.dumps(spec, indent=1), "utf-8")
            manifest = json.loads((folder / "manifest.json").read_text("utf-8"))
            manifest["files"].append(f"{title}.json")
            (folder / "manifest.json").write_text(json.dumps(manifest, indent=1), "utf-8")
        except (ValueError, OSError) as error:
            print(f"{target}: {error}")
            failed = True
            continue
        print(f"{title}: {len(parts)} emitter(s), {sum(s.emitted for s in sources)} particles in {args.seconds:g} s, "
              f"at most {sum(s.most for s in sources)} at once -> {folder.resolve()}")
        for message in render_particles.notes:
            print("  note: " + message)
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()

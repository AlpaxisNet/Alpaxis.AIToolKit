---
name: alpaxis-particles
description: >-
  Design, preview and debug particle effects for GS2 (showimg/findimg emitters): smoke, fire, magic, hits, auras, rain, damage numbers. Use this skill whenever the user wants an effect or "vfx" in an Alpaxis game, mentions emitter, particle, addlocalmodifier or showimg effects, asks why particles do not show, are in the wrong place or look too bright, or wants to see what the effect in a script or gani looks like.
---

# Particles

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

Most of the work on an effect is trying values and looking. The simulator does that in a second, so tune the effect there and only then put the code into a script.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

## Make an effect

1. Start from an example in `tools/examples/`: `demo_smoke.json` (image), `demo_damage.json` (text), `demo_gani_particles.json` (gani).
2. Run `python tools/render_particles.py effect.json --out build/effect` and open `sheet.png`, twelve moments in one picture.
3. Judge shape, density, timing and fade, change the recipe, run again. An effect needs a readable start and a soft end; let `alpha` go to 0 before the lifetime ends.
4. Take `emitter.gs2` as the code. For where to put it and how to clean it up, use the `gs2-scripting` skill.

## Look at an existing effect

```
python tools/read_particles.py path/to/script.gs2 --player
```

It accepts a gani name too (`--params`), and `--call "onHit(2)"` when a function starts the effect. Its notes name every property that does nothing in the client; that is usually the bug.

## Things that go wrong

- `mode` is 0 by default, which adds light and looks washed out. A normal picture needs `mode = 1`.
- `speed` is 1 by default, so a still particle needs `speed = 0`.
- `attachtoowner`, `attachoffset` and `layer` belong to the image, not to `emitter`. On the emitter they do nothing.
- In a `range` modifier, `multiply` does nothing and `add` counts for each second. Prefer `replace`.
- A gani in a particle is invisible the first time. The recipe word `"warmup"` writes the workaround into the code.
- Images grow around their centre. To centre one: `emissionoffset = {-width / 32, -height / 32, 0}`.

All words: `docs/tools/particles.md`. All properties: `docs/gs2/reference/particle-engine.md`.

Random values differ from the game: the picture shows the look, not the same particles.

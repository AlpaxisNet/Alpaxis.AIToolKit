---
name: alpaxis-particles
description: >-
  ONLY for Alpaxis projects. Design, preview and debug particle effects in GS2 (showimg/findimg emitters): smoke, fire, magic, hits, auras, rain, damage numbers. In an Alpaxis project, use it whenever the user wants a visual effect, mentions emitter, particle, addlocalmodifier or showimg effects, asks why particles do not show, or wants to see the effect of a script or animation. Do NOT use it for particles or effects of any other engine, game, website or app.
---

# Particles

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

## First: is this an Alpaxis project?

Look for `alpaxiskit.json` in the project folder and the folders above it.

- It is there: go on. With `"alpaxis": false` in it, stop and work without this kit.
- It is not there, and the user has called the project Alpaxis or asked for this in so many words: run `python "<kit>/tools/init_kit.py"` in the main folder of the project, which writes the file, and go on.
- It is not there and nobody said so: ask the user once, before you write anything, if this is an Alpaxis project. A `//#CLIENTSIDE` line in a script is a hint, not an answer. If yes, run the same command and go on. If no, stop and work without this kit; add `--not-alpaxis` to the command when the user does not want the question again.

Most of the work on an effect is trying values and looking. The simulator does that in a second, so tune the effect there and only then put the code into a script.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

## Make an effect

1. Start from an example in `tools/examples/`: `demo_smoke.json` (image), `demo_damage.json` (text), `demo_animation_particles.json`.
2. Run `python tools/render_particles.py effect.json --out build/effect` and open `sheet.png`, twelve moments in one picture.
3. Judge shape, density, timing and fade, change the recipe, run again. An effect needs a readable start and a soft end; let `alpha` go to 0 before the lifetime ends.
4. Take `emitter.gs2` as the code. For where to put it and how to clean it up, use the `gs2-scripting` skill.

## Look at an existing effect

```
python tools/read_particles.py path/to/script.gs2 --player
```

It accepts an animation name too (`--params`), and `--call "onHit(2)"` when a function starts the effect. Its notes name every property that does nothing in the client; that is usually the bug.

## Things that go wrong

- `mode` is 0 by default, which adds light and looks washed out. A normal picture needs `mode = 1`.
- `speed` is 1 by default, so a still particle needs `speed = 0`.
- `attachtoowner`, `attachoffset` and `layer` belong to the image, not to `emitter`. On the emitter they do nothing.
- In a `range` modifier, `multiply` does nothing and `add` counts for each second. Prefer `replace`.
- An animation in a particle is invisible the first time. The recipe word `"warmup"` writes the workaround into the code.
- Images grow around their centre. To centre one: `emissionoffset = {-width / 32, -height / 32, 0}`.

All words: `docs/tools/particles.md`. All properties: `docs/gs2/reference/particle-engine.md`.

The tools cover `showimg` emitters only. For `new ParticleSystem()`, the client's newer particle object, read `docs/gs2/reference/particle-system.md`; for lights and shadows on the ground, `docs/gs2/reference/client-shaders.md`. The simulator shows neither.

Random values differ from the game: the picture shows the look, not the same particles.

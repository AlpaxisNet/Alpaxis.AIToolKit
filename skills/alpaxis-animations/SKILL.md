---
name: alpaxis-animations
description: >-
  ONLY for Alpaxis projects. Create, edit, preview and export Alpaxis animations (.apa). In an Alpaxis project, use it for an animation, a character, weapon, hat, mount or effect animation, a look at a head, body, sword, shield or attribute on a character, frames exported as PNG, GIF or sprite sheet, or a sheet or folder of frames that must become an animation. Do NOT use it for animations or sprite sheets of any other engine, game, website or app.
---

# Animations

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

## First: is this an Alpaxis project?

Look for `alpaxiskit.json` in the project folder and the folders above it.

- It is there: go on. With `"alpaxis": false` in it, stop and work without this kit.
- It is not there, and the user has called the project Alpaxis or asked for this in so many words: run `python "<kit>/tools/init_kit.py"` in the main folder of the project, which writes the file, and go on.
- It is not there and nobody said so: ask the user once, before you write anything, if this is an Alpaxis project. A `//#CLIENTSIDE` line in a script is a hint, not an answer. If yes, run the same command and go on. If no, stop and work without this kit; add `--not-alpaxis` to the command when the user does not want the question again.

An animation is a text file with sprites cut from images and frames that place them. Never judge one from the text: draw it and look at the frames, because an offset of a few pixels is invisible in the file and obvious on screen.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

The tools read and write `.apa`. They also read animations in the older format, and `"base"` in a recipe turns one into an `.apa`. The format, with hit boxes, points, events and smooth movement, is in `docs/gs2/formats/apa-animations.md`.

## Look at an animation

```
python tools/render_animation.py walk --info
python tools/render_animation.py walk --head my_head.png --body my_body.png --sheet --gif
```

`--info` lists the parts and parameters that the animation accepts; run it first. `--sheet` gives one picture with a row for each direction, which is the quickest to check. Read the warnings: a missing image is left out of the picture. An animation that is only a script has no frames; use the `alpaxis-particles` skill when it makes particles.

## Make an animation

Choose the start that fits:

- **A sprite sheet**: `build_animation.py --sheet spark.png --cell 32x32 --single --loop`
- **Frames in a folder**, for example rendered and then repainted: `build_animation.py --frames FOLDER`
- **A recipe**, for effects on top of an existing animation (`"base": "walk"`), rotation, colour, sounds: see `docs/tools/animations.md` and `tools/examples/demo_flash.json`

Then render the result with `render_animation.py` and check: does it loop without a jump, do the feet stay on the same place, are all four directions right, is the timing readable?

## Things that go wrong

- One tick is 50 ms. `wait` adds ticks to a frame; `time` gives it any length in milliseconds instead.
- Directions are in the order up, left, down, right. A sheet in another order needs `--rows`.
- Mode 0 of a sprite only adds light when the alpha of the colour is between 0 and 1. For a normal picture use mode 1.
- Use the file names that the server has. An image that exists only on this computer is missing for the players.

Format details: `docs/gs2/formats/apa-animations.md`.

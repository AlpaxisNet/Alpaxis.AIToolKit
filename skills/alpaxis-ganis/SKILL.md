---
name: alpaxis-ganis
description: >-
  Create, edit, preview and export Alpaxis animations (.gani). Use this skill whenever the user mentions a gani, a character, weapon, hat, mount or effect animation, wants to see a head, body, sword, shield or attribute on a character, wants frames exported as PNG, GIF or a sprite sheet, or wants a sprite sheet or a folder of frames turned into a gani, even if they only say "animation" in an Alpaxis project.
---

# Ganis

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

A gani is a text file with sprites cut from images and frames that place them. Never judge one from the text: draw it and look at the frames, because an offset of a few pixels is invisible in the file and obvious on screen.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

## Look at a gani

```
python tools/render_gani.py walk --info
python tools/render_gani.py walk --head my_head.png --body my_body.png --sheet --gif
```

`--info` lists the parts and parameters that the gani accepts; run it first. `--sheet` gives one picture with a row for each direction, which is the quickest to check. Read the warnings: a missing image is left out of the picture. A gani that is only a `SCRIPT` has no frames; use the `alpaxis-particles` skill when it makes particles.

## Make a gani

Choose the start that fits:

- **A sprite sheet**: `build_gani.py --sheet spark.png --cell 32x32 --single --loop`
- **Frames in a folder**, for example rendered and then repainted: `build_gani.py --frames FOLDER`
- **A recipe**, for effects on top of an existing animation (`"base": "walk"`), rotation, colour, sounds: see `docs/tools/ganis.md` and `tools/examples/demo_flash.json`

Then render the result with `render_gani.py` and check: does it loop without a jump, do the feet stay on the same place, are all four directions right, is the timing readable?

## Things that go wrong

- One tick is 50 ms. `wait` adds ticks to a frame.
- Directions are in the order up, left, down, right. A sheet in another order needs `--rows`.
- `EFFECTMODE` 0 only adds light when the alpha of the colour is between 0 and 1. For a normal picture use mode 1.
- Use the file names that the server has. An image that exists only on this computer is missing for the players.

Format details: `docs/gs2/formats/gani.md`.

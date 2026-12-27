---
name: alpaxis-tilesets
description: >-
  ONLY for Alpaxis projects. Make, extend, convert and inspect Alpaxis tilesets (pics1-style sheets of 2048 x 512) with the right collision for each tile. In an Alpaxis project, use it for a tileset, pics1, tiledef, addtiledef, tiletype 0 or 1, blocking or water tiles, animated tiles, or pictures that must become tiles. Do NOT use it for tilesets of any other engine or game (Tiled, Godot, Unity, RPG Maker and so on).
---

# Tilesets

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

## First: is this an Alpaxis project?

Look for `alpaxiskit.json` in the project folder and the folders above it.

- It is there: go on. With `"alpaxis": false` in it, stop and work without this kit.
- It is not there, and the user has called the project Alpaxis or asked for this in so many words: run `python "<kit>/tools/init_kit.py"` in the main folder of the project, which writes the file, and go on.
- It is not there and nobody said so: ask the user once, before you write anything, if this is an Alpaxis project. A `//#CLIENTSIDE` line in a script is a hint, not an answer. If yes, run the same command and go on. If no, stop and work without this kit; add `--not-alpaxis` to the command when the user does not want the question again.

In Alpaxis a tile's **place in the sheet decides its behaviour**: whether it blocks, is water, or is a chair. A picture pasted in a free spot can look right and still be a wall. So the tools choose the places from the collision you ask for.

There are two layouts, chosen by the third value of `addtiledef(image, levelstart, type)`. Type 0 is the old `pics1` layout with collision spread tile by tile; type 1 has clean rectangles. Read "Tileset types 0 and 1" in `docs/tools/tilesets.md` before you decide anything about places.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

## Which tool

| Wish | Command |
| --- | --- |
| See what a sheet holds, with numbers and collision | `tileset_catalog.py image.png,TYPE` |
| An empty sheet and guide to draw on | `tileset_catalog.py --template TYPE` |
| Put pictures into a new or existing sheet | `build_tileset.py recipe.json` |
| Change a sheet and its levels to the other layout | `build_tileset.py --convert image.png,TYPE --to TYPE --levels "prefix_"` |

`.apx` levels can use a tileset file (`.apt`) that names each tile's behaviour, so any place of the sheet can be a wall, water or a type of your own: read `docs/gs2/formats/apt-tilesets.md`. The tools below make the picture and the fixed layouts; the `.apt` is written by hand.

## Workflow for new tiles

1. Cut the art so that both sides are multiples of 16 pixels.
2. Write a recipe (`tools/examples/demo_tileset.json`). Think about each tile of a large object: the foot of a tree blocks, a doorway does not (make it 2 tiles wide, the size of the player). Use rows of letters in `"as"` for that.
3. Give `"under"` to anything with transparent parts that goes on layer 0, because a hole there is black.
4. Build, then **open the PNG** and one level drawn with it. `"guide": true` paints the free places in the colour and name of their collision, which helps people who add art by hand.
5. Give the user the `addtiledef` line that the tool prints.

## Things that go wrong

- Adding to a sheet that levels already use: use `"base"`, which moves nothing. A rebuild or a new conversion can move tiles and break every finished level.
- Animated tiles in type 1 are columns 1-15 of rows 0-3. One **column** is one thing, and rows 0 to 3 are its four steps in order. Column 0 stands still; leave it empty so that nobody takes it for a step.
- Only layer 0 is animated. Type 1 cannot animate water: its animated places are walkable.
- Type 1 has far fewer blocking places than a full `pics1`, and no lava. The converter reports what did not fit: pass that on to the user instead of calling the conversion complete.
- The server only knows the walls of type 0.
- Someone may have edited a level since the conversion. Compare before you replace it.

All words of the recipes: `docs/tools/tilesets.md`.

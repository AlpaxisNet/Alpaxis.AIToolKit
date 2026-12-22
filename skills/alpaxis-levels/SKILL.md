---
name: alpaxis-levels
description: >-
  Build, edit, draw and check Alpaxis levels (.nw) and gmaps (.gmap) with local Python tools, without opening the game. Use this skill whenever the user wants a level, map, town, cave, house, room, path or world made or changed, wants to see what a level looks like, asks why a player is stuck or walks through a wall, or mentions .nw, .gmap, tiles, collision, warps, links, signs, chests or level NPCs, even if they do not name a tool.
---

# Levels and gmaps

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

Do not write the tile rows of a `BOARD` by hand. They are base64 numbers that nobody can check by reading, and one slip moves a whole row. Describe the level in a recipe with names, let the builder write the file, then look at the picture.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

## Workflow

1. **Know the tileset.** Which image and which type (0 old layout, 1 new layout)? The type decides which places are walls. Look in `alpaxiskit.json` or the project's `addtiledef` calls. Read "Tileset types" in `docs/tools/tilesets.md` when it is type 1.
2. **Get a names file** for that tileset. If there is none, run `tileset_catalog.py`, look at the numbered pictures, and note the tiles you need. Taking whole pieces from finished levels (`{"level": ..., "rect": ...}`) usually looks better than composing objects tile by tile.
3. **Write the recipe** (`docs/tools/levels.md`, example `tools/examples/demo_town.json`). Order matters: ground, terrain and paths, buildings, large plants, small things, ground variants. `scatter` only fills places that are still free.
4. **Build** into a build folder, never over the original: `python tools/build_level.py town.json --out build`
5. **Look.** Render with `render_level.py`, open the PNG and judge it as a player would: repeated patterns, cut objects, empty corners, paths that lead nowhere. Render again with `--collision` to see the walls. Expect to change the recipe two or three times.
6. **Check.** `python tools/check_level.py build/town.gmap`. Fix all errors. Read each warning and say which ones you accept and why.

To change a finished level, use it as `"base"` in a recipe, so everything you do not touch stays the same.

## Things that go wrong

- The player is 2 x 2 tiles, so doors and paths need 2 free tiles. The art of a house has to allow for that.
- A blocking tile on **any** layer stops the player, so a roof to walk under needs walkable tiles on its upper layer.
- The server only knows the walls of type 0. In a type 1 level, ask `onwall`, `onwater` and `tiletype` on the client side.
- A gmap should use one tileset: the client draws the whole screen with the tileset of the level the player stands in.
- Links need a size, a target that exists, and an arrival point that is not inside a wall. The checker tests all three.

## More to read

- Tools and recipe words: `docs/tools/levels.md`
- File formats: `docs/gs2/formats/nw-levels.md`, `docs/gs2/formats/gmap.md`
- NPC scripts inside a level: use the `gs2-scripting` skill
- New art for a level: use the `alpaxis-tilesets` skill

Uploading to a server is a separate step. Do it only when the user asks, and look first at what is there: someone may have edited the level since you read it.

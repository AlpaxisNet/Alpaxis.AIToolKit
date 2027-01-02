---
name: alpaxis-levels
description: >-
  ONLY for Alpaxis projects. Build, edit, draw and check Alpaxis levels (.nw, .apx) and maps (.gmap, .apm) with local Python tools, without opening the game. In an Alpaxis project, use it whenever the user wants a level, map, town, cave, house or path made, changed or shown, asks why a player is stuck or walks through a wall, or mentions tiles, collision, warps, links, signs, chests or level NPCs. Do NOT use it for maps or levels of any other engine or game (Tiled, Godot, Unity, Roblox and so on).
---

# Levels and gmaps

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

## First: is this an Alpaxis project?

Look for `alpaxiskit.json` in the project folder and the folders above it.

- It is there: go on. With `"alpaxis": false` in it, stop and work without this kit.
- It is not there, and the user has called the project Alpaxis or asked for this in so many words: run `python "<kit>/tools/init_kit.py"` in the main folder of the project, which writes the file, and go on.
- It is not there and nobody said so: ask the user once, before you write anything, if this is an Alpaxis project. A `//#CLIENTSIDE` line in a script is a hint, not an answer. If yes, run the same command and go on. If no, stop and work without this kit; add `--not-alpaxis` to the command when the user does not want the question again.

Do not write the tile rows of a `BOARD` by hand. They are base64 numbers that nobody can check by reading, and one slip moves a whole row. Describe the level in a recipe with names, let the builder write the file, then look at the picture.

## Setup

The tools need Python 3.10 with Pillow and numpy (`tools/requirements.txt`). They find game files through an `alpaxiskit.json` in the project or a folder above it; without one, only `world/`, `levels/` and the client folders are searched. If the project has none, write one first: a wrong or missing root gives "not found" errors, and a wrong tileset gives a map that looks like noise. The format is in `docs/tools/README.md`.

The tools read and write `.nw` and `.gmap`. An `.apx` level or `.apm` map is plain text with other elements: read `docs/gs2/formats/apx-levels.md` or `apm-maps.md` before you edit one, change only the elements you need, and copy tile rows from existing levels instead of inventing them. Do not run the tools on these files. When a new level needs spots, areas, zones, weather, roads, walls or hills (both from client 7.045) or a size of its own, it has to be `.apx`: build the `.nw` here and tell the user to convert it in the level editor.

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
- In an `.apx` level `above=yes` puts a layer over the players, `blocks=no` leaves it under them without walls, and `z2` on a link, an NPC or an area limits it to players at that height, such as on a bridge (the last two from client 7.048).
- The server only knows the walls of type 0. In a type 1 level, ask `onwall`, `onwater` and `tiletype` on the client side.
- A gmap should use one tileset: the client draws the whole screen with the tileset of the level the player stands in.
- Links need a size, a target that exists, and an arrival point that is not inside a wall. The checker tests all three.

## More to read

- Tools and recipe words: `docs/tools/levels.md`
- File formats: `docs/gs2/formats/nw-levels.md`, `docs/gs2/formats/gmap.md`
- NPC scripts inside a level: use the `gs2-scripting` skill
- New art for a level: use the `alpaxis-tilesets` skill

Uploading to a server is a separate step. Do it only when the user asks, and look first at what is there: someone may have edited the level since you read it.

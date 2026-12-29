# Tools

Local Python tools that draw, check and build levels, gmaps, tilesets, animations and particles without opening the game. They follow the code of the Alpaxis client. They only read and write files on this computer and never change a server. They work with `.nw`, `.gmap` and `.apa`; they do not read the newer [`.apx`, `.apm` and `.apt`](../gs2/formats/alpaxis-formats.md) files yet.

| Tool | What it does | Manual |
| --- | --- | --- |
| [render_level.py](../../tools/render_level.py) | Draws a level or a whole gmap to a PNG, with collision, objects and grid | [Levels](levels.md#draw-a-level) |
| [check_level.py](../../tools/check_level.py) | Finds errors in levels and gmaps | [Levels](levels.md#check-a-level) |
| [build_level.py](../../tools/build_level.py) | Builds levels and gmaps from a recipe with names such as `grass` | [Levels](levels.md#build-a-level) |
| [compare_image.py](../../tools/compare_image.py) | Compares a screenshot of the game with a drawn level | [Levels](levels.md#compare-with-the-game) |
| [tileset_catalog.py](../../tools/tileset_catalog.py) | Numbers the tiles of a tileset; makes an empty tileset of type 0 or 1 | [Tilesets](tilesets.md#catalogue-and-empty-tileset) |
| [build_tileset.py](../../tools/build_tileset.py) | Puts pictures into a tileset, or converts a tileset and its levels to the other type | [Tilesets](tilesets.md#build-a-tileset) |
| [render_animation.py](../../tools/render_animation.py) | Draws every frame and direction of an animation, with any head, body and attributes | [Animations](animations.md#draw-an-animation) |
| [build_animation.py](../../tools/build_animation.py) | Builds an animation from a sheet, from a folder of frames or from a recipe | [Animations](animations.md#build-an-animation) |
| [render_particles.py](../../tools/render_particles.py) | Simulates a particle emitter and writes its GS2 code | [Particles](particles.md#simulate-particles) |
| [read_particles.py](../../tools/read_particles.py) | Shows the emitters of an animation, weapon or class script | [Particles](particles.md#read-the-particles-of-a-script) |

`level_format.py` and `kit_config.py` hold shared code, and `tiletypes.json` the two collision tables of the client. Every tool explains its options with `--help`.

## Install

Python 3.10 or newer, then:

```powershell
python -m pip install -r tools/requirements.txt
```

## Try it

The examples draw their own pictures, so they run without any game files:

```powershell
cd tools/examples
python make_demo.py
python ../build_tileset.py demo_tileset.json --out build
python ../build_level.py demo_town.json --out build
python ../check_level.py demo_town.gmap
python ../render_level.py demo_town.gmap --collision --out build/town.png
python ../render_particles.py demo_smoke.json --out build/smoke
python ../build_animation.py demo_flash.json --out build
python ../render_animation.py demo_flash --gif --out build/animations
```

The checker gives two warnings here: the demo uses tileset type 1, whose walls the server does not know. Existing files are only replaced with `--force`.

## Settings: alpaxiskit.json

This file in the folder of a project says that the project is Alpaxis, which turns the skills on, and where the game files are. `python tools/init_kit.py`, run in that folder, writes it. When the file exists, only missing words are added.

The tools use the first one they find in the current folder and the folders above it, or the file named in the environment variable `ALPAXISKIT_CONFIG`. Paths count from the file.

```json
{
  "alpaxis": true,
  "roots": ["world", {"path": "../old-server/levels", "tiledefs_file": "../old-server/tiledefs.txt"}],
  "tiledefs": [["my_tiles.png", "", 0], ["my_new_tiles.png", "new_", 1]],
  "tilenames": "tilenames"
}
```

| Word | Meaning |
| --- | --- |
| `alpaxis` | `true`: an Alpaxis project. `false`: the assistant leaves the kit alone here and does not ask (`init_kit.py --not-alpaxis`). Without the word it counts as `true` |
| `roots` | Folders with game files, searched with everything below them, in this order. A folder can be an object with its own `tiledefs`, `tiledefs_script` or `tiledefs_file` |
| `client_roots` | `false` leaves out the files that the clients keep in `~/Alpaxis/levels`. They are searched last |
| `tiledefs` | The tilesets, with the same three values as `addtiledef`: image, start of the level names, type |
| `tiledefs_script` | A script file with `addtiledef` calls that have plain values; read before `tiledefs` |
| `tiledefs_file` | A list of tile definitions saved by the old client |
| `tilenames` | The folder with the [names files](levels.md#names-files). Default: `tilenames` |

Without the file the tools search `world` and `levels` in the current folder, then the client folders, and use `pics1.png`, type 0. See [demo settings](../../tools/examples/alpaxiskit.json).

Every word is optional; `{}` is enough. Use paths inside the project and the file can go into its repository. `init_kit.py --agents` also adds a rule to `AGENTS.md`, for assistants without a start hook.

## How far this was checked

On 2026-12-22, against the game:

- Tile types and walls of all 4096 tiles, in type 0 and type 1: equal to `tiletypes.json`.
- Drawn levels against screenshots: 99.0% (type 0) and 99.3% (type 1) of the pixels the same; the rest was players, NPCs and flowers.
- Particles: place, size, turn and colours of 16 still poses, to within 1 to 9 of about 800 pixels. Texts are at most 1 pixel wider or narrower.

Read in the client's code but not compared with the game: particle modifiers, drop emitters, the order of the animated tiles, and the effect modes of animations. Outside the game, 629 levels, about 4000 animations and 1476 scripts with emitters were run without a crash.

# Levels and gmaps

See [the tools overview](README.md) for the installation and `alpaxiskit.json`. The commands below run in `tools/examples`, after `python make_demo.py`; in your own project, write the path of the tool in place of `../`.

## Draw a level

```powershell
python ../render_level.py demo_town.gmap --scale 0.25 --out map.png
```

```powershell
python ../render_level.py demo_town_a1 --collision --objects --out a1.png
```

`--collision` colours each tile by type and crosses the walls; the colours are printed. `--objects` outlines links, signs, chests, baddies and NPCs. `--npcs` draws the images of the NPCs. `--grid 8` adds numbered lines. `--crop X,Y,W,H` counts in tiles. `--layers 0` shows one layer. `--animate` saves a GIF.

## Check a level

```powershell
python ../check_level.py demo_town.gmap
```

Errors: lines that the server drops without a message, missing levels, links and chests outside the level, chests that cannot be reached, wrong gmap rows. Warnings: links that the player cannot touch or that arrive in a wall, places behind gaps of 1 tile, places that cannot be reached, edges that do not match between neighbours, empty tiles, blocking tiles on upper layers, missing NPC images, and places where the server and the client disagree about walls. The exit code is 1 when there are errors. It does not run scripts, so a warning about a wall can be wrong when a script opens it.

**The player is 2 x 2 tiles** (from `x + 0.5`, `y + 1` to `x + 2.5`, `y + 3`). Doors, paths and bridges need 2 free tiles; a gap of 1 always blocks. The checker reports areas behind such gaps, and links that the player cannot touch.

## Build a level

```powershell
python ../build_level.py demo_town.json --out build
```

The recipe is JSON:

| Word | Meaning |
| --- | --- |
| `title` | Name of the level. With a `size` the files are `title_a1.nw`, `title_b1.nw` ... and `title.gmap` |
| `names` | The [names file](#names-files) of the tileset |
| `size` | Columns and rows of levels, for example `[2, 1]` |
| `seed` | The same number gives the same level |
| `base` | A finished level to draw on |
| `draw` | The steps, in order |
| `links`, `signs`, `chests`, `baddies`, `npcs` | Objects. See the [example](../../tools/examples/demo_town.json) |

Positions count in tiles from the top left of the whole map. Steps:

| Step | Meaning |
| --- | --- |
| `{"fill": "grass"}` | Fills a shape; a block of tiles is repeated |
| `{"terrain": "dirt", ...}` | Fills a shape and draws the edges that were learned from finished levels |
| `{"stamp": "tree", "at": [x, y]}` | Puts one thing; `"repeat": [14, 1]` repeats it |
| `{"scatter": ["tree", "bush"], "count": 20, "on": "grass", "space": 1}` | Puts things at random free places |

Shapes: `"rect": [x, y, w, h]`, `"ellipse": [x, y, w, h]`, `"path": [[x, y], ...]` with `"width"`, or several in `"shapes"`. Without a shape the step covers everything. `space` is the number of free tiles around each thing, 1 when it is not set; use `"space": 0` to cover ground closely with variants. `"layer": 1` draws on an upper layer. Existing files are only replaced with `--force`.

The tool writes files on this computer. Look at the picture and run the checker before the level goes to the server.

### Names files

Each tileset has its own file, because the same name is another tile in another tileset. It lies beside the recipe or in the `tilenames` folder of [alpaxiskit.json](README.md#settings-alpaxiskitjson), and says the image and the type (`"tileset": "pics1.png,0"`). The recipe and the names file need different file names (`village_map.json` and `village.json`). A name is one of these, always as column and row of the sheet:

- `{"cells": [[15, 31]]}`: one tile, or several to choose from. `"often": 0.01` says how often `fill` uses one after the first.
- `{"block": [column, row, width, height]}`: a piece of the sheet. `"skip"` leaves out cells or a name.
- `{"level": "a.nw", "rect": [x, y, w, h]}`: a piece of a finished level.
- `{"grid": [[[33, 20], null], ...]}`: rows of cells from different places of the sheet; `null` is a hole. `build_tileset.py` writes these.

Edges are learned from finished levels that use the same tileset, and saved in the same file:

```powershell
python ../build_level.py --learn dirt --names pics1.json --levels "town_*"
```

A new tileset has no finished levels to learn from, and without edges a path or a shore has steps. Draw the edge and corner tiles, add them to the tileset, and make one small level with them, by hand or with `stamp`: a patch of dirt in the shape of a plus has all outer and inner corners. Put it there twice, because an arrangement that is seen only once is not learned. Then learn from that level.

This only works for edges that are one tile thick, such as earth on grass. Cliffs are thicker: use stamps from a finished level (`top wall`, `left wall`). A tileset made with [build_tileset.py](tilesets.md#build-a-tileset) gets its own names file.

To write a names file for an existing tileset, open the pictures of the [catalogue](tilesets.md#catalogue-and-empty-tileset) and note the column and row of the tiles.

`"on"` takes names of the names file. `scatter` only uses places that are still free, so put large things before small ones, and variants of the ground (`grass 2`) last.

## Compare with the game

```powershell
python ../compare_image.py screenshot.png a1.png
```

Finds the place of the screenshot in a picture drawn at full size, tries common zooms, and writes the screenshot, the drawn picture and the differences side by side. Players, NPCs, the HUD, light and animated tiles also count as differences; `--crop` leaves windows out.

## Limits

- The checker does not run scripts, so a warning about a wall can be wrong when a script opens it.
- Only `GLEVNW01` levels are read.
- The tools write files on this computer. They never change a server.

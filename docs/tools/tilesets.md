# Tilesets

See [the tools overview](README.md) for the installation and `alpaxiskit.json`. The commands below run in `tools/examples`, after `python make_demo.py`; in your own project, write the path of the tool in place of `../`.

## Tileset types 0 and 1

`addtiledef(image, levelstart, type)` chooses the image and the type. In both types a tile number stands for the same place in the 2048 x 512 image. The type changes what each place **means**:

| | Type 0 | Type 1 (also 2) |
| --- | --- | --- |
| Collision | Spread over the sheet, tile by tile | In rectangles, see below |
| Animated tiles | Tile 16 (column 0, row 1): 16, 2101, 2102, 2103 | Columns 1-15 of rows 0-3: one row for each step. A tile of column 0 stands still |
| Shown where there is no level | Tile 632 | Tile 32 |

The rectangles of type 1, in tiles of 16 pixels:

| Columns | Rows | Type |
| --- | --- | --- |
| 0-15 | 0-3 | Walkable; columns 1-15 are animated. Column 0, row 2 is blocking |
| 0-15 | 4-17 | Water |
| 0-15 | 18-19 | Hurt underground |
| 0-15 | 20-23 | Chair |
| 0-15 | 24 / 25 | Bed, upper half (blocks) / lower half |
| 0-15 | 26-27 | Columns 0-1 swamp, 2-15 blocking |
| 0-15 | 28-29 | Walkable |
| 0-15 | 30-31 | Columns 0-7 blocking, 8-15 jump stone |
| 16-31 | 0-15 | Throw-through |
| 16-31 | 16-17 / 18-19 | Swamp / lava swamp |
| 16-31 | 20-24 / 25-26 | Near water / near lava |
| 16-31 | 27-29 | Type 10 |
| 16-31 | 30-31 | Walkable |
| 32-63 | 0-19 / 20-31 | Walkable / blocking |
| 64-127 | 0-15 / 16-31 | Walkable / blocking |

Type 1 has no tile of type 12 (lava).

Rules for both types:

- Types 4 and 20 or higher stop the player (types 20 and 21 have their own extra behaviour).
- **Tiles on the upper layers stop the player too.** A roof that the player walks under needs walkable tiles.
- For a level, the definition with the longest matching `levelstart` wins. An empty one fits every level.
- The client draws everything on the screen with the tileset of the level the player is in. A gmap should use one tileset.
- **The server only knows the walls of type 0**, or of its own `tiletypes0.dat`. In a type 1 level, server-side `onwall`, `onwater` and `tiletype` give wrong answers. Ask for them on the client side.

Without options the tools take the tileset from [alpaxiskit.json](README.md#settings-alpaxiskitjson) and from the `addtiledef` calls with plain values in the scripts of the level itself. `--tileset image.png,1` replaces all of that; `--tiledef image.png,prefix,1` and `--overlay image.png,prefix,x,y` add to it like the script functions.

**How the animated tiles run** (read in the client's code): only layer 0 moves, one step every 150 ms, and neighbouring flowers start one step apart in reading order. In type 1 the steps are the rows 0, 1, 2, 3 of the same column, then row 0 again; a tile there must only be used for the four steps of one thing. These places are walkable, so **type 1 has no animated water**: water places stand still. Draw waves into a block of still tiles, or put an animated image over it with an NPC.

## Catalogue and empty tileset

```powershell
python ../tileset_catalog.py demo_tiles.png,1 --levels "demo_town_*"
```

Writes four pictures with column and row numbers, framed in the colour of the collision, and `tiles.json` with the number, place, type, mean colour, use and usual neighbours of each tile.

```powershell
python ../tileset_catalog.py --template 1 --out new_tileset
```

Writes the guide of the type and an empty transparent image of the same size to draw on.

## Build a tileset

```powershell
python ../build_tileset.py demo_tileset.json --out build
```

Puts each picture on free places that have the wanted collision, in type 0 or type 1, and writes the PNG and a [names file](levels.md#names-files) for `build_level.py`. A picture stays in one piece when it can; otherwise it is split and the names file still knows all its tiles. Transparent tiles are left out.

| Word of a tile | Meaning |
| --- | --- |
| `name`, `image` | Name and picture. Sides must be multiples of 16 pixels |
| `rect` | Only this part of the picture, in tiles: `[column, row, width, height]` |
| `as` | The collision: a word for all tiles, or rows with one letter for each tile |
| `under` | An earlier tile that is drawn behind the transparent parts. Needed on layer 0, where a hole is black |
| `animated` | `true` for four pictures in a row or column. Type 1 has 15 such places, type 0 has one |

Words: `walkable`, `blocking`, `throw-through`, `water`, `near water`, `lava`, `near lava`, `swamp`, `lava swamp`, `hurt`, `chair`, `bed upper`, `bed lower`, `jump stone`. Letters, in the same order: `.` `#` `o` `w` `n` `l` `N` `s` `S` `h` `c` `B` `b` `j`; a blank is no tile.

`"base": "old.png"` adds to a finished tileset without moving anything. `"reuse": "town_"` also paints over places that no level with this start of the name uses. A full sheet such as an old `pics1` has no empty place and needs this. Tiles that only a script uses are not seen by it.

### Convert to the other type

```powershell
python ../build_tileset.py --convert demo_tiles.png,1 --to 0 --levels "demo_" --title demo_old --out build/old
```

Moves the tiles that the levels use to places with the same collision in the other type and writes the levels again with the new numbers. Then it draws every level with both tilesets and compares pictures and collision. The old files are not touched.

`--fill` also adds the tiles that no level uses, while there is room for their collision. The tiles of the levels get the same places as without it. It goes through the old sheet from left to right, keeps things in one piece where it can, leaves out copies, and says how many tiles did not fit and from which columns. Large things can still be cut into parts.

`--guide` paints the free places in one colour for each collision, with the name on it (`WATER`, `WALKABLE`, `CHAIR` ...). In a recipe it is `"guide": true`. Places with only the guide still count as free: a recipe with this tileset as `"base"` puts new pictures over them and paints the guide again. A place that is only partly painted by hand counts as used. Tile 2047 stays transparent, because levels use it as the empty tile.

**Room.** Type 1 has only about 1450 usable blocking places, while a full `pics1` can have twice as many different blocking tiles. When something does not fit, convert only what the levels use, or make two tilesets.

Before using the result:

- Levels that are not in the pattern still need the old tileset.
- With other levels or options the tiles can get other places. Do not convert again when finished levels already use the result; add to it with `"base"`.
- Scripts that use tile numbers (`tiles[x,y]`, `updateboard`) or call `addtiledef` must be changed by hand. Those inside the levels are listed; weapons and classes are not searched.
- With type 1 the server's `onwall`, `onwater` and `tiletype` are wrong, see [above](#tileset-types-0-and-1).
- Type 1 has no lava tile and type 0 has no type 10. `--as 12=22` says what such tiles become.

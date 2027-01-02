# Tileset files (.apt)

A file that says what each tile of a picture does, in place of `addtiledef` and the fixed places of the built-in tilesets. Only `.apx` levels use it. Client 7.031 or newer, and the server release that belongs to it. The rules for the first line, values, quotes and blocks are the same in [all Alpaxis formats](alpaxis-formats.md#rules-for-all-of-them).

- [The file](#the-file)
- [Elements of a tileset](#elements-of-a-tileset)
- [Types of tiles](#types-of-tiles)
- [Starting from a built-in tileset](#starting-from-a-built-in-tileset)
- [Moving tiles](#moving-tiles)
- [Things that break](#things-that-break)
- [In scripts](#in-scripts)

## The file

A tileset file names the picture of a tileset and says what each of its tiles does: which are walls or water, which move, which break, and how fast players walk on them.

```
APXTILES 1
image valley.png
like type=1
outside at=0,2
type mud like=swamp speed=0.6
type hedge like=blocking shadow=no
tiles blocking at=32,20 size=32,12
tiles mud at=16,16 size=4,2
tiles hedge at=2,26 size=2,2
animate at=0,4 size=8,1 steps=4 step=0,1 time=150
break bush at=2,26 size=2,2 left=2,28 by=sword,bomb,lift glove=1 carry=261
```

A level or map uses it through its [`tileset`](apx-levels.md#tilesets) line:

```
tileset valley.apt
```

A sheet with every tile defined by hand:

```
APXTILES 1
image town.png
tiles 22 1,4 2,4 7,9
tiles 3 33,12 34,12
tiles water at=0,16 size=16,8
```

Three tiles are blocking, two are chairs, a block of 16 by 8 is water, and all others are walkable.

- Places on the sheet are a column and a row in tiles of 16 pixels, counted from 0 at the upper left. A sheet has 128 columns and 32 rows, 2048 x 512 pixels.
- Tile number `n` lies in column `int(n / 512) * 16 + n % 16` and row `int(n / 16) % 32`.
- Only `.apx` levels use tileset files. An `.nw` level keeps its tiles and `addtiledef`, also next to `.apx` levels on the same map.
- Each level of a map is drawn with its own tileset.

## Elements of a tileset

| Element | Named values | Default |
| --- | --- | --- |
| `image <file>` | the picture | none; the file is refused without it |
| `like` | `type`: `0`, `1` or `2`, a built-in tileset to start from, [below](#starting-from-a-built-in-tileset) | nothing: every tile is walkable, stands still and does not break |
| `outside` | `at`: the tile shown where there is no level | `0,0` |
| `type <name>` | `like`: the [built-in type](#types-of-tiles) it works as | `walkable` |
| | `speed`: multiplies the walking speed, 0 to 10; nobody can walk at 0 | `1` |
| | `shadow`: `no` lets the light of a [`Light`](../reference/client-shaders.md#shadows-on-the-ground) through tiles that block, from client 7.045. A tile throws the shadow of a whole square, which is wrong for a bush or a trunk; its picture with `castshadow = 2` throws one in its own shape | `yes` |
| | `color`: red, green and blue, 0 to 1, its colour in the level editor | none |
| `tiles <type> [<tile> ...]` | the tiles of that type, one by one, each as `column,row` or as a number | |
| | `at` and `size`: a block of tiles of that type | `size=1,1` |
| `animate` | tiles that move, [below](#moving-tiles) | |
| `break <name>` | a thing that breaks or can be lifted, [below](#things-that-break) | |

- `tiles` takes the name of a type of the file, or the name or number of a built-in one. Single tiles and a block may stand on one line.
- When several lines name a tile, the last one counts. `type` lines may stand before or after the `tiles` lines that use them.
- A `tiles` line with a name that nothing defines is left out: its tiles keep the type they had. With a number that is no built-in type the whole file is refused.
- The name of a type has letters, digits, `_` and `-`. Capital letters make no difference.
- Single tiles outside the sheet are left out, and a block is cut off at its edge.

## Types of tiles

| Number | Name | What it does |
| --- | --- | --- |
| 0 | `walkable` | nothing |
| 2 | `hurt` | takes half a heart from a player who stays on it |
| 3 | `chair` | the player sits; horses cannot go there |
| 4 | `bed_top` | upper half of a bed: blocks, and the player sleeps in front of it |
| 5 | `bed` | lower half of a bed; horses cannot go there |
| 6 | `swamp` | swamp is drawn over the feet |
| 7 | `lava_swamp` | lava swamp is drawn over the feet; it does not hurt |
| 8 | `near_water` | shallow water is drawn over the feet |
| 9 | `near_lava` | shallow lava is drawn over the feet, and it hurts like 2 |
| 10 | `type10` | nothing |
| 11 | `water` | the player swims |
| 12 | `lava` | the player swims with the `lava` animation, and it hurts like 2 |
| 20 | `throw_through` | blocks, but thrown things fly over it |
| 21 | `jump_stone` | blocks, but the player can jump over it |
| 22 | `blocking` | blocks |

An own type does what the built-in type after its `like` does, has its own speed, and gives scripts its own name.

**On which layer.** From client 7.048 chairs, beds, water, lava and swamp work on every layer, for a player at the height of that layer. Older clients look at layer 0 alone.

- A player on the ground (`z2` 0) meets all layers without `above`. The lowest layer whose tile has a type other than `walkable` counts, so a chair on layer 1 over a floor on layer 0 is a seat. Blocking tiles of a layer with `blocks=no` are passed over.
- A player with a `z2` above 0 meets only layers with exactly that height in `above`. On a bridge of height 1 over a lake nobody swims, and a bed under the bridge lets only those below it sleep.
- Things without a player, such as dropped items, free horses and `tiletype(x, y)` in scripts, go by layer 0.

**Cliffs to jump down.** Make the top row of a wall `jump_stone` and its other rows `blocking`. A player who keeps walking down against it leaps 7 tiles down, which clears a wall of up to five rows. From below the wall stops them, because its lowest row is `blocking`. Cliffs belong on layer 0.

**Walking speed.** At a place counts the lowest layer whose tile has a speed other than 1 or a type other than `walkable`, so mud under a bridge also slows players on the bridge. The speed counts for the default movement, also on a horse.

## Starting from a built-in tileset

`like type=0`, `1` or `2` gives the sheet everything the built-in tileset of that number has, exactly as `addtiledef` with that type does: the types of all tiles, the flowers that move, the bushes and stones that break, and the tile outside the levels. The other lines then change single things:

- `tiles` gives tiles another type.
- `animate` takes the place of the built-in movement of its tiles. `steps=1` makes them stand still.
- `break` takes the place of the built-in thing at the same `at` and `size`. `by=none` makes it unbreakable.

The built-in flowers and things work on the first layer only and not when they are turned.

## Moving tiles

`animate at=0,4 size=8,1 steps=4 step=0,1 time=150`

| Named value | Meaning | Default |
| --- | --- | --- |
| `at`, `size` | the tiles of the first step, which are the ones levels hold | `size=1,1` |
| `steps` | how many steps there are | `4` |
| `step` | how far each step lies from the one before, in columns and rows | `0,1` |
| `time` | milliseconds each step is shown | `150` |

All of them show the same step at the same time, on every layer, also mirrored and turned. A moving tile keeps the type of its first step.

## Things that break

`break bush at=2,26 size=2,2 left=2,28 by=sword,bomb,lift glove=1 carry=261`

| Named value | Meaning | Default |
| --- | --- | --- |
| `at`, `size` | the tiles it consists of | `size=2,2` |
| `left` | the upper left tile of what is left of it, in the same size | `0,0` |
| `by` | what works on it: `sword`, `bomb`, `lift`, `horse`, with commas between them, or `none` | nothing |
| `leaps` | the effect when it breaks, as in `putleaps` | `0` |
| `glove` | for `lift`: the strength of the glove it needs; a player without gloves has 1 | `1` |
| `carry` | for `lift`: the sprite that is carried | `261` |

- It breaks only when all its tiles are in place.
- It may be mirrored or turned, as one block. What is left is turned the same way.
- It is found on every layer at the player's feet, from the lowest one up, but not on roofs. Sword, glove and horse take the first one that they work on, a bomb breaks those of every layer.

## In scripts

| Name | Does | Where |
| --- | --- | --- |
| `loadtiledef(file, levelstart)` | gives all `.apx` levels whose names begin with `levelstart` a tileset file, in place of the one of the level and of its map; `""` means all levels | server: for everyone, also players who come later; client: for this player |
| `removetiledefs(levelstart)` | takes it back; on the client also what `addtiledef` and `addtiledef2` set | server and client |
| `level.tileset` | the name of the level's tileset file or picture | server and client |
| `level.tiletypename(x, y)` | the name of the type at a place, `mud` or `water`; `tiletype(x, y)` gives the number | server and client |

When several loaded files fit a level, the one with the longest `levelstart` counts. Loading another file for the same `levelstart` replaces the first. A layer that names a tileset by its `id` keeps it. Examples are in [Level scripting](../reference/level-scripting.md#tileset-files).

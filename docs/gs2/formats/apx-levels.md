# Levels (.apx)

The text format for levels: tiles in any number of layers, links, signs, chests, baddies and NPCs, and what `.nw` cannot hold: named spots and areas, music, light and weather, sizes other than 64 by 64, turned tiles and several tilesets. Client 7.031 or newer, and the server release that belongs to it. The rules for the first line, values, quotes and blocks are the same in [all Alpaxis formats](alpaxis-formats.md#rules-for-all-of-them). What scripts do with all this is in [Level scripting](../reference/level-scripting.md).

- [The file](#the-file)
- [Settings](#settings)
- [Named spots](#named-spots)
- [Named areas](#named-areas)
- [Names and classes of NPCs](#names-and-classes-of-npcs)
- [Notes](#notes)
- [Markers](#markers)
- [Tiles](#tiles)
- [Turned tiles](#turned-tiles)
- [Tilesets](#tilesets)
- [Size](#size)
- [Names and looks of layers](#names-and-looks-of-layers)
- [Saving a level](#saving-a-level)

## The file

```
APXLEVEL 1
tileset "my tiles.png" type=1
layer 0:
	0 0 f/f/f/f/
	0 1 f/f/f/f/
end
layer 1:
	12 7 HaHb//Hd
end
link x=30 y=63 width=4 height=1 to="old house.apx" newx=playerx newy=2
spot front_door x=30 y=12 dir=down
sign x=10 y=12:
	Welcome to the town!
	Mind the well.
end
chest x=5 y=6 item=greenrupee sign=1
baddy x=20 y=11.5 type=2:
	Ha!

	Ouch
end
npc x=10.5 y=20 image=door.png:
	function onCreated() {
		this.x = 5;
	}
end
heights:
	0 0 0 0 0 0 0 0 0
end
```

A level is 64 by 64 tiles unless [`size`](#size) says otherwise. Positions are in tiles, counted from the upper left corner, and may have a fraction where a table says so. The smallest level is the first line alone: a field of the default tile.

| Element | Values | Default |
| --- | --- | --- |
| `size <width> <height>` | Size in tiles, [below](#size) | `64 64` |
| `tileset <image>` | `type`: number of the table of tile types | the map's tileset, else the server's; `type=0` |
| | `id`: a number above 0 for a further tileset, [below](#tilesets) | the first tileset |
| `settings` | `music`, `volume`, `light`, `weather`, `pk`, `sparring`, `zoom`, [below](#settings) | those of the map, if it is on one |
| `layer <number>:` | rows of tiles, [below](#tiles) | |
| | `name`, `above`, `opacity`, `color`, `fade`, [below](#names-and-looks-of-layers) | a plain layer |
| | `tileset`: the `id` of the layer's [tileset](#tilesets) | the first tileset |
| `turns <number>:` | rows of [turned tiles](#turned-tiles) of the layer with that number | no tile is turned |
| `link` | `x`, `y`, `width`, `height` in whole tiles | `width=1`, `height=1` |
| | `to`: the level or map it leads to, with its extension | |
| | `at`: the [named spot](#named-spots) of that level where the player arrives | none |
| | `newx`, `newy`: where the player arrives without a spot, a number, `playerx` or `playery` | 0 |
| | `newlayer`, `layer` | 0 |
| `spot <name>` | `x`, `y` with a fraction, `dir`, `layer`, [below](#named-spots) | keeps the player's direction, `layer=0` |
| `sign` | `x`, `y` in whole tiles, `layer`; the block is the text | `layer=0` |
| `chest` | `x`, `y` in whole tiles, `layer` | `layer=0` |
| | `item`: such as `bow`, `bomb`, `greenrupee` | `greenrupee` |
| | `sign`: number of the sign that is shown, counted from 0 in the order of the file; -1 for none | -1 |
| `baddy` | `x`, `y` with a fraction, `type`, `layer` | `type=0`, `layer=0` |
| | the block has up to three lines: on sight, when hurt, on attack; an empty line is a verse without text | |
| `area <name>` | `x`, `y`, `width`, `height` with a fraction, [below](#named-areas) | `width=1`, `height=1` |
| `npc`, `npc <name>` | `x`, `y` with a fraction, `image`, `class`, `layer`; the block is the script, [below](#names-and-classes-of-npcs) | no name, no image, no class, `layer=0` |
| `heights:` | nine rows of nine heights, divided by blanks | flat |
| `note <text>` | `x`, `y`, `layer`: a [note](#notes) for the people who build the level | `layer=0` |
| `marker <type> [name]` | `x`, `y`, `width`, `height`, `layer` and values of your own: a [marker](#markers) for the scripts of the server | `layer=0`; a point without `width` and `height` |

`newx` and `newy` may also be `playerx+3` or `playery-2`: the player's position and that many tiles more or less.

## Settings

```
settings music=town.ogg volume=0.6 light=0.4 weather=rain pk=no sparring=no zoom=1.5
```

| Value | Meaning | Without it |
| --- | --- | --- |
| `music` | Song that plays in a loop in the level: a file such as `.ogg`, `.mp3` or `.mid`, or a web address. A `.wav` is a sound effect and is not played as music | nothing changes |
| `volume` | Loudness of the music, 0 to 1, on top of the player's own volume setting | 1 |
| `light` | Brightness of the level, 0 (black) to 1 | 1 |
| `weather` | `rain`, `snow` or `fog`. Any other word shows nothing and is there for scripts | none |
| `pk` | `no`: players cannot hurt each other; `yes`: they can | `yes` |
| `sparring` | `yes`: the level is a sparring zone | `no` |
| `zoom` | How much the view is enlarged, 1 to 16 | the player's own zoom |

- Only what differs has to be there. `settings light=0.4` is a whole line.
- `music=none` and `weather=none` mean silence and clear weather. That is not the same as leaving the value out: in a level on an [Alpaxis map](apm-maps.md#settings-of-a-map) a missing value comes from the map, and `none` does not.
- A song goes on without a break when the player walks into a level with the same one. In a level without music, the song of the level before ends. Music that a script started is not touched as long as the settings ask for nothing new.
- A player who changes the zoom in the level keeps the new one.
- Players can turn weather off in their options.

**In scripts** `level.music`, `level.light` and `level.weather` read what counts in the level and change it:

```gs2
function onNight() {
  level.light = 0.3;
  level.music = "crickets.ogg";
}
```

On the server this changes the level for everyone in it and for those who come later, until the level is loaded again. On the client it changes it for that player only. The later of the two counts. The file stays as it is.

On a map `level` is the whole map, for these as for everything else in scripts, so the three names read and change the map's [`defaults`](apm-maps.md#settings-of-a-map). A level or zone with a value of its own keeps it. A [zone](apm-maps.md#zones) can be changed by its name. Only on the client is `player.level` the single level the player is in, so `player.level.music` is what plays there. See [Level scripting](../reference/level-scripting.md).

## Named spots

A spot is a place of the level with a name, where links and scripts can send a player.

```
spot front_door x=30 y=12 dir=down
```

A link in another level leads to it with `at`:

```
link x=10 y=0 width=2 to="town.apx" at=front_door newx=30 newy=12
```

When the door moves, only the spot moves with it, and every link still leads to the door.

- `x` and `y` are the position of the player, as `newx` and `newy` are.
- `dir` is `up`, `left`, `down` or `right`, the way the player looks on arrival. Without it they keep looking the same way.
- The name has letters, digits, `_` and `-`. It is found in any case of its letters. Of two spots with one name the first counts.
- `newx` and `newy` count when the level has no such spot, which the server logs once, and when the link leads to an older level, which has no spots.

**In scripts** the level's name, a `#` and the spot's name lead to it, wherever a script warps:

```gs2
player.setlevel2("town.apx#front_door", 30, 12);
```

The two numbers are the position without the spot. `level.findspot("front_door")` gives the spot itself, with `name`, `x`, `y`, `dir` and `layer`. The server can move it for everyone until the level is loaded again; the file stays as it is. See [Level scripting](../reference/level-scripting.md).

## Named areas

An area gives a rectangle of the level a name. Scripts hear when a player enters or leaves it, on both sides, without a timer that compares positions:

```
area shop x=20 y=10 width=12 height=8
```

- A player is inside while the middle of their body is, 1.5 tiles right of and 2 tiles below their `x` and `y`.
- `width` and `height` are 1 without a value. An area ends at the edge of its level.
- Areas may lie over each other. A player can be in several at once.
- The name has letters, digits, `_` and `-`. It is found in any case of its letters. Of two areas with one name in a level the first counts for `findarea`.

```gs2
function onPlayerEntersArea(area) {
  if (area.name == "shop") player.chat = "Good morning!";
}

function onPlayerLeavesArea(area) {
  if (area.name == "shop") player.chat = "Goodbye!";
}
```

The events reach the player's weapons and the NPCs of the area's level. `level.findarea("shop")` gives the area, `player.areas` the ones a player is in. The server can move an area, change its size and switch it off, for everyone until the level is loaded again. See [Level scripting](../reference/level-scripting.md#areas-of-a-level).

## Names and classes of NPCs

```
npc guard x=30 y=12 image=guard.png class=npc_guard:
  function onCreated() {
    this.post = "gate";
  }
end
```

- The name is what `this.name` gives in the NPC's script. The server's scripts find the NPC by it with `level.findnpc("guard")`, and a client's `triggerserver("npc", "guard", …)` reaches it. Messages about its script name it too, after the level: `town.apx_guard`.
- `class` is a class of the server that the NPC joins when it is created. Many NPCs can share one script this way, and a change to the class reaches all of them. The NPC's own script comes first, and an `onCreated` in either one runs.
- An NPC with a class needs no script of its own. Then the line has no `:` and no `end`: `npc guard x=30 y=12 image=guard.png class=npc_guard`.
- The name has letters, digits, `_` and `-`. It is found in any case of its letters. Of two NPCs with one name in a level the first counts. A database NPC of the same name comes before it in `triggerserver`.
- When there is no such class, the NPC is there without it and the server says so to the staff who edit scripts: `The class npc_guard of the NPC town.apx_guard does not exist.`

## Notes

```
note "Mara: the bridge is not finished" x=12 y=5
```

A note is only for the level editor. The server skips it, never sends it to a player, and writes it back when it saves the level.

## Markers

From GameServer 1.0.171. A marker is a place or a rectangle with a type and data of your own, for the scripts of the server: where monsters appear, where rooms join, where something may not be.

```
marker monster_spawn x=12 y=8 monsters="bat,slime" max=3
marker socket north x=30 y=0 width=4 height=1 side=up
```

- The first word is the type; many markers can share one. The second is a name, which can be left out and need not be unique. Both have letters, digits, `_` and `-`.
- `x` and `y` are in tiles and may have a fraction. Without `width` and `height` the marker is a point, with them a rectangle of whole tiles, at least 1.
- Every other `key=value` is yours. Keys have letters, digits and `_`, and keep their case. A text with spaces stands in quotes, a line break in it is `\n`.
- Players are never told of markers: clients get nothing of them, not even when they ask for the level's file.
- `savelevel` keeps them. A level saved as `.nw` loses them, which the server logs.

Scripts find them with [`level.findmarkers`](../reference/level-scripting.md#markers-of-a-level).

## Tiles

A row of a layer is `x y tiles`: the position of its first tile and then two characters for each tile. The characters are `A` to `Z`, `a` to `z`, `0` to `9`, `+` and `/` for 0 to 63, and a tile's number is the first one times 64 plus the second. These are the same numbers as in the `BOARD` lines of an `.nw`.

- Layer 0 is the ground. A place no row names has the default tile.
- On layers above 0 the pair `//` is no tile. Rows without tiles and the empty ends of a row are left out, so a layer with one roof is a few short lines.
- Two rows may lie on the same line of the level. The later one counts where they overlap.

## Turned tiles

```
layer 0:
	12 7 HaHbHcHd
end
turns 0:
	12 7 0124
end
```

A row of `turns` is `x y digits`: the position of its first tile and then one digit for each tile of the layer with the same number.

| Digit | Turn |
| --- | --- |
| 0 | none |
| 1 | mirrored left to right |
| 2 | mirrored top to bottom |
| 4 | a quarter turn clockwise |

Sums combine them, and the quarter turn comes last: 5 is mirrored left to right and then turned. One corner of a wall serves all four directions this way.

- A turned tile is a wall, water or lava as the tile is that it is made of.
- Flowers do not move and bushes cannot be cut while they are turned: the game knows both by their usual picture.
- Digits on a place without a tile do nothing. Rows without a turned tile are left out.

**In scripts** a turned tile is its number plus 4096 for each step of the digit: tile 450 with the digit 5 is `450 + 5 * 4096`. `level.tiles[x, y]` gives that number and takes it. `tile % 4096` is the place in the tileset and `int(tile / 4096)` the digit.

## Tilesets

```
tileset tiles1.png
tileset winter.png id=2
tileset cave.png id=7 type=1
layer 1 tileset=2:
	12 7 HaHb
end
```

A level can use several tilesets, one for each layer. A layer without `tileset` has the first one, the line without an `id`. The numbers of the tiles stay the same, 0 to 4095 in every tileset.

- `type` says for each tileset which tiles are walls, water and so on.
- The name of a [tileset file](apt-tilesets.md) may stand in place of a picture: `tileset valley.apt`. Everything about the tiles then comes from that file, and `type` does not count.
- Which tileset counts for a layer, from first to last: the one its `tileset` names, what scripts load with [`loadtiledef`](apt-tilesets.md#in-scripts), the level's first one, the one of the [map](apm-maps.md#elements), what scripts set with `addtiledef`, the server's own. A number without a tileset is the same as none, and so is a tileset file that is missing or refused.
- `addtiledef2` still puts its picture over a part of the first tileset. The further ones are drawn as they are.

## Size

```
size 20 12
```

A small room has no empty space around it, and a long hall needs no map. Width and height are 1 to 1024 tiles.

- The view ends at the edge of the level, and players cannot walk past it. Links at the right and bottom edge lie on the last column and row, 19 and 11 here.
- Someone who is sent to a place beyond the edge arrives at the edge.
- Tiles beyond it are not read and not saved.
- `level.width` and `level.height` give the size on both sides.
- On a map every level keeps its 64 by 64 places. A level larger than that cannot be on a map.

**Larger than 64 by 64.** `hall.apx` with `size 120 40` is one file and one level. The server cuts it into parts of up to 64 by 64 tiles and sends each player the ones around them, as on a map:

- Links and warps name `hall.apx` and take positions in the whole level: `setlevel2("hall.apx", 100, 20)`. So do its named spots.
- `level.name` in scripts is `hall.apm`, the map the parts belong to. Their own names are `hall.0-0.apx`, `hall.1-0.apx` and so on, column and row counted from 0. None of these are files. A server that has a real file `hall.apm` plays that one, and `hall.apx` cannot be entered.
- Positions in scripts are tiles of the whole level. `savelevel` with the name of the level or of a part writes the tiles of all parts into `hall.apx`. Everything else in that file stays as it was.
- An area can lie over several parts. A roof with `fade=yes` fades in all of them.
- `heights:` are not used.

## Names and looks of layers

```
layer 1 name=roofs above=yes opacity=0.8 color=1,0.8,0.6 fade=yes:
	12 7 HaHb//Hd
end
```

| Value | Meaning | Without it |
| --- | --- | --- |
| `name` | Name of the layer for scripts, found in any case of its letters. Of two layers with one name the lower one counts | none |
| `above` | `yes`: the layer is drawn above players and NPCs, and its tiles stop neither movement nor light. A number above 0 does the same at that height, for levels with several floors; `yes` is height 1 | `no` |
| `opacity` | 0 (invisible) to 1 | 1 |
| `color` | Red, green and blue from 0 to 1, multiplied with the picture. `0.5,0.5,0.8` looks like night | `1,1,1` |
| `fade` | `yes`: the layer fades out while the player stands under one of its tiles and comes back afterwards. Only that player sees it fade | `no` |

- They work on layer 0 too. `layer 0 color=0.6,0.6,1:` makes the ground bluish.
- They need no tiles: `layer 2 name=bridge` alone is a layer that scripts fill later.
- On a map every level has its own. The colour of one level ends exactly at its edge.
- The whole layer fades, in the level the player is in. For houses that fade one by one, put their roofs on different layers.
- From an `.nw` a layer comes without any of this, and it is lost when the level is saved as one. A `.tmx` keeps name and opacity in both directions.

**In scripts** `level.findtilelayer("roofs")` gives the layer by its name and `level.tilelayers[1]` by its number. On the server, writing `red`, `green`, `blue`, `alpha` or `z2` (the height of `above`) changes the layer for everyone in the level and for those who come later, until the level is loaded again:

```gs2
function onSunset() {
  temp.roofs = level.findtilelayer("roofs");
  if (temp.roofs == null) return;
  temp.roofs.red = 1;
  temp.roofs.green = 0.7;
  temp.roofs.blue = 0.5;
}
```

More about it is in [Tile layers](../reference/tile-layers.md).

## Saving a level

The level keeps its format when the server or a script saves it (`savelevel`): `town.apx` is written as `.apx`, `town.nw` as `.nw`. Elements the server does not know are kept and written back at the end of the file. Of a level [larger than 64 by 64](#size) only the tiles are written.

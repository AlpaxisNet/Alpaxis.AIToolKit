# Maps (.apm)

The text format for maps made of levels, with zones, floors, marks on the map screen and settings for all levels. Client 7.031 or newer, and the server release that belongs to it. The rules for the first line, values, quotes and blocks are the same in [all Alpaxis formats](alpaxis-formats.md#rules-for-all-of-them).

- [The file](#the-file)
- [Rows and gaps](#rows-and-gaps)
- [Elements](#elements)
- [Floors](#floors)
- [Settings of a map](#settings-of-a-map)
- [Zones](#zones)
- [Marks on the map screen](#marks-on-the-map-screen)
- [Generated names](#generated-names)

## The file

```
APXMAP 1
size 3 2
minimap world_mini.png
levels:
	world_a-1.apx world_b-1.apx world_c-1.apx
	world_a-2.apx - world_c-2.apx
end
```

This map is three levels wide and two high, with a hole in the middle of its second row:

| | Column 1 | Column 2 | Column 3 |
| --- | --- | --- | --- |
| **Row 1** | `world_a-1.apx` | `world_b-1.apx` | `world_c-1.apx` |
| **Row 2** | `world_a-2.apx` | no level | `world_c-2.apx` |

## Rows and gaps

- Each line of `levels:` is one row, the first line the northernmost. The names go from west to east.
- **`-` is a gap: a place without a level.** It keeps the place, so the names after it stay in their columns. Without the `-` above, `world_c-2.apx` would move into column 2.
- A gap is not an empty level and names no file. Nothing is loaded, asked for or reported missing.
- `-` counts only as a whole word. The hyphen in `world_a-2.apx` is part of the name.
- Several gaps are several hyphens: `- - world_c-3.apx`.
- A line with fewer names than the map is wide ends in gaps. An empty line is a row of gaps, and so is every row that is missing at the end.
- Names beyond the width and lines beyond the height are left out.
- A name with a blank stands in quotes: `world_a-1.apx "old house.apx" -`.

A gap is what an empty name is in a `.gmap`. These two rows mean the same:

```
.apm    world_a-2.apx - world_c-2.apx
.gmap   "world_a-2.nw","","world_c-2.nw"
```

A map may hold `.apx` and `.nw` levels side by side, so a world can be moved over one level at a time.

## Elements

| Element | Meaning | Used by |
| --- | --- | --- |
| `size <width> <height>` | Size in levels, each at least 1. It may stand anywhere, and a map without it is refused | both |
| `levels:` | The names, as above | both |
| `levels floor=<number>:` | The names on another [floor](#floors) | both |
| `generated <name>` | Stands for the names of all levels, [below](#generated-names) | both |
| `defaults` | [Settings](#settings-of-a-map) for the levels that have none of their own | both |
| `zone <name>` | `from`, `to` and settings: a [zone](#zones) | both, the client from what the server tells it |
| `road <name>:`, `wall <name>:` | [Roads and walls](apx-levels.md#roads-and-walls) over the whole map, with positions in tiles from the corner of the map | both, the client from what the server tells it |
| `mark <name>` | `level`, `x`, `y` and `icon`: a [mark](#marks-on-the-map-screen) on the map screen | both, the client from what the server tells it |
| `image <file>` | Picture of the map | server |
| `minimap <file>` | Picture of the small map | both |
| `tileset <image>` | Tileset of the `.apx` levels that name none: a picture with its `type` as in a level, or a [tileset file](apt-tilesets.md) | both, the client from what the server tells it |
| `tilemap <file> [<file>]` | The map is one tile map, with a file of tile blocks if it has one | client |
| `loadall` | The server loads all levels at the start | server |
| `loadfirst:` | Names of the levels the server loads at the start | server |
| `noautomap` | The client draws no map pictures of its own | both |
| `terrain` | Generated ground: `seed`, `base`, `evenborders` (`true` or `false`), `height`, `chaos`, `levelheight`, `levelchaos` | both; the client uses `seed`, `levelheight` and `levelchaos` |
| `heightmap:` | Heights of the corners of the levels: `height + 1` rows of `width + 1` numbers | both |
| `seeds:` | A seed for each level: `height` rows of `width` whole numbers | both |
| `heights <level>:` | Nine rows of nine heights for one level | client |

The numbers of `heightmap:`, `seeds:` and `heights` are divided by blanks or commas.

## Floors

```
levels:
	world_a-1.apx world_b-1.apx
end
levels floor=1:
	tower.apx -
end
levels floor=-1:
	cave_a.apx cave_b.apx
end
```

Caves below and upper floors above have the same positions as the ground. `levels:` without a number is the ground, floor 0. Floors below it have negative numbers.

- Every floor has the size of the map. A place without a level is a gap.
- Players see and meet only those on their own floor. A link or a warp leads from one to another: `to=cave_a.apx`, or `setlevel2("world.-1.apm", x, y)` with the player's own `x` and `y` for the same place below.
- A floor is a map with a name of its own: `world.1.apm`, `world.-1.apm`. The server makes it from `world.apm`; it is not a file. The map option of the server needs only `world.apm`.
- `defaults`, `zone` and `tileset` count on every floor. A `mark` is shown on the floor its level is on. The pictures, `terrain` and the heights belong to the ground.
- `level.floor` gives the number on both sides.

## Settings of a map

```
defaults music=world.ogg light=1 weather=none
```

`defaults` takes the same values as the [`settings`](apx-levels.md#settings) of a level. They count in every `.apx` level of the map that does not say otherwise.

## Zones

A zone is a block of levels with a name:

```
zone "Dark Forest" from=2,3 to=5,6 music=forest.ogg weather=fog
```

- `from` and `to` are two opposite corners, each as column and row counted from 1. Both belong to the zone. This one is four levels wide and four high.
- Where zones overlap, the later one in the file counts. A small zone inside a large one is written after it.
- A zone takes the same values as `settings`. They come before the ones of the map.

**What counts in a level** is found for each value on its own: first the level's `settings`, then its zone, then the `defaults` of the map.

| | `music` | `light` | `weather` |
| --- | --- | --- | --- |
| Map: `defaults music=world.ogg light=0.9` | `world.ogg` | 0.9 | |
| Zone: `music=forest.ogg weather=fog` | `forest.ogg` | | `fog` |
| Level: `settings light=0.5` | | 0.5 | |
| **The level has** | `forest.ogg` | 0.5 | `fog` |

An `.nw` level on the map lies in its zone too, so the zone's name counts there. The settings do not: such a level looks and sounds as it always did.

**In scripts** `player.zone` is the name of the zone the player is in, empty outside of one, and `level.findzone("Dark Forest")` gives a zone to read or change. When a player comes into another zone, their weapons and the NPCs of the level get an event:

```gs2
function onZoneChanges(oldzone, newzone) {
  if (newzone != "") player.chat = "Welcome to " @ newzone;
}
```

See [Level scripting](../reference/level-scripting.md#zones-of-a-map).

## Marks on the map screen

A mark shows a place on the map screen of every player, such as a shop, a quest or a warp:

```
mark "Bank" level=world_b-2.apx x=20 y=30 icon=bank.png
```

- `x` and `y` are tiles in that `level`. A mark without a level, or with one that is not on the map, is not shown.
- The picture is centred on the place, with the name below it. One larger than 32 pixels is drawn smaller. Without an `icon`, or until the picture has arrived, a yellow pin points at the place.
- The name can be empty: `mark "" level=world_b-2.apx x=20 y=30 icon=bank.png` shows the picture alone.
- The marks lie under the heads of the players, in the order of the file.

**In scripts** `level.marks` has all marks of the map, and scripts can add, move and hide them: the server for everyone, a client for its own player. See [Level scripting](../reference/level-scripting.md#marks-on-the-map-screen).

## Generated names

`generated world_c-12.apx` gives every level a name made like this one. It counts only for a map without any name in `levels:`.

- The part in front is the map's own name when the level begins with it, otherwise what stands before the first `-` or `_`.
- The letters are the column: `a`, `b`, `c`. A map of 26 or more columns has two letters, `aa`, `ab`.
- The digits are the row, counted from 1, with zeros in front when the map has 10 rows or more.
- What stands between them stays, and so does the extension. Without one the levels are `.apx`.

A map `world.apm` of 2 by 1 levels with `generated world_b-1` has the levels `world_a-1.apx` and `world_b-1.apx`.

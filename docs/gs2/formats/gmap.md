# Gmaps: the `.gmap` file

A **gmap** joins many 64 x 64 [levels](nw-levels.md) into one big seamless world. The `.gmap` file is a small text file that gives the
size of the grid and the file name of the level in each cell. This page is the exact specification of the file as the Alpaxis server
and client read it, how positions map between the gmap and its member levels, what scripts see, and what a server needs. Back to the
[format index](README.md).

## At a glance

- A gmap is a grid of `WIDTH` columns x `HEIGHT` rows. **Each cell holds one level file** (64 x 64 tiles). The world is
  `WIDTH * 64` x `HEIGHT * 64` tiles.
- The file starts with the line **`GRMAP001`** and then has lines of the form `KEYWORD value`, plus block sections that end with their
  own end word (`LEVELNAMES` ... `LEVELNAMESEND`).
- The cells are listed **row by row, top row first, left to right** in the `LEVELNAMES` block, one grid row per line.
- A level knows nothing about the gmap that holds it: **no change to a `.nw` file is needed** to put it in a gmap. Neighbours are seamless:
  walking off an edge moves the player into the neighbouring cell.
- To scripts the whole gmap is **one level**, named after the gmap file (`world.gmap`), with positions in **gmap tiles** (`column * 64 +
  local x`).
- The server only treats a gmap as one when it is named in the server option **`gmaps`** (see [Server options](#server-options)).

## The file

### Encoding and line endings

Text. `LF` or `CRLF` line ends both work. Use plain ASCII for keywords and level names. Do not add a byte order mark (the server's reader
tolerates one; the client's first-line test was not checked against one, **unverified**). No trailing spaces on the end-word lines
(`LEVELNAMESEND` and the like): the server trims lines, the client compares them exactly.

### Line grammar

Both readers split every line into a **keyword** (the first word) and the **value** (the rest). The server splits on the first
**space** (tabs do not separate; a keyword followed by a tab is unknown), trims the pieces and skips blank lines. Keywords are
**upper case and case sensitive**. An unknown keyword is ignored by both readers. Block sections read whole lines up to their end word.

The two readers are not identical (the file is read by **both**: the server when it loads the map, and each client that is sent the
file). Write a file both can read.

| | Server | Client |
|---|---|---|
| Header | A line whose first word is `GRMAP001` somewhere in the file. Missing: the map fails (`Missing GRMAP001 header.`). | The **first line** must equal `GRMAP001`; otherwise the whole file is ignored. |
| Bad value of a known key | The map **fails to load**. | The key is ignored or takes 0. |
| Missing `WIDTH`/`HEIGHT` | Fails (`Missing positive WIDTH directive.` / `HEIGHT`). | Grid size 0. |
| Block missing its end word | Fails (`... section is missing ...`). | Reads to the end of the file. |
| Unknown keyword | Ignored. | Ignored. |

When the server cannot load a map it logs `Could not load map <name> from <path>: <reason>` and sends the same text to the RC chat as
`Server: Could not load map ...`. The map is not retried until the `.gmap` file changes. Read the RC chat after every change.

### Keys

`n` means a whole number, `x` a decimal, `name` a word with no spaces. A **block** key's end word is on a line of its own.

| Key | Value | Server | Client | Meaning |
|-----|-------|--------|--------|---------|
| `GRMAP001` | none | required | required first line | Header. |
| `WIDTH` | `n` > 0 | required | reads | Number of columns. Exactly one value on the line. |
| `HEIGHT` | `n` > 0 | required | reads | Number of rows. Exactly one value. |
| `LEVELNAMES` ... `LEVELNAMESEND` | block | reads | reads | The level file in each cell, see [below](#levelnames). Needs `WIDTH`/`HEIGHT` before it (server). |
| `GENERATED` | `name` | reads | reads | Builds the level names by pattern instead of listing them, see [GENERATED](#generated-names). Exactly one value. |
| `MAPIMG` | `name` | reads (value kept, no value allowed) | ignores | The overview picture of the gmap (`level.mapimage`). |
| `MINIMAPIMG` | `name` | reads (no value allowed) | reads | The mini map picture (`level.minimapimage`). |
| `NOAUTOMAPPING` | none | reads | reads | Turns off the client's automapping for this gmap (the client does not draw visited levels into per-cell pictures). Exact visual effect **unverified**. |
| `LOADFULLMAP` | none | reads | ignores | The server loads **every** level of the gmap when it loads the map (heavy on big gmaps). |
| `LOADATSTART` ... `LOADATSTARTEND` | block | reads | ignores | Level names (one or several per line, comma separated, quoted when needed) the server loads when it loads the map. Clears `LOADFULLMAP`. Needs its end word. |
| `GENSEED` | `n` >= 0 | reads | reads | Terrain: map seed. |
| `GENBASE` | `x` | reads | ignores | Terrain: base height. |
| `GENEVENBORDERS` | `true`/`false` | reads | ignores | Terrain: whether the edges between levels are evened. |
| `GENHEIGHT` | `x` | reads | ignores | Terrain: height deviation. |
| `GENCHAOS` | `x` | reads | ignores | Terrain: chaos of the map. |
| `LEVHEIGHT` | `x` | reads | reads | Terrain: height deviation inside a level. |
| `LEVCHAOS` | `x` | reads | reads | Terrain: chaos inside a level. |
| `HEIGHTMAP` ... `HEIGHTMAPEND` | block | reads | reads | Terrain corner heights: `(WIDTH + 1) * (HEIGHT + 1)` decimals, comma separated, row by row (`HEIGHT + 1` rows of `WIDTH + 1`). The server fails the map if fewer values than that are given. |
| `RANDOMSEEDS` ... `RANDOMSEEDSEND` | block | reads | reads | One whole-number seed per level (`WIDTH * HEIGHT`, comma separated, row by row). Needed when `HEIGHTMAP` is given: the server fails the map with fewer. |
| `HEIGHTS name` ... `HEIGHTSEND` | block | ignores (the body lines are ignored with it) | reads | Client: nine lines of nine heights for the level `name`. The server takes per-level heights from the level files' own [`HEIGHTS`](nw-levels.md#heights--heightsend). |
| `TILEMAP file [datablocks]` | 1 or 2 words | ignores | reads | Client only: the gmap is drawn from a tile-map file (XML, or a level file plus a datablocks file) instead of from levels. Advanced and **unverified**; not needed for ordinary gmaps. |

The terrain keys describe the optional 3D-style terrain heights of the world; ordinary 2D gmaps omit all of them. The numeric formulas that
turn them into heights are not documented here (**unverified**).

### `LEVELNAMES`

```
LEVELNAMES
"town_a.nw","town_b.nw","town_c.nw"
"town_d.nw","town_e.nw","town_f.nw"
LEVELNAMESEND
```

- **One line per grid row**, the first line being the **top** row (row 0). Within a line, the names go **left to right** (column 0
  first). Cell `(column, row)` is name number `row * WIDTH + column` counting from 0.
- A line is a **comma separated list**. A name may be written bare (`town_a.nw`) or in double quotes (`"town_a.nw"`). Quote a name that
  holds a space, a comma, a double quote or a backslash; inside quotes a backslash or a double quote is doubled (or written
  `\\` / `\"`). A `, ` (comma then space) is read as a comma. Always quote when in doubt: both readers accept it.
- **An empty cell** (no level there) is an empty name: `"town_a.nw","","town_c.nw"`. A cell with no file is allowed; the player cannot walk
  into it.
- **Each row must list exactly `WIDTH` names** (`""` for blanks). The server places names per line; the client reads all names as one flat
  list and splits it into rows by `WIDTH`. A short row shifts every cell after it **on the client only**, so the two disagree and players
  walk into the wrong levels.
- **No blank lines inside the block.** The server counts a blank line as a grid row (it skips it but advances); the client adds nothing, so
  rows slip. Extra names beyond `WIDTH` on a line and extra rows beyond `HEIGHT` are ignored by the server.
- Names are **file names**, matched case-insensitively and in lower case by the client. The server looks the file up by name in the
  world folders; a name that is not found leaves the cell empty without an error.
- A level file must be used in **one cell only**. Listing the same file twice, or a file that belongs to two gmaps, places it at only
  one position (**unverified which**).
- `LEVELNAMES` replaces any list `GENERATED` built on the client if it comes after it, and the other way round (the client applies keys
  in file order). On the server `GENERATED` only counts when `LEVELNAMES` gave no name at all.

### `GENERATED` names

`GENERATED <name>` lets you skip the list when the levels follow the classic pattern
`<prefix>_<column letters>-<row number>.nw`, for example `town_a-1.nw` for the top-left cell of the gmap `town.gmap`.

```
GRMAP001
WIDTH 3
HEIGHT 2
GENERATED town_c-2.nw
```

The value is, by convention, the name of the **last** level (bottom-right). The two readers derive the names from it differently but
agree on this shape:

- **Column letters:** `a` is column 0, `b` is 1, ... `z` is 25. With a grid 26 or more columns wide two letters are used, base 26 with
  `a` as zero: column 26 is `ba`, column 27 is `bb`. (Server: `floor(ln(WIDTH) / ln(26)) + 1` letters.)
- **Row number:** starts at **1** for the top row, zero padded to the width of `HEIGHT` (`01` ... `12` for a 10 to 99 row gmap, `001` for 100 or more).
- **Extension:** the server always makes `.nw` names in lower case. The client keeps the extension of the word after its first dot
  (use `.nw`).
- **Prefix and separators:**
  - Server: if the value starts with the gmap's file name without extension (`town` for `town.gmap`), that is the prefix, and the
    column separator is the text between the prefix and the first lower case letter (`_`), the row separator the text after the column
    letters up to the first digit (`-`). If it does not start with it, the prefix is the text before the first `-` or `_`. With no
    recognisable prefix the defaults are `<gmap name>_<letters>-<row>.nw`.
  - Client: the word is cut at its **first dot** (the part from the dot on is the extension) and the rest at its **first underscore**
    (what follows is dropped): `town_c-2.nw` gives the prefix `town` and names `town_a-1.nw` ... `town_c-2.nw`. The pattern is always
    `<prefix>_<letters>-<row><extension>`.
  - **A gmap whose name has an underscore breaks the client's rule** (`my_map_c-3.nw` gives the prefix `my`), while the server keeps `my_map`.
    List names with `LEVELNAMES` for such a gmap.
- On the client `GENERATED` is evaluated **at its line**, with the `WIDTH` and `HEIGHT` seen so far: put `WIDTH` and `HEIGHT` before it.
- A `GENERATED` gmap lists exactly the names the pattern gives; every cell has a name (the level file may still be missing).

### Terrain keys

`GENSEED`, `GENBASE`, `GENEVENBORDERS`, `GENHEIGHT`, `GENCHAOS`, `LEVHEIGHT`, `LEVCHAOS`, `HEIGHTMAP` and `RANDOMSEEDS` build terrain heights
for the world (each level gets a 65 x 65 grid of heights; a per-level `HEIGHTS` block in the level file overrides 81 of them). The
server throws away the map (fails) when a value is not a number (`GENSEED` and the seeds: not a whole number 0 or more), when `HEIGHTMAP`
has fewer than `(WIDTH + 1) * (HEIGHT + 1)` values, or when `RANDOMSEEDS` has fewer than `WIDTH * HEIGHT` values (the seed check only
applies when `HEIGHTMAP` is present). If you do not use terrain, leave all of these out.

## Member levels

- Each member is an ordinary `.nw` (or `.graal`/`.zelda`) level of 64 x 64 tiles. Nothing in the level marks it as a member.
- Make the edge tiles of neighbouring levels match (same ground at the seam) because the world is one picture to players. **Links at the
  seam are not needed**: the gmap crosses edges itself. Links at the edge that lead to a level of the same gmap are ignored by the
  server (they are the old way of joining levels); links to levels outside it still fire.
- Level NPCs in a member level see gmap coordinates in server-side scripts (see [Coordinates](#coordinates)) and
  `this.level.name.ends(".gmap")` is true on the server.
- A baddy in a member level is not sent to clients, since a gmap level does not show baddies (use NPCs).
- Levels are loaded when a player enters them or comes near (the 3 x 3 cells around the player); cells nobody is near are not simulated
  (a level NPC's timeout waits, option `holdidlelevelnpcs`). `LOADFULLMAP` and `LOADATSTART` load levels when the map loads.
- The member's level file name is the **only** link to the gmap: renaming the file means editing `LEVELNAMES`.
- The folder of a member is irrelevant: the server finds it by file name through the folder configuration.

## Coordinates

A cell `(column, row)` with `column` in `0` to `WIDTH - 1` and `row` in `0` to `HEIGHT - 1` holds the level in `LEVELNAMES` line `row`, name
`column`. All 64 x 64 tiles of it:

```
gmapTileX = column * 64 + localTileX          localTileX in 0 .. 63.99
gmapTileY = row    * 64 + localTileY
column    = int(gmapTileX / 64)
localTileX = gmapTileX - column * 64
pixelX     = gmapTileX * 16                   (1 tile = 16 pixels; 1 level = 1024 pixels)
```

(Use `int()`, not `floor`, in scripts: see the repository rules.) The server computes `column = floor(x / 64)`, so a negative gmap
position is the cell to the **west or north**.

| Quantity | Where | Notes |
|----------|-------|-------|
| `this.x`, `this.y` of an NPC, `player.x`, `player.y` | server-side scripts | **gmap tiles** on a gmap, not the level's local tile. Setting them past the edge of the level moves the object into the neighbour. |
| `level.width`, `level.height` | gmap object | `WIDTH * 64`, `HEIGHT * 64` tiles. |
| `level.name` | gmap object | the gmap's file name, for example `world.gmap`. |
| `player.level`, `this.level` | server-side scripts | the **gmap object** for any level of a served gmap, so `player.level.name == "world.gmap"`. Level NPCs of member files commonly test `this.level.name.ends(".gmap")`. |
| `findlevel("world.gmap")` | server-side scripts | the gmap object (only when served by `gmaps`). `findlevel("town_a.nw")` still gives the single level, with local coordinates. |
| Database NPC file | `LEVEL world.gmap`, `X`, `Y`, `MAPX`, `MAPY` | `X`, `Y` are the position **in the member level**, `MAPX`, `MAPY` the cell's column and row (written only when not 0). `MAPX * 64 + X` is the gmap position; a file with the gmap position in `X` and no `MAPX` lands in the same place. |
| `setlevel2("world.gmap", x, y)` and `npc.warpto("world.gmap", x, y)` | scripts | `x`, `y` in gmap tiles. |
| `LINK` to a gmap | in a level | `LINK world.gmap 4 3 2 1 140.5 90` puts the player at gmap tile (140.5, 90): `newx`, `newy` in gmap tiles. |
| Client side | `this.x` in an NPC's client part | the local level position and the gmap offset are separate; the client keeps a level's column and row as `gmaplevelx`/`gmaplevely` on the NPC and the player. **Unverified** here beyond the members the server sends (the level's column and row). |

Details:

- The column and row of a level, as the server stores them on every object of a member level, are **one byte each (0 to 255)**: a gmap
  of more than 256 columns or rows fails when an NPC is added to a level at column or row 256 or more. A hosted world runs a single gmap
  of 2,552 levels, so large grids work; stay at or under 256 per side. (The limit was not tried live.)
- `WIDTH * HEIGHT` must fit a 32-bit integer (the server checks it).
- A position that no cell holds (outside the grid, or a cell with no level file) stays on the gmap object itself at column 0, row 0, so
  `putnpc2` there still gives an NPC that no client sees.
- A trigger a client sends from a position past tile 64 reaches the NPCs of the neighbouring levels (3 x 3 cells around).
- Players, NPCs and the level's tiles on a gmap are served by the member **level**; a sword hit or `findareanpcs(x, y, w, h)` on the gmap
  object works in gmap tiles and finds NPCs of all loaded member levels.
- `level.tiles[x, y]` on the gmap object takes gmap tiles (the server describes it so); the 2026-11 notes of the server still list it as
  incomplete for a gmap, so test it before relying on it (see [TServerLevel](../reference/server-objects-level.md)). **Unverified.**

## Server options

In `config/serveroptions.txt` (a line `name = value`, `#` starts a comment, a list is comma separated):

| Option | Value | Meaning |
|--------|-------|---------|
| `gmaps` | `name,name2,...` | The gmaps the server serves, **with or without `.gmap`**, case ignored, folders ignored. Several `gmaps =` lines add up. **A gmap not named here is not a gmap for the scripts and the database NPCs** (`findlevel("x.gmap")` gives null). The server loads every gmap named here, with its level names, at the first level lookup. |
| `groupmaps` | `name,...` | Gmaps (full file names) of which each group of players gets its own copy of the levels. |
| `bigmap` | `levellist,image,x,y` | The classic big map; **do not set it together with `gmaps`**: the server warns and ignores the big-map packet. |
| `syncdistancex`, `syncdistancey` | tiles | How far players and world objects are sent to a player; on a gmap this decides which neighbouring levels a player hears. |
| `eventdistance` | tiles (default 64) | How far an event at a position of a map level reaches NPCs. |
| `holdidlelevelnpcs` | `true` (default) / `false` | Level NPCs of levels nobody is near wait (clocks stop) while no player is near. |
| `unloadinactiveleveltime` | seconds (default 600) | Time an empty loaded level stays in memory. |
| `savelevels`, `levelsautosave`, `savelevelsmessage` | booleans | Whether script changes to tiles are saved to the level files. `level.save(x, y)` on a gmap saves the member level that holds the gmap position. |

Folder configuration (`config/foldersconfig.txt`): the `.gmap` file and every level it names must be in a folder the file lists. The
default server's configuration already has `level *.nw`, `level *.gmap`, `level levels/*.nw`, `level levels/*.gmap` and `file *.gmap`
(`file` lets players download the `.gmap`, which the client needs). In a world with other folders, add the same lines for them.
The server finds the `.gmap` by its file name; there is no `.gmap` path option.

When a `.gmap` file changes (or is created), the server reloads its map and clears the "missing" memory for it.

The client receives the `.gmap` file **before** it first enters a level of the gmap, parses it (with its own, more lenient reader) and
keeps a 3 x 3 neighbourhood of levels around the player loaded; when the player's position leaves its own level toward a loaded
neighbour, the client asks the server to warp it there.

## Making a gmap, step by step

1. **Plan the grid.** Say 3 columns x 2 rows. World size: 192 x 128 tiles.
2. **Name the level files** so you can read the layout: `town_a-1.nw` (column a = 0, row 1 = top), `town_b-1.nw`, `town_c-1.nw`,
   `town_a-2.nw`, `town_b-2.nw`, `town_c-2.nw`. Lower case, unique in the world folder.
3. **Author each level** as a 64 x 64 [`.nw`](nw-levels.md) level. Draw edges so neighbours line up. No links are needed at the seams.
4. **Write `town.gmap`** (CRLF or LF):

   ```
   GRMAP001
   WIDTH 3
   HEIGHT 2
   LEVELNAMES
   "town_a-1.nw","town_b-1.nw","town_c-1.nw"
   "town_a-2.nw","town_b-2.nw","town_c-2.nw"
   LEVELNAMESEND
   ```

   or, using the pattern (the files are named exactly `town_<letter>-<row>.nw`):

   ```
   GRMAP001
   WIDTH 3
   HEIGHT 2
   GENERATED town_c-2.nw
   ```

   Optionally add `MINIMAPIMG town_mini.png` and/or `MAPIMG town.png` (image files the world must also hold).
5. **Put the files** (`town.gmap` and the six levels) in the world's level folder (for example `levels/`).
6. **Add the gmap to the options**: in `config/serveroptions.txt` write `gmaps = town` (or `town.gmap`, or add it to an existing list). The
   server reads options at start and when staff save or reload them in the RC.
7. **Warp in**: `setlevel2("town.gmap", 96, 64)` (gmap tile x = 96 = column 1, local x 32; y = 64 = row 1, local y 0), or make a level
   `LINK town.gmap ... newx newy`. Or warp the player to a member level (`town_b-1.nw`): while the gmap is served, the server places
   that level on it by name.
8. **Read the RC chat.** A map error shows as `Server: Could not load map ...`. The classic cause is a bad value or a missing end word.
   Fix the file and save: the server loads it again by itself.

## Authoring checklist

- First line `GRMAP001`; `WIDTH` and `HEIGHT` are positive whole numbers, one value each, **before** `LEVELNAMES` and `GENERATED`.
- Keywords upper case, separated from their value by **spaces** (not tabs).
- `LEVELNAMES` has exactly `HEIGHT` lines of exactly `WIDTH` quoted names (`""` for empty cells), no blank lines inside, ending with
  `LEVELNAMESEND` alone on its line; no trailing spaces.
- Every name is a file that exists in the world folders (case-insensitive), `.nw`/`.graal`/`.zelda`, each used once.
- Neighbouring edges match.
- `gmaps = <name>` is in the server options.
- If you use blocks (`LOADATSTART`, `HEIGHTMAP`, `RANDOMSEEDS`), each has its end word alone on a line.
- Check the RC chat after a change.

### Minimal gmap (one level)

```
GRMAP001
WIDTH 1
HEIGHT 1
LEVELNAMES
"inn.nw"
LEVELNAMESEND
```

### Complete example (4 x 3, with a hole, a minimap and a load list)

```
GRMAP001
WIDTH 4
HEIGHT 3
MINIMAPIMG realm_mini.png
LEVELNAMES
"realm_a-1.nw","realm_b-1.nw","realm_c-1.nw","realm_d-1.nw"
"realm_a-2.nw","realm_b-2.nw","","realm_d-2.nw"
"realm_a-3.nw","realm_b-3.nw","realm_c-3.nw","realm_d-3.nw"
LEVELNAMESEND
LOADATSTART
"realm_a-1.nw","realm_b-1.nw"
LOADATSTARTEND
```

Cell `(2, 1)` (third column, second row) has no level: gmap tiles x 128 to 191, y 64 to 127 are empty. In the server options: `gmaps = realm`.

### Script view (server side)

```gs2
function onCreated() {
  temp.map = findlevel("realm.gmap");        // null unless the option gmaps names it
  if (map == null) return;
  temp.cols = int(map.width / 64);           // 4
  temp.column = int(this.x / 64);            // which column this NPC stands in
  temp.localX = this.x - temp.column * 64;   // position inside its level
  echo(this.level.name);                     // "realm.gmap"
}
```

(`this.x` and `this.level` are described in [TServerNPC](../reference/server-objects-npc.md) and [TServerLevel](../reference/server-objects-level.md).)

## Traps

- **Not in `gmaps`.** The file loads and players can walk it, but scripts, database NPCs and `findlevel("x.gmap")` do not see it as one level.
- **`WIDTH`/`HEIGHT` after `LEVELNAMES`** (or after `GENERATED` on the client): the server throws, the client builds a wrong grid.
- **A short row, a blank line or a trailing space** inside `LEVELNAMES`: fine on the server, wrong cells on the client (or the reverse for
  a trailing space on `LEVELNAMESEND`).
- **A tab after a keyword**: the server does not see the keyword; the line is silently ignored.
- **`GENERATED` and underscores or dots in the gmap name**: the client and the server cut the value differently. Use `LEVELNAMES`.
- **A bad number in a terrain key**, a short `HEIGHTMAP` or `RANDOMSEEDS`: the server refuses the whole map (look at the RC chat).
- **Names are file names**: `"levels/a.nw"` is looked up as `a.nw`.
- **A level in two gmaps or twice in one**: only one position is kept.
- **More than 256 columns or rows**: unsupported by the stored byte of the level's column and row.
- **`bigmap` and `gmaps` together**: the big map is ignored.
- **A missing member file** is not an error: the cell is just empty.
- **The old big maps** (`bigmap`, `setmap`, `loadmap`) are a different system (a text list of levels and one image). A `.gmap` file has no
  image grid and needs no `loadmap` NPC; a level NPC that calls `loadmap` for a gmap is only an old-tool habit.

## Unverified

- Behaviour of a level that appears in two cells or in two gmaps (only the first match is placed).
- Whether the client's first-line check accepts a byte order mark.
- The exact on-screen effect of `NOAUTOMAPPING`, `MINIMAPIMG` and `MAPIMG`, and the file names the client's automapping writes.
- The terrain formulas behind `GEN*`, `LEV*`, `HEIGHTMAP` and `RANDOMSEEDS`.
- `TILEMAP` files.
- What happens past 256 columns or rows in a live world.
- Whether `startlevel` may name a `.gmap`.
- `level.tiles[x, y]` on the gmap object (see above).
- `player.levelname` of a player on a gmap.

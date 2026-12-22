# Level files: `.nw` (and `.graal`, `.zelda`, `.tmx`)

An Alpaxis level is a 64 x 64 tile board plus the things that stand on it: links, signs, chests, baddies and NPCs (with their scripts). The
text format `.nw` ("NW", header `GLEVNW01`) is the one to author by hand or by tool. This page is the exact specification the
Alpaxis server reads and writes. Back to the [format index](README.md); the scripting view of a loaded level is in
[TServerLevel](../reference/server-objects-level.md); levels that form a big world are joined by a [gmap](gmap.md).

## At a glance

- A level is **always 64 columns x 64 rows of 16 x 16 pixel tiles** (1024 x 1024 pixels). There is no other size in `.nw`.
- A tile is a number **0 to 4095**: the position of a 16 x 16 square in the tileset picture `pics1.png`. `2047` (`0x7FF`) is the
  transparent tile and is what every place of layer 0 holds until the file says otherwise.
- In `.nw` a tile is written as **2 characters** of the alphabet `A-Z a-z 0-9 + /` (12 bits: `high * 64 + low`), a row run at a time
  in `BOARD` lines.
- Everything else is a block or a line that starts with a **keyword**: `LINK`, `SIGN ... SIGNEND`, `CHEST`, `BADDY ... BADDYEND`,
  `NPC ... NPCEND`, `HEIGHTS ... HEIGHTSEND`.
- Positions of links, signs, chests, baddies and NPCs are in **tiles** (`0` to `63`, from the top-left corner of the level). The server
  turns an NPC's tile position into pixels with `* 16` when it loads the level.
- The server finds a level **by its file name only** (folder ignored, case ignored), so every level file name must be unique in the
  whole world folder.

## The level file family

The loader tells the format from the **first bytes of the file**, not from the extension (servers keep binary levels under `.nw` and
text levels under `.graal`). Only when the first bytes name no known format is the extension used (which then reports the problem).
Saving always goes by the extension of the file name.

| Extension | First bytes | Kind | Read | Written | Notes |
|-----------|-------------|------|------|---------|-------|
| `.nw` | `GLEVNW01` (after an optional UTF-8 byte order mark) | text | yes | yes | The format to author. Layers 0 to 255. |
| `.graal` | `GR-V1.00` to `GR-V1.03`, `GR-V1.05` | binary | yes | yes (`GR-V1.05`) | The classic Alpaxis level. `GR-V1.04` is **not** read by the server. |
| `.zelda` | `Z3-V1.03`, `Z3-V1.04` | binary | yes | yes (`Z3-V1.04`) | One layer, no NPCs, no chests. |
| `.tmx` | XML (Tiled map) | text | yes | yes | Server-side extra: see [Tiled `.tmx`](#tiled-tmx-levels). Not read by name sniffing. |

Because detection is by content, a level file the server cannot read fails with one of: `NW level file is missing the GLEVNW01
header.`, `Binary level file has an unsupported header.`, `Expected a Alpaxis level file but found header ...`, `Unsupported ... level
version ...`. A failed level is logged and the level does not load (a warp to it fails).

Saved levels are written by the same code: `savelevel`, `level.save(x, y)` and the RC write `.nw` as the format section below
shows, so a hand-written file is rewritten in the server's own layout the first time a script saves the level (see
[Traps](#traps)).

## The NW text format

### Encoding and line endings

- Read: each **line** is decoded as UTF-8 when its bytes are valid UTF-8, otherwise byte for byte as Latin-1 (Windows-1252 text from
  old servers is kept). A leading UTF-8 byte order mark is stripped. If any line is Latin-1 the whole file is written back as
  Latin-1; otherwise UTF-8, with the byte order mark if it had one. A file created by the server is UTF-8 without a byte order mark.
- Lines may end in `LF`, `CRLF` or a lone `CR`; both `LF` and `CRLF` are accepted. The sample level files in this repository use `CRLF`; a file the server writes uses the line ending of the machine the server runs on (`LF` on Linux). Keep the
  `CRLF` of an existing file when you edit it, so version-control diffs stay small; nothing else depends on it.
- The last line does not need a line ending.

### Parsing rules (what the loader does with each line)

1. The **first line**, trimmed, must be exactly `GLEVNW01` (case sensitive). Anything else is rejected with the header error above.
2. Every following line is trimmed (spaces and tabs at both ends). **Blank lines are skipped.**
3. The line is cut at its **first space**: the part before is the section word (case sensitive, upper case), the rest is its
   data. A line with no space is a section word without data.
4. The section word selects the reader: `BOARD`, `LINK`, `SIGN`, `CHEST`, `BADDY`, `NPC`, `HEIGHTS`.
5. **Any other section word is ignored silently** (no error, no warning): a comment is simply a line whose first word is not a
   keyword. Do not rely on this: put comments only inside script blocks (`//`).
6. Blocks (`SIGN`, `BADDY`, `NPC`, `HEIGHTS`) read the following lines, untrimmed, up to the line whose **trimmed** text equals the end
   word (`SIGNEND`, `BADDYEND`, `NPCEND`, `HEIGHTSEND`). If the end word never comes, the block runs to the end of the file. The end
   word must be alone on its line.
7. A line that is **malformed** (too few fields, a field that is no number, a value out of range) is **dropped without a message**. The
   level still loads. For `SIGN`, `BADDY` and `NPC` the block is still read to its end word so the script text is not mistaken for
   sections.
8. The **order** of sections does not matter for the result, except that links, signs and chests are numbered in file order
   (1, 2, 3 ...), baddies take the first free id from 1, and NPCs are created in file order.

### Coordinates and units

| Thing | Unit | Range | Notes |
|-------|------|-------|-------|
| Tile column `x`, row `y` of a `BOARD` run | tiles | 0 to 63 | Origin is the top-left tile of the level. |
| `LINK` rectangle `x y width height` | tiles | integers | Edges are inclusive when the server tests whether a player is in it. |
| `SIGN x y`, `CHEST x y` | tiles | integers (chests: 0 to 255) | |
| `BADDY x y` | tiles | decimals allowed, clamped to 0 to 63.5 | |
| `NPC image x y` | tiles | decimals allowed (`30.5`) | Pixels = tiles * 16. A new level NPC is 32 x 32 pixels until its script or image says otherwise. |
| Level size | tiles | exactly 64 x 64 | `1024 x 1024` pixels. |

### Tile numbers and the tileset

- The picture is `pics1.png`, **2048 x 512 pixels** (128 x 32 tiles of 16 x 16). A tile `id` (0 to 4095) is at pixel

  ```
  sourceX = ((id / 512) * 16 + (id % 16)) * 16        (integer division)
  sourceY = ((id % 512) / 16) * 16
  ```

  So ids 0 to 511 fill the first 16-tile-wide block (columns 0 to 15), ids 512 to 1023 the next block, and so on: 8 blocks of 16 x 32 tiles.
  Inside a block, ids run left to right, then down.
- `id 0` is the top-left tile of the picture, `id 2047` is the transparent tile (the last tile of the fourth block), `id 4095` the
  last tile of the picture.
- Which picture a level is drawn with is decided by the server/client tileset, not by the level file. The `.nw` format has no
  tileset line.
- The game also gives each tile a **type** (walls, water ...): see [Tile types](#tile-types).

### Tile encoding (2 characters per tile)

Alphabet, in order, index 0 to 63:

```
ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/
```

```
encode(id) = alphabet[(id >> 6) & 63] + alphabet[id & 63]      id in 0..4095
decode(c1 c2) = index(c1) * 64 + index(c2)
```

| Tile id | Characters | Meaning |
|---------|------------|---------|
| 0 | `AA` | first tile of `pics1.png` |
| 1 | `AB` | |
| 64 | `BA` | |
| 2047 (`0x7FF`) | `f/` | transparent (empty) tile |
| 4031 | `+/` | |
| 4095 (`0xFFF`) | `//` | "no tile" on layers above 0 (see below) |

A character outside the alphabet decodes to a **negative** index and gives a nonsense tile number: never write one. The server does not
validate it.

### `BOARD x y width layer data`

```
BOARD 0 12 64 0 AAABACAD...        (one row, 64 tiles = 128 data characters)
```

| Field | Meaning | Valid |
|-------|---------|-------|
| `x` | first tile column of the run | 0 to 63 |
| `y` | tile row | 0 to 63 |
| `width` | number of tiles in the run | 1 or more, and `x + width <= 64` |
| `layer` | tile layer index | 0 to 255 |
| `data` | `width * 2` characters | at least `width * 2` characters; extra characters at the end are ignored |

- One `BOARD` line is **one row** (height is always 1). A full level layer is 64 lines of `BOARD 0 y 64 layer ...`.
- Runs may start at any column and be any width (`BOARD 10 3 5 0 ...` sets five tiles). Runs of the same layer may overlap; the **later
  line wins**.
- The tile data is the rest of the line after the fourth space. Because the line is trimmed, no trailing space is needed or kept.
- A line that fails any check (field count other than 5 after splitting, a field that is no integer, `x`/`y` outside 0..63,
  `x + width > 64`, `layer` outside 0..255, or too little data) is **ignored whole**, leaving those tiles as they were.
- **Layer 0** starts with every one of the 4096 places set to `0x7FF` (transparent). A missing `BOARD` line therefore leaves
  transparent tiles, which draw as nothing, not as a default floor.
- **Layers 1 to 255** start empty (no tile at all). In a layer above 0 the value `0xFFF` (`//`) is read as "no tile here". Tiles
  of an upper layer that you do not write stay empty. The server saves an upper layer as several `BOARD` lines per row, skipping the
  empty places.
- A level with only the header and no `BOARD` line is valid: it is 4096 transparent tiles.

### `LINK destination x y width height newx newy`

```
LINK town.nw 31 63 2 1 playerx 1
```

A rectangle on this level that warps the player. Exactly the last six words are fields; everything before them (joined with single
spaces) is the destination, so the destination could contain spaces (do not).

| Field | Meaning |
|-------|---------|
| `destination` | the level file name to go to (for example `town.nw`), or a gmap file name (`world.gmap`: then `newx`/`newy` are in the gmap's tiles, see [gmaps](gmap.md#coordinates)). The client reduces it to a file name in lower case. |
| `x y width height` | the rectangle, in tiles of this level. Integers, else the line is dropped. NW does not check `width`/`height` for being above 0. |
| `newx newy` | where the player appears, in tiles of the destination. Each is a **text**: a number (`31`, `12.5`), `playerx` / `playery` (keep the player's own coordinate), `playerx+3`, `playery-2.5` (the player's coordinate plus or minus tiles), or the exact value `-1` (keep the player's coordinate). Text that is no number gives `-1`. |

- At least 7 words are needed after `LINK`; fewer drops the line.
- **A `LINK` line inside an `NPC ... NPCEND` block is a link of the level, not a line of the script** (a line whose trimmed text is
  `LINK` or starts with `LINK `). This is how old tools stored door links; it is taken out of the script text.
- A link to a level the server does not have leads nowhere (the client is told the warp failed).
- With the server option `clientsidelinks` off (default) the **server** finds the link a player walks into; with it on the client
  does.
- On a gmap the server leaves alone links shaped like the seam to a neighbour (a 1-tile-wide link on the level edge, keeping the other
  coordinate with `playerx`/`playery`) when they lead to a level of the same gmap: the gmap crosses those itself. The same shape to
  a level outside the gmap is a real exit.

### `SIGN x y` ... `SIGNEND`

```
SIGN 24 12
Welcome to town.
Mind the gate.
SIGNEND
```

- `x y`: two integers (tiles). Any other word count or a non-integer drops the sign (its text lines are still consumed).
- The lines between are the text, joined with line feeds. A sign with no lines has empty text.
- A sign shows when a player **faces up**, stands at exactly the sign's pixel row (`y * 16`) and its x is from 1.5 tiles left of the
  sign to 0.5 tile right of it (server-side signs, option `clientsidesigns` off). The text is sent as chat with each line feed turned
  into `#b`.
- Signs are numbered in file order from 1.
- In the binary formats the text is stored in a compact code; in `.nw` it is plain text. Text codes that signs accept
  (`#A #B #X #Y #u #d #l #r #h #x #y #z ## #4 #.`) are handled by the binary encoder only; their meaning is **unverified** here.

### `CHEST x y item signindex`

```
CHEST 20 24 greenrupee 0
```

Four words (more are ignored). `x`, `y` and `signindex` are whole numbers 0 to 255 (a bigger number or a non-number drops the line).
`item` is one of these names, **case-insensitive**, written lower case by the server; an unknown name drops the chest:

| Number | Name | Number | Name | Number | Name |
|--------|------|--------|------|--------|------|
| 0 | `greenrupee` | 9 | `shield` | 18 | `lizardsword` |
| 1 | `bluerupee` | 10 | `sword` | 19 | `goldrupee` |
| 2 | `redrupee` | 11 | `fullheart` | 20 | `fireball` |
| 3 | `bombs` | 12 | `superbomb` | 21 | `fireblast` |
| 4 | `darts` | 13 | `battleaxe` | 22 | `nukeshot` |
| 5 | `heart` | 14 | `goldensword` | 23 | `joltbomb` |
| 6 | `glove1` | 15 | `mirrorshield` | 24 | `spinattack` |
| 7 | `bow` | 16 | `glove2` | | |
| 8 | `bomb` | 17 | `lizardshield` | | |

`signindex` is the number the chest carries for the message it shows when opened; which sign it points to (a 0-based or 1-based
index into the level's signs) is **unverified**. Use `0` when unsure.

### `BADDY x y type` ... `BADDYEND`

```
BADDY 12 20 2
You shall not pass!
Ouch!
Take this!
BADDYEND
```

- The `BADDY` line must have exactly **3 words**: `x` and `y` (tiles, decimals allowed, clamped to 0 to 63.5) and `type` (0 to
  255; a type of 10 or more becomes 0). Otherwise the block is read and dropped.
- Types 0 to 9 and their classic images: 0 `baddygray.png`, 1 `baddyblue.png`, 2 `baddyred.png`, 3 `baddyblue.png`, 4
  `baddygray.png` (swamp shooter), 5 `baddyhare.png` (hare, jumps), 6 `baddyoctopus.png`, 7 `baddygold.png`, 8 `baddylizardon.png`, 9
  `baddydragon.png`.
- Lines between the line and `BADDYEND` are the **verses** (what the baddy says): line 1 when it sees a player, line 2 when hurt,
  line 3 when it attacks. At most the first 3 lines are kept, each cut to 255 characters. Fewer lines leave the rest empty.
- A level holds at most **50 baddies**; further ones are dropped.
- Baddies are **not** sent to the client for a level that is part of a gmap.

### `NPC image x y` ... `NPCEND`

```
NPC door.png 30 12
//#CLIENTSIDE
function onCreated() {
  setshape(1, 32, 32);
}
NPCEND
```

- The `NPC` line is `NPC <image> <x> <y>`: the **last two words** are the position in tiles (numbers, decimals allowed), everything
  before them is the image file name (spaces allowed inside). **`-`** means no image. A line with fewer than 3 words after `NPC`, or
  whose last two words are not numbers, drops the NPC (the block is still read).
- The NPC is created at `x * 16, y * 16` **pixels**, with size 32 x 32, no name, and the image given (`-` becomes none). It is a *level
  NPC* (stored in the level file).
- The lines up to `NPCEND` are its **script**: joined with line feeds, plus one final line feed when the script is not empty.
  Carriage returns are removed. Indentation and blank lines are kept. A script line whose trimmed text is `NPCEND` ends the block, so
  that word must never appear alone on a line of a script.
- The script is a normal GS2 NPC script. **`//#CLIENTSIDE`** splits it: the text before runs on the server, the text after is sent to
  the clients. The marker must be the first line comment that starts with `//#CLIENTSIDE`; one inside a string or a `/* */` comment
  does not count, and spaces before it do not matter. With no marker the whole script runs on the server. See
  [server and client side](../basics/server-client.md) and [TServerNPC](../reference/server-objects-npc.md).
- An NPC with an empty script and an image is still a valid NPC (a plain picture).
- A script that begins with `singleplayer` (the first word of the script, or on a line of its own in the first 100 characters) makes the
  whole level singleplayer: each player gets their own copy of the level.
- On a gmap, the NPC's `x`/`y` in server-side scripts are **gmap tiles**, not the local position in the file (see
  [gmaps](gmap.md#coordinates)).

### `HEIGHTS` ... `HEIGHTSEND`

```
HEIGHTS
0,0,0,0,0,0,0,0,0
...                         (9 lines of 9 numbers)
HEIGHTSEND
```

Terrain heights for a 3D-style level: a 9 x 9 grid of corner heights. Values may be separated by commas and/or line feeds; they are
decimals. If the block does not hold **exactly 81** numbers it is ignored. Most levels have no `HEIGHTS`.

### Order the server writes

Header; `BOARD` for each layer in increasing layer number (layer 0 as 64 full rows, upper layers in runs); then every `LINK`, `SIGN`, `CHEST`, `BADDY`, `NPC` in
that order, then `HEIGHTS` if the level has 81 heights. It writes decimals with a dot, no thousands separators, and only level NPCs
(never database NPCs or NPCs put by scripts). Anything not listed (comments, unknown lines, the exact text layout, `LINK` lines that
were inside an NPC block) is not preserved when a level is saved by the server.

### What the loader rejects or ignores

| Situation | Result |
|-----------|--------|
| First line not `GLEVNW01` | The whole file is rejected. |
| Unknown section word, stray `NPCEND`, text outside blocks | Ignored silently. |
| Malformed `BOARD`, `LINK`, `CHEST`, `BADDY`, `SIGN`, `NPC` line | That line (and for blocks, its body) is dropped silently; the rest of the level loads. |
| `BOARD` with `x + width > 64`, short data, layer > 255 | The line is dropped. |
| More than 50 baddies | The extras are dropped. |
| `CHEST` with an unknown item | Dropped. |
| `HEIGHTS` not holding 81 numbers | Ignored. |
| Block end word missing | The block runs to the end of the file (everything after it is swallowed). |
| A level of an unknown extension | `Level file extension '...' is not supported.` |

## Tile types

Each tile id has a **type** that drives walking and swimming. The server uses its own file `tiletypes0.dat` (exactly 4096 bytes, one per
tile id) when the world has one, otherwise the default table for tileset 0 (the same as the client's). Scripts read it with `level.tiletype` / `onwall` / `onwater`.

| Type | Name | Effect |
|------|------|--------|
| 0 | non-blocking | walkable |
| 2 | hurt underground | |
| 3 | chair | |
| 4 | bed (upper half) | blocks walking |
| 5 | bed (lower half) | |
| 6 | swamp | |
| 7 | lava swamp | |
| 8 | near water | |
| 11 | water | `onwater` is true |
| 12 | lava | counts as water for `onwater` |
| 20 | throw-through | blocks walking, thrown objects pass |
| 21 | jump stone | blocks walking |
| 22 | blocking | wall |

- `onwall` is true for type 20 or more, and for type 4. A tile id outside the table, or no tile, counts as a wall.
- In the default table of 4096 tiles: 812 tiles are type 0 (including ids 0, 1 and 2047), 2916 are type 22, 129 are type 20, 67 are type 12, 47 are type 11,
  40 are type 3, 30 are type 8, 18 are type 21, and a few are 2, 4, 5, 6, 7 or 9. Do not rely on a single id from memory: call `tiletype` on the running server.
- **The client's walking collision looks at every layer**, from 0 up to the first raised one: a blocking tile on an upper layer stops the player. Its `tiletype` reads layer 0 only. The server's `onwall` is asked per layer.
- **Tileset types 1 and 2 (`addtiledef(..., 1)`) have another table on the client**, in rectangles; type 5 makes every tile walkable. The server has no such table and always answers with the one for type 0. See [Tileset types 0 and 1](../../tools/tilesets.md#tileset-types-0-and-1).

## Binary `.graal` and `.zelda`

These are read and written by the server but you should author `.nw`. Layout, all multi-byte structures in order:

1. **Header**, 8 ASCII bytes: `GR-V1.05` (`.graal`) or `Z3-V1.04` (`.zelda`) when written. Readable versions: `GR-V1.00`, `GR-V1.01`,
   `GR-V1.02`, `GR-V1.03`, `GR-V1.05`, `Z3-V1.03`, `Z3-V1.04`.
2. **Layer count** (only `GR-V1.05`): one byte, `count + 32`, followed by 4 bytes (written as 32, 32, 32, 32; skipped when read). Other
   versions have one layer.
3. **Tiles**, per layer: exactly 64 x 64 = 4096 tile codes, row by row, packed little-endian bit by bit (the lowest bits of the first
   code in the first byte) with **13 bits per code** (`GR-V1.02`, `GR-V1.03`, `GR-V1.05`) or **12 bits per code** (`GR-V1.00`,
   `GR-V1.01`, `Z3-*`). The writer stores each tile as one code with no compression; a layer is 6656 bytes at 13 bits. The reader also
   understands the run codes: a code with bit `0x1000` (13-bit) or `0x0800` (12-bit) set is a control: its low 8 bits are a repeat count,
   and bit `0x100` makes the next two tile codes alternate (first, second, first, second ...) that many times; otherwise the next
   tile repeats that many times. Tile codes are the same ids as in `.nw`; for layers above 0 the code `0xFFF` means "no tile". A layer's
   empty value is `0x7FF` on layer 0 and `0xFFF` above. Zelda levels cannot hold ids above `0x7FF`; Alpaxis ids go to `0xFFF`.
4. **Links**, one text line each: `destination x y width height newx newy`, ended with a line that is `#` (or empty).
5. **Baddies**, each: 3 raw bytes `x y type` (whole tiles), then one text line of verses separated by `\` (up to 3). The list ends with
   the bytes `FF FF FF` and a line end. (Zelda: verses only from `Z3-V1.04`.)
6. **NPCs** (`.graal` only), each a line: byte `x + 32`, byte `y + 32`, then `image#script` with every line break of the script written
   as `§`. The list ends with a line `#`. The image is empty or `-` for none.
7. **Chests** (`.graal`, from `GR-V1.01`), each a line: bytes `x + 32`, `y + 32`, `item + 32`, `signindex + 32`. Ends with `#`.
8. **Signs**, each a line: bytes `x + 32`, `y + 32`, then the text in the sign code (each code byte also `+ 32`). The file ends with an
   empty line.

Text lines end in `LF` (a `CR` is dropped on read) and use Latin-1. `.zelda` holds links, baddies and signs only; NPCs and chests of a
level written as `.zelda` are lost (the server warns). A `.zelda` file whose bytes say `GR-` (the old 1.39 to 1.41 clients saved `.zelda`
as `.graal`) is read as Alpaxis.

## Tiled `.tmx` levels

A `.tmx` file (Tiled map editor XML) is also a level for the server, mainly for tooling and for levels larger than 64 x 64. It is not
sniffed by content: the extension must be `.tmx`. Map tile size and map size come from the XML, and tile ids are Tiled `gid`s (the
server subtracts the tileset's `firstgid`). Objects are read from object layers by their **`type`** (case-insensitive):

| Object type | Properties and fields used |
|-------------|----------------------------|
| `link` | custom properties `destination`, `newx`, `newy`; rectangle `x y width height` in **pixels** (floor/ceil to tiles) |
| `sign` | the object's `<text>`; `x y` in pixels |
| `chest` | properties `item` (a chest name above; unknown becomes `greenrupee`), `signindex` (default 0) |
| `baddy` | properties `type`, `verses` (verses separated by `\`) |
| `npc` | `name`, properties `image` and `script`; `x y width height` in **pixels** (size 32 when 0) |

The map property `graal.heights` holds the 81 terrain heights, comma separated. External `.tsx` tilesets must live inside the world's content
folder (a path that leaves it, or an absolute path, is refused). Converting a `.tmx` to `.nw` flattens tilesets (a tile from a second tileset is
stored with the first tileset's numbering and a warning), crops to 64 x 64, drops image layers and offsets, and omits layers above 255.
Everything else about `.tmx` is unverified here.

## Writing a level by hand: authoring checklist

1. Pick a file name: lower case, no spaces, unique in the whole world folder, extension `.nw` (for example `town_inn.nw`).
2. Put it in a folder the world's `config/foldersconfig.txt` lists with a `level` line (the default has `level *.nw` and
   `level levels/*.nw`). The server reads that file at start and when staff change it; a level in an unlisted folder is not found.
3. Line 1 is `GLEVNW01`.
4. Write layer 0: 64 lines `BOARD 0 y 64 0 <128 characters>` for `y = 0 ... 63` (or fewer runs; unwritten places stay transparent).
   Compute each tile with the 2-character encoding above.
5. Add `LINK` lines for every exit, with the destination file name and arrival position in the destination's tiles.
6. Add `SIGN`/`CHEST`/`BADDY`/`NPC` blocks as needed. Put each block end word alone on its line.
7. For each NPC: image name or `-`, tile position, script. Put server logic first, then `//#CLIENTSIDE`, then client logic.
8. Save as UTF-8 (or Latin-1 for old text); `LF` or `CRLF` both work.
9. Check the result with the validator below, load the level with a test warp and read RC chat for script errors.

### Minimal valid level

```
GLEVNW01
```

Four thousand ninety-six transparent tiles, nothing else. A level you can actually stand in needs tiles:

```
GLEVNW01
BOARD 0 0 2 0 AAAB
```

(two tiles in the top-left corner, the other 4094 stay transparent).

### A small complete level

Floor of tile 0, a door link, a sign, a chest, a baddy and an NPC. Only row 0 of the floor is written out here (64 tiles of `AA` =
128 `A` characters); a real file repeats the `BOARD` line for `y` = 1 to 63 (the Python script below generates them):

```
GLEVNW01
BOARD 0 0 64 0 AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA
LINK town.nw 31 63 2 1 playerx 1
SIGN 24 12
Welcome to the inn.
SIGNEND
CHEST 20 24 greenrupee 0
BADDY 12 20 2
Who goes there?
Ouch!
Take this!
BADDYEND
NPC - 30 30
//#CLIENTSIDE
function onCreated() {
  message("hello");
}
NPCEND
```

### Generate and check a level with Python

This script writes the 64 rows, any extra lines you pass, and checks the file with the rules of this page. It was run against the
rules above, but it is a convenience copy: the server's reader is the reference.

```python
B64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/"

def enc(tile):                      # tile id 0..4095 -> 2 characters
    assert 0 <= tile <= 4095
    return B64[tile >> 6] + B64[tile & 63]

def dec(pair):                      # 2 characters -> tile id
    return (B64.index(pair[0]) << 6) + B64.index(pair[1])

def board(grid, layer=0):           # grid[y][x] = tile id, or None for "no tile" (upper layers)
    lines = []
    for y in range(64):
        x = 0
        while x < 64:
            if grid[y][x] is None:
                x += 1
                continue
            start = x
            while x < 64 and grid[y][x] is not None:
                x += 1
            data = "".join(enc(t) for t in grid[y][start:x])
            lines.append(f"BOARD {start} {y} {x - start} {layer} {data}")
    return lines

def level(grid, extra=()):
    return "\r\n".join(["GLEVNW01", *board(grid), *extra]) + "\r\n"

def check(text):                    # mirrors the server's reader
    problems, rows = [], text.splitlines()
    if not rows or rows[0].strip() != "GLEVNW01":
        return ["first line must be GLEVNW01"]
    i = 1
    while i < len(rows):
        word, _, rest = rows[i].strip().partition(" ")
        end = {"SIGN": "SIGNEND", "BADDY": "BADDYEND", "NPC": "NPCEND", "HEIGHTS": "HEIGHTSEND"}.get(word)
        if word == "BOARD":
            p = rest.split(None, 4)
            if len(p) != 5:
                problems.append(f"line {i+1}: BOARD needs 5 fields")
            else:
                x, y, w, l = map(int, p[:4])
                if not (0 <= x <= 63 and 0 <= y <= 63 and w > 0 and x + w <= 64 and 0 <= l <= 255 and len(p[4]) >= 2 * w):
                    problems.append(f"line {i+1}: BOARD out of range or data too short")
        if end:
            while i + 1 < len(rows) and rows[i + 1].strip() != end:
                i += 1
            if i + 1 >= len(rows):
                problems.append(f"{word} without {end}")
            i += 1
        i += 1
    return problems

grid = [[0] * 64 for _ in range(64)]
text = level(grid, ["LINK town.nw 31 63 2 1 playerx 1", "SIGN 10 10", "Hello", "SIGNEND", "CHEST 20 20 greenrupee 0"])
print(check(text) or "ok")
open("inn.nw", "w", newline="").write(text)
```

## Traps

- **Silent drops.** A wrong `BOARD` line, `LINK` with too few words or a chest with a misspelled item vanish with no error. After editing, load
  the level and look at it, or run the checker.
- **`x + width` must be 64 or less.** `BOARD 60 0 8 0 ...` is dropped whole, not clipped.
- **Missing floor is transparent, not grass.** Unwritten layer 0 tiles are `0x7FF`.
- **Tile numbers are not Alpaxis "A/B/C" letters.** They are 12-bit numbers written in 2 characters with the order `A-Z a-z 0-9 + /`.
  `AA` is tile 0, `f/` is 2047, `//` is 4095.
- **A script line that is only `NPCEND`** (or `SIGNEND`, `BADDYEND`, `HEIGHTSEND`) ends the block early, and the rest of the script is read as
  top-level lines and ignored. Keep those words out of scripts.
- **A script line starting with `LINK `** inside an NPC block is removed from the script and added as a level link.
- **`//#CLIENTSIDE` in a string or `/* */`** does not split the script; spaces before the marker are fine.
- **NPC `x y` are tiles in the file** but pixels in scripts (`this.x` is tiles on a normal level and gmap-tiles on a gmap, `this.pixelx`
  are pixels). `NPC door.png 30 12` is pixel (480, 192).
- **Level names are file names.** `findlevel("a/b/town.nw")` uses `town.nw`. Two files with the same name in different folders collide.
- **The server rewrites the file on save.** `savelevel` and RC saves write the server's layout: comments outside scripts, unknown
  lines, a `LINK` that was inside an NPC block and the order of sections are lost, and the line ending becomes the server's.
- **Blocks without an end word swallow the rest of the file.**
- **More than 64 x 64.** `.nw` cannot hold it; a larger Tiled level is cropped on export to `.nw`. Use a [gmap](gmap.md) to join levels.
- **A `BOARD` run holds one row.** There is no height field; do not write `BOARD x y w h layer`.

## Unverified

- The meaning and draw order of layers above 0 in the client (the file format and server accept 0 to 255).
- The `signindex` target of a chest.
- The sign `#` codes beyond what the binary encoder lists.
- Everything about `.tmx` beyond the properties listed.
- How a Latin-1 level behaves when it contains characters above U+00FF (the server writes it as UTF-8).

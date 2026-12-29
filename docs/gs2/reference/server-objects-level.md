# TServerLevel: `level`, Gmaps, Tiles, Signs, Chests and Links

Members of a level as a **server-side** script sees it. Back to the [overview](server-objects.md).

## Getting a level

```gs2
temp.l = findlevel("town.nw");        // loads the level when needed; null when it does not exist
temp.g = findlevel("world.gmap");     // a gmap is ONE level for scripts
temp.mine = player.level;             // the player's level
temp.mine2 = this.level;              // an NPC's level (null for weapons)
```

- A gmap is **one level** to scripts: `player.level` is the gmap object, positions are in gmap tiles (`column * 64 + local x`), and `level.npcs`/`level.players` list everything on the gmap. Only gmaps named in the server option `gmaps` are levels.
- `findlevel("part.nw")` with a **part** of a gmap gives that part alone: its own 64×64 tiles, `width` and `height`, with positions counted from its own corner. The gmap object is not changed by that.
- `findlevel` also takes a level object and finds that level again.
- `findlevel` of a `.json` name loads an Alpaxis 3D scene.
- An empty or blank name gives `null`. The file name part of the argument is used (a path is cut to its file name).
- A level can be unloaded when no player is in it; do not keep it for long. Re-find it.

## Properties

| Member | Kind | Notes |
|--------|------|-------|
| `name` | R | level name (the gmap's name on a gmap) |
| `width`, `height` | R | level size in tiles |
| `mapname` | R | the gmap's name, or empty |
| `mapimage`, `minimapimage` | R | gmap images (`minimapimage` only for a gmap) |
| `players` | R | array of players, ordered by id (on a gmap: all its levels) |
| `npcs` | R | collection of NPCs, ordered by id; `add(x, y, script)` creates an NPC |
| `signs` | R | collection of signs; `add(x, y, text)` |
| `chests` | R | collection of chests; `add(x, y, itemType, signIndex)` |
| `links` | R | collection of links; `add(dest, x, y, w, h, newX, newY)` |
| `board` | RW array | 4096 tile ids, index `x + y * 64` |
| `tiles` | RW | `level.tiles[x, y]` (**x first**) |
| `tilelayers` | R array | tile layer objects, see [below](#tile-layers) |
| `tilelayercount` | RW | 1..100; setting it adds or removes layers |
| `issparringzone` | R | |
| `isjail` | R | true when the level is in the server option `jaillevels` |
| `issingleplayer` | R | |
| `isnopkzone` | RW | whether players may not hurt each other |

Tile writes: the value can be a number or a numeric text; the tile id is the value cast to a 16-bit signed number. A write on layer 0 is sent to the players in the level; on a gmap also to those in the eight parts around the changed one, who can see it.

## Collections

`level.npcs`, `signs`, `chests`, `links` are script collections with these members:

| Member | Behaviour |
|--------|-----------|
| `add(values...)` | adds an entry; the arguments are per collection (see the table above) |
| `remove(index)` | removes by **index**; the argument must be a finite number, otherwise it returns `false`. For `npcs` the NPC is deleted |

Sign members: `text` (RW), `x`, `y` (RW, tiles). Chest: `x`, `y` (bytes), `itemtype`, `signid` (a byte). Link: `destlevel` (R), `newlevel` (RW), `x`, `y`, `width`, `height` (the link area in tiles), `newx`, `newy` (text: a position or a relative expression like `playerx`).

## Positions and collisions

All numeric arguments pass the usual conversion; a wrong argument count or a non-finite number gives the **failure value** given in each row.

| Function | Returns | Behaviour |
|----------|---------|-----------|
| `tiletype(x, y)` | number | tile type; `22` (blocking) outside the level and on bad arguments |
| `onwall(x, y)` | boolean | tiles. Counts blocking NPCs (not the asker), chests (2x2 tiles) and players (2x2 at +0.5, +1, unless the asker called `noplayeronwall`; paused/dead players and no-PK levels are not counted), else the tile at `int(x), int(y)`. Bombs are not counted |
| `onwall2(x, y, w, h)` | boolean | as `onwall` with a size |
| `onwallpath(x, y, w, h, dx, dy)` | boolean | walks the path every half tile, at most 512 tiles of way |
| `onwater(x, y)` | boolean | water **or lava**; `false` on bad arguments |
| `onwater2(x, y, w, h)` | boolean | column by column in one-tile steps, **the far edges are not tested** |
| `onwaterpath(...)` | boolean | the path walked every half tile (at most 1024 steps) |
| `testnpc(x, y)` | number | index in `level.npcs` of the NPC that blocks at the position, or `-1` |
| `findareaplayers(x, y, w, h)` | array | players whose box overlaps the rectangle, ordered by id; empty on bad arguments |
| `findareanpcs(x, y, w, h)` | array | **visible** NPCs in the rectangle, without the NPC whose script asks (older servers included it). A character NPC (image `#c#`) counts as 2x2 tiles at (+0.5, +1); other NPCs use their `width`/`height`; an NPC whose width and height are both 0 or less is tested as a point; overlap is strict. On a gmap: ordered by id, `scriptdone` NPCs excluded |
| `getareanpcs(x, y, w, h)` | array of numbers | the **indices** in `level.npcs` of the same NPCs |
| `findnearestplayers(x, y)` | array | players, nearest first |
| `findmarkers(type)`, `findmarkersat(x, y, type)` | array | the [markers](level-scripting.md#markers-of-a-level) of an `.apx` level, all or at a position; `type` can be left out. GameServer 1.0.171 or newer |
| `getmappartfile(x, y)` | text | the file of a gmap part |

## Changing the level

| Function | Behaviour |
|----------|-----------|
| `putnpc(x, y, script)`, `putnpc2(x, y, script)` | exactly 3 arguments, finite position, creates a `LOCALN` NPC |
| `putbomb(power, x, y)` | power 0..3 |
| `putbomb2(power, x, y, image)` | image cut to 223 characters |
| `putexplosion(radius, x, y)` | power 1; `putexplosion2(power, radius, x, y)` |
| `shoot(x, y, z, angle, zAngle, speed, animation, params...)` | needs at least 8 arguments, six numbers |
| `hitobjects(power, x, y)` | hits **players only** (the clients near the position get hurt); the NPCs at the position are not hit. Does nothing when the running object is not a level NPC, or the position is outside `0..64` |
| `triggeraction(x, y, action, params...)` | the NPCs whose shape covers the position get `onAction<action>` (or their registered trigger), and the clients get the packet. **`player` is not set** in those events |
| `updateboard(x, y, w, h)` | sends the current tiles of the rectangle; nothing when it is empty or outside the level. On a gmap the position is in gmap tiles, the rectangle may cross parts, and the players in the neighbouring parts get it too |
| `updateboard2(x, y, w, h)` | as `updateboard`, and then saves the level (on a gmap every part the rectangle touches) if both options `savelevels` and `levelsautosave` are on |
| `savelevel(name)` | a string argument only; the file name part is used; what is written depends on `savelevels` and the RC message on `savelevelsmessage` |
| `save(x, y)` | saves only when tiles changed since the last save; not for a gmap level |
| `noplayerkilling()` | players cannot hurt each other (sets `isnopkzone`) |

```gs2
// Count the players in a 4x4 area
temp.near = this.level.findareaplayers(this.x, this.y, 4, 4);
echo(temp.near.size());
```

## Tile layers

`level.tilelayers[n]` objects: `layerindex` (R, 0 is the level's first layer), `tiles` (`tiles[x, y]`), `updateboard(x, y, w, h)`, `updateboard2(x, y, w, h)`, and the members `red`, `green`, `blue`, `alpha`, `x`, `y`, `z`, `offset` (text `x,y,z`) which the server only stores for the script. How the layers are drawn is set on the client: see [Tile layers](tile-layers.md).

A bare `tilelayers` or `tilelayercount` in a level NPC's script, or in a weapon event with a player, is the level's.

## The `server` object's level members

`server.createlevel(fillTile, name)`, `server.findlevel(level)` (accepts a level object); see [Other objects](server-objects-other.md#the-server-object).

## Not implemented

`dontswapoutlevel`, `tilemap`, `getnpcindex`, `getz` (GS1 form returns 0), `testplayer`, level images and `tiledefs`.

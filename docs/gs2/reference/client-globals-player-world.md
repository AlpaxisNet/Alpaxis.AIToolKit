# Client globals: player, world, combat and server requests

Global functions of **client-side** GS2 (code after `//#CLIENTSIDE`) that act on the local player, the level, NPCs and the connection to the game server. Every entry has been checked against the client, not only against the help text. The page index, the argument rules and the traps are in [client globals](client-globals.md).

Terms used on this page:

- **main player**: the player of this client (the one at the keyboard).
- **current player**: the player object the running script is about. In a weapon script it is the main player.
- **current NPC**: the NPC whose script is running. Functions that need it do nothing (or return `false`/`-1`) when the script has no NPC. How a weapon script behaves here is unverified.
- **tiles**: positions are in tiles of the world (a level is 64 tiles wide; a gmap adds the level's place), unless the entry says pixels.
- The signature letters in the help are `i` integer, `d` number, `u` unsigned integer, `s` text, `b` boolean, `o` object, `X` all remaining arguments, `v` returns nothing.

## Player control

These functions use the **current player** unless the entry says "main player". "Not on an Alpaxis 2002 server" means an old-protocol server: the call does nothing there.

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `freezeplayer(seconds)` | `seconds` (number) is clamped to 0..30. The player is frozen for `seconds`, in steps of 0.05 s, and put into the standing mode. Only for a player object, not on an Alpaxis 2002 server. A fresh call replaces the time. | none |
| `hideplayer(seconds)` | Hides the **main player**'s sprite for `seconds`, clamped to 0..30. | none |
| `hidesword(seconds)` | Hides the **main player**'s generated sword sprite for `seconds`, clamped to 0..30. Not on an Alpaxis 2002 server. | none |
| `setplayerdir(dir)` | `dir` is the word `up`, `left`, `down`, `right`, or a number counted modulo 4 (0 up, 1 left, 2 down, 3 right; `-1` is right). Any other text reads as a number. | none |
| `setani(name, params)` | Sets the animation of the current player. `params` are the animation's parameters, separated by commas. When the current player is the main player and the animation is not continuous, the change is sent to the server. Both arguments are required (`setani("idle")` is "not enough parameters": pass `""`). | none |
| `replaceani(default, new)` | Gives a **standard** animation another file name. `default` must be one of `idle, walk, walkslow, kick, sword, ridesword, spin, push, grab, pull, lift, carrystill, hiddenstill, carry, hidden, shoot, ridestill, ridefire, rideeat, ride, sit, sleep, hurt, ridehurt, dead, maps1, maps2, maps3, swim, lava, carried`; any other name does nothing. | none |
| `findani(name)` | Finds a loaded animation by name. | object (the animation) or `0` |
| `setgender(text)` | `male` (any case) makes the player male; any other text makes it female. Current player only if it is a server player. | none |
| `sethead(file)` | Sets the head image of the current player. | none |
| `setskincolor(c)`, `setcoatcolor(c)`, `setsleevecolor(c)`, `setshoecolor(c)`, `setbeltcolor(c)` | Set the colour slots 0 (skin), 1 (coat), 2 (sleeves), 3 (shoes), 4 (belt) of the current player. `c` is a colour name, a number text or, from client 7.048, [`#rrggbb`](server-objects-player.md#hex-colors). | none |
| `setsword(image, power)` | Sets the **main player**'s sword. The power is set before the image. | none |
| `setshield(image, power)` | Same for the shield. | none |
| `setletters(text)` | Sets the "letters" text of the main player (only for a player object). | none |
| `setshootparams(text)` | Sets the global text sent as parameters with the main player's next shots. Starts empty. | none |
| `takeplayercarry()` | Main player lets go of what it carries, drops the carried object and bomb without throwing, and its animation becomes empty. A player in mode 14 returns to mode 0. | none |
| `takeplayerhorse()` | Main player dismounts its horse. | none |
| `attachplayertoobj(kind, id)` | Only `kind` 0 works: attaches the current player (a player object in a level) to the first object of the NPC list whose player number equals `id`. Nothing if already attached to it. | none |
| `detachplayer()` | Takes the current player off the object it is attached to. | none |
| `putleaps(kind, x, y)` | Shows a water splash of kind 0..5 at the tile position (x, y). Kinds above 5 do nothing. Goes to the level of the current player when it is on a gmap and in a level, otherwise to the level of the current NPC. | none |
| `lay2(item, x, y)` | The current player (a player object in a level, not Alpaxis 2002) puts the named item on the ground at (x, y); sword and shield powers and images are remembered so they can be taken back. Unknown item name does nothing. Compare the NPC member `lay(item)` in [client objects](client-objects.md). | none |
| `say(n)` | Shows the text of sign number `n` of the level to the current player. Nothing if the player is already reading, `n` is out of range, or the sign is empty. | none |
| `say2(text)` | Shows `text` in the message window to the current player, keeping the `#a`-style codes of signs. Nothing if empty or the player is reading. This is the sign window, **not** a chat bubble: use `player.chat` for a bubble. | none |
| `showstats(bits)` | Sets which HUD parts the main player shows. `bits` is masked with `0x7FF` (`allstats` is `0x7FF`). | none |
| `noplayerkilling()` | Marks the level of the main player as a no player-killing zone. | none |
| `explodebomb(n)` | Explodes bomb number `n` of the level of the current NPC (the main player's level when the NPC belongs to it). Out-of-range `n` does nothing. | none |
| `spyfire(count, strength)` | The current NPC puts a spying fire next to the current player: `count` flames in a line. If the current player is the main player, the server is told. | none |
| `updateterrain()` | Recomputes the main player's 3D terrain origin. | none |

### Features and default controls

`enablefeatures(bits)` replaces the main feature mask, `disable...`/`enable...` switch single bits. They act on the current player and only work for a server player object. The feature word is 16 bits wide; `allfeatures` reads `0xFFFF`.

| Bit | Value | Switched by |
| --- | ---: | --- |
| map | `0x0001` | `disablemap()`, `enablemap()` |
| pause menu | `0x0002` | `disablepause()` (also releases a paused main player), `enablepause()` |
| weapon selection | `0x0004` | `disableselectweapons()`, `enableselectweapons()` |
| counters key | `0x0008` | `enablefeatures(bits)` only (allows the counters key) |
| zoom keys | `0x4000` | `enablefeatures(bits)`; without this bit the main player's zoom factor is reset to 1 |
| echo output | `0x8000` | `echo()` and `trace()` write to the console only when this bit is set on the main player. A new player starts with `0xFFFF`, so echo works until a script calls `enablefeatures()` without this bit |

| Function | Behaviour |
| --- | --- |
| `enablefeatures(bits)` | `bits` (unsigned) masked to 16 bits becomes the feature word. |
| `disabledefmovement()` / `enabledefmovement()` | Turns the default walking controls off or on for the current player. Not on an Alpaxis 2002 server. Use this before moving the player yourself with `player.x`/`player.y`. |
| `disableweapons()` / `enableweapons()` | Same as setting the variable `weaponsenabled` to `false`/`true`. |

## Camera

| Function / variable | Behaviour |
| --- | --- |
| `setfocus(x, y)` | Points the camera of the main player at the **world** tile position (x, y). The player's own position is then rewritten to recompute dependent values. Both arguments are required. |
| `resetfocus()` | The camera follows the player again (same as `setfocus(-1001, -1001)`). |
| `playcamerashots(shots)`, `skipcamerashot()`, `holdcamerashots(on)`, `stopcamerashots()`, `getcamerashot()` | From client 7.045. A list of shots that the camera goes through, with easing, zoom and events: [Camera shots](camera-shots.md). |
| `setcamerabars(height, seconds)`, `shakecamera(power, seconds)` | From client 7.045. Black bars at the top and bottom, and a shaking view: [Camera shots](camera-shots.md). |
| `focusx`, `focusy` (read only) | Camera centre in world tiles. If no script set the camera (value below `-1000`), it is the player's position plus its level's place in the world. |
| `isfocused` (read only) | `true` when a script set the camera's x position. |
| `seteffect(r, g, b, a)` | Sets the four numbers of the colour layer drawn over the screen (stored as single precision). All four `0` turns it off. No range check is made; use 0..1. |
| `worldx(screenx, ignored)` | World x in tiles of a screen pixel. The second argument is **unused** but required. `0` without a main player. |
| `worldy(screenx, screeny)` | World y in tiles of a screen pixel. Both arguments are used. |
| `screenx(x, y)`, `screeny(x, y)` | Screen pixel (rounded down) of a world tile position. `-1` without a main player. |
| `getz(x, y)` | Terrain height at (x, y) in a 3D/height level. |

## World queries

| Function | Parameters | Returns |
| --- | --- | --- |
| `onwall(x, y)` | Is the point (tiles) blocked for the main player, as seen from the current NPC. | boolean; `false` without NPC or player |
| `onwall2(x, y, w, h)` | Same for a rectangle at (x, y) of width `w` and height `h` tiles. **Not reliable for boxes smaller than a tile:** measured in the client, a box 15/16 of a tile long and zero deep only tested the tile where it starts, and missed a wall under its other end. Ask `onwall` point by point instead. Larger boxes were not measured. | boolean |
| `onwater(x, y)` | Is the point water in the level of the current NPC (the main player's level when the NPC belongs to it). | boolean |
| `onwater2(x, y, w, h)` | Does the rectangle touch water. | boolean |
| `testplayer(x, y)` | `0` when the main player is at the point; otherwise the index (in the NPC's player list) of another player or player-like NPC there; otherwise `-1` (also without NPC or level). | integer |
| `findlevel(name)` | Finds a loaded level by file name (only the part after the last `/`, any case). | object or `0` |
| `findplayer(account)` | Finds a player by account name (main player, local players, then known players). | object or `0` |
| `findplayerbycommunityname(name)`, `findplayer2(name)` | By account first, then by community name. | object or `0` |
| `findplayerbyid(id)` | Finds a player by server player id. | object or `0` |
| `findnpcbyid(id)` | Finds an NPC by id. | object or `0` |
| `findweapon(name)` | One of the weapons of the main player. | object or `0` |
| `getnearestplayer(x, y)` | Index in the `players` array of the player nearest to (x, y) (the middle of the player's tile is used), or `-2` when none is within 1000 tiles. | integer |
| `findnearestplayer(x, y)` | The nearest player as an object. | object or `0` |
| `getnearestplayers(x, y)` | Array of `players` indexes of all players, nearest first. | array |
| `findnearestplayers(x, y)` | The same players as objects. | array |
| `getmapx(level)`, `getmapy(level)` | Column / row (from 0) of a level in the gmap the main player looks at on its map screen. `-1` without gmap, unknown level or gmap without width. | integer |
| `isadminguild(guild)` | Is `guild` a staff guild. | boolean |
| `loadmap(name)` | Loads a gmap for the main player (name trimmed). | none |
| `setminimap(listFile, image, x, y)` | Old minimap: text file with level names, the image, default x and y. Prefer a gmap. | none |
| `updateboard(x, y, w, h)` | Redraws and sends to the server the main player's board (tiles) in the area, in tiles. | none |
| `addtiledef(image, levelstart, type)` | Tile image for every level whose name starts with `levelstart`; `type` 0 standard, 1 new order. The type also changes [collision and animated tiles](../../tools/tilesets.md#tileset-types-0-and-1). The longest matching `levelstart` wins. | none |
| `addtiledef2(image, levelstart, x, y)` | Overlays a part of the tileset image at (x, y) for those levels. | none |
| `removetiledefs(levelstart)` | Removes all tile definitions for those levels. | none |
| `gettileset()` | Name of the current main tileset image (`pics1.png`, `picso.png`...). | text |
| `gettilesettype()` | Current tileset type (0, 1 or 2). | integer |

`callnpc(index, event, args...)` calls the event `event` of the NPC at position `index` of the `npcs` array with `args`; with a single argument after the index the whole text is the event name. It does nothing if the script has no NPC, `index` is out of range, or the event name is empty. `callweapon(index, event, args...)` is the same for a weapon of the main player (`index` into the player's weapon list). Both are deprecated in favour of `trigger`.

## Combat and triggers

| Function | Behaviour |
| --- | --- |
| `hitplayer(index, power, fromX, fromY)` | Hits the player at position `index` in the **current NPC's player list**. Needs a main player in a level and a current NPC. The main player loses `int(power) * 0.5` hearts and is pushed away from (fromX, fromY). A player-like NPC (not the client's own) is hurt by `power`. Another real player is reported to the server as hit (only if alive, not already hurt, and with a player id). |
| `hitnpc(index, damage, fromX, fromY)` | Hurts the NPC at `index` of the universe NPC list as a player's blow does (in hearts). Out-of-range index does nothing. |
| `hitobjects(damage, x, y)` | The main player hits what is at the world **pixel** position (x, y), and the server is told with the position relative to the player's level. Needs a current NPC. |
| `triggeraction(x, y, action, params...)` | Raises the event `onAction<action>` (see below) at the tile position (x, y) and tells the server. The `params` are passed to the event (several arguments become an array). Needs a main player. |
| `triggerserver(kind, params...)` | Sends a trigger to the server. `kind` must be `weapon`, `gui` or `npc`; any other `kind` is silently ignored. Nothing is sent without a connection. All arguments after `kind` become **one** text: items separated by commas, each quoted when it contains a comma or quote. The server sees it as the `serverside` action (`servernpc` for `npc`). In practice call `triggerserver("gui", this.name, "action", p1, p2)`. |
| `sendtext(type, option, value)` | Sends a text to the server for the running **weapon** script. Without `value` only types starting with `add` or `delete`, `irc` and `lister` are sent (empty text). Does nothing for the engine weapon `gameengine`, outside a weapon script, or without a connection. |
| `requesttext(type, option)` | Asks the server for a text for the running weapon script. Type `clientrc` needs a script with a non-zero access level; others get "Unauthorized attempt to use clientrc" in their script log. |
| `serverwarp(server)` | Asks the server to connect the player to another server. Nothing without a connection or with an empty name. |
| `getservername()` | Name of the connected server. Same as the variable `servername`. |

### What `triggeraction` raises

`triggeraction(x, y, "Name", ...)` raises the event named `action` + the action's name, so the action `"Heal"` runs `onActionHeal(...)`. It is delivered to:

- the weapons of the main player, only if the action was raised by **someone else** and the point is within 2 tiles of the player's centre. An action raised by an NPC of the main player has the player as its source, so the player's own weapons are not told;
- the NPCs standing exactly at the point (a zero-size rectangle).

The event source is `player:` plus the account of the raising player, or empty. Actions named `serverside` and `servernpc` are not delivered to client scripts.

## Server connection state

| Function | Behaviour |
| --- | --- |
| `sendtorc(text)` | Sends `text` as a line of RC chat to the server. Nothing while disconnected. |
| `getloginaccountname()` | The login account while connected, otherwise the stored account name. |
| `isofflinemode()` | `true` when there is no connection. |
| `getplatform()` | Platform name (`win`, `linux`, `mac` or `android`; the web client says `win`). |
| `isclassloaded(name)` | Is the class known and not still downloading. |
| `loadclass(name)` | Preloads the client-side part of a class; ignored when the universe already holds 10000 classes. |
| `isdemoversion()`, `ispremiumversion()` | Both return `false` always in this client. |
| `getpremiumoption()`, `getgamesubversion()` | Empty text. |

For server-side counterparts of finder functions see [server globals: players, levels, NPCs](server-globals-game.md).

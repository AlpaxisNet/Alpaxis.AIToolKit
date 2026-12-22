# Server-Side Objects (NPC-Server)

Reference for the **members of the objects a server-side GS2 script works with**: the `player` object, NPCs and weapons (`this`), levels and gmaps, the members every variable has (strings, arrays, JSON/XML, events, timers), and the other objects the NPC-Server exposes (sockets, HTTP/CURL requests, SQL results, random generators, drawing panels, flag groups).

This page is the index and holds the rules every object shares. The members are in:

| Page | Objects |
|------|---------|
| [Player](server-objects-player.md) | `TServerPlayer`: `player`, `findplayer(...)`, `new TServerPlayer(account)` |
| [NPCs and weapons](server-objects-npc.md) | `TServerNPC` (`this` in an NPC) and `TServerWeapon` (`this` in a weapon), the show-image objects |
| [Levels and gmaps](server-objects-level.md) | `TServerLevel` (`level`, `findlevel`), tile layers, signs, chests, links, level collections |
| [Variables, strings and arrays](server-objects-vars.md) | `TScriptVar` members that every object has, string methods, array methods |
| [Discord bots](discord-bots.md) | `TDiscordBot`, `TDiscordRequest`: slash commands, messages, buttons, moderation |
| [Kingdoms](kingdoms.md) | `TKingdom`, `TKingdomRank`, `TKingdomMember` and the kingdom functions |
| [Other objects](server-objects-other.md) | the `server` object, `TSocket`, `THTTPServer`, `TCURLRequest`/`THTTPRequest`, SQL requests, ping requests, random generators, drawing panels, flag groups, call stack entries |

> **Scope.** Everything here describes the **Alpaxis game server**, checked against how the server behaves, not only against the help text. Where the two disagree, the behaviour is documented and the page says so. "Unverified" means the point could not be confirmed. The language itself (syntax, events, global functions) is in the other pages of [this folder](../README.md): [Functions reference](functions-reference.md), [Events reference](events-reference.md), [Server-side and client-side](../basics/server-client.md).

> **Rounding.** Do not use `floor`, `ceil`, `round` or `Math.floor/ceil/round` in server or client scripts on Alpaxis for now: they return `0` with no script error. Use `int()` (see [Math](../basics/math.md#rounding-and-absolute-value)). Examples below follow this.

## How to obtain each object

| Object | How you get it | Lifetime |
|--------|----------------|----------|
| the triggering player | `player` inside an event that a player caused (`onPlayerEnters`, `onAction`, a weapon's `onActionServerSide`, ...) | Valid while the event runs. The variable is the *event's* player; see [Which player is `player`](#which-player-is-player) |
| a player by account | `findplayer("account")` (clients only, case-insensitive) | `null` when the account is not online. Keep the account text, not the object, across `sleep` or later events |
| a player by name or id | `findplayer2(name)` (account or community name), `findplayerbycommunityname(name)`, `findplayerbyid(id)`, `findrc(account)` (Remote Controls) | as above |
| every player | `allplayers` (all clients), `players` (the script's level, or the event's level), `level.players`, `server.players` (clients and RCs, ordered by id) | arrays are copies of the list at the time of the read |
| an offline account | `new TServerPlayer("account")` | A script-made player; see [Player: scripted players](server-objects-player.md#scripted-players-new-tserverplayeraccount) |
| the running NPC or weapon | `this` | exists while the NPC/weapon exists |
| an NPC by name or id | `findnpc("name")`, `findnpcbyid(id)`, `findweaponnpc("name")`, `level.npcs[i]`, `server.npcs`, `findareanpcs(...)` | `null` when missing. A destroyed NPC object must not be reused |
| a level | `level` (the script's level), `player.level`, `this.level`, `findlevel("name.nw")`, `findlevel("world.gmap")` | levels are loaded on demand and can be unloaded when empty |
| a weapon's object | `findweapon("name")` | `null` when the weapon does not exist |
| the server | `server` | always |
| a static variable | `new TStaticVar()` / named statics | see [Variables](server-objects-vars.md) |

### Which player is `player`

- In an event raised by a player, `player` is that player.
- Inside a function that a *different* script calls (`callnpc`, a public function, a joined class function) `player` is the **caller's** event player, unless the called script's own event provides another. `params` is the run's, not the call's.
- With no player involved (a timeout, `onCreated` of an NPC, a scheduled event) `player` is empty. Test it before use: `if (player == null) return;`.
- `with (findplayer("x")) { ... }` makes that player the current object for the block.

## Things every object shares

### Property tables and inheritance

Members are registered per type and inherited:

```
TServerPlayer -> Player -> GaniObj (shared character members) -> Script -> TScriptVar members
TServerNPC (level NPC) -> GaniObj -> Script -> TScriptVar members
TServerWeapon -> TServerNPC members, minus a list of excluded ones
TServerLevel (level or gmap) -> TScriptVar members
```

- A name is found first on the object's own table, then on its parent's. A child that registers the same name replaces the parent's member, setter included.
- NPCs do **not** inherit `hp` or `mp`: on an NPC they are plain script variables you can assign anything to.
- A weapon is an NPC without position and level: `x`, `y`, `level`, `width`, `height`, `image`-like properties, `ani`, `hearts` and others are excluded (see [NPCs and weapons](server-objects-npc.md#weapons)).
- Names of **members and functions are looked up without regard to case**, but **variables you create are exact**: `this.Foo` and `this.foo` are different variables, while `player.NICK` reaches `player.nick`. Class names, flag names and level names behave as described in each page. Events are case-insensitive; script functions are found without case.

### Argument conversion

Native functions read their arguments with the engine's argument conversion:

- A number argument given as **text** is the number the text reads as (`findplayer(5)` looks for the account `"5"`; `setlevel2("level.nw", "10", "20")` works).
- A text argument given as a **number** is the number's text.
- A number that is not finite (NaN, infinity), a missing argument or an argument that does not read as a number makes most position/size functions do nothing and return `0` or `false`. The pages say which.
- Argument-count checks are exact for some functions (`setlevel2`, `putnpc` need exactly 3 arguments, `setshape2` exactly 3) and loose for others. If a page does not state a count, extra arguments are ignored and missing ones read as `0` or `""`.

### Replication

Setting a player property calls the player's property sender: the new value is sent to the player itself and, for properties other clients draw (body, head, chat, colors, position, sprite, ...), to the other connections in the level area. NPC property setters send the NPC's property to the clients that see the NPC. A member that says "kept for the script" or "not sent" changes only the server's copy.

### Server features

`sockets`, `http`, `sql` and `statistics` are script features. A hosted server can restrict them with limits; a self-hosted server has none. A function that needs a feature that is off does nothing and returns its failure value.

### Units

- Level positions (`x`, `y`, `player.x`, `this.x`) are **tiles** (floating point). `pixelx`, `pixely`, `pixelz` are pixels (1 tile = 16 pixels).
- On a gmap, positions are in the **gmap's tiles**: `column * 64 + local x`. A script sees the gmap as one level.
- NPC `width` and `height` are in tiles (read-only); `setshape` takes pixels, `setshape2` takes tiles.
- Tiles are indexed `x + y * 64` in `level.board` and `tiles[x, y]` (x first).
- Arrays are 0-based.
- Hearts are numbers of hearts in steps of 0.5.

## Object types and `objecttype()`

| Object | `objecttype()` returns |
|--------|------------------------|
| a player | `TServerPlayer` |
| a weapon | `TServerWeapon` |
| a plain object or other variable | its object type name (`TScriptVar`, or `TStaticVar` for a static variable) |
| a string value | the empty text |
| a socket | `TSocket` |
| an HTTP server | `THTTPServer` |
| a CURL request | `TCURLRequest` |
| an HTTP request | `THTTPRequest` |
| a Discord bot / request | `TDiscordBot` / `TDiscordRequest` (see [Discord bots](discord-bots.md)) |
| a GUI control | the control's runtime type name |

A level NPC and a level use the variable's own `objecttype()`; the exact text they return is unverified. Use `this.isweapon` (true only on weapons) to tell weapons from NPCs.

## Help members that are not implemented on Alpaxis

These members exist in the NPC-Server help but are **not registered** on the Alpaxis game server. Do not rely on them: a read of a missing member gives an empty value, and what a call does is unverified (`scriptlogmissingfunctions = true` makes the server log missing functions).

| Object | Member | Notes |
|--------|--------|-------|
| player | `version` | not registered |
| player | `pause` | not registered (`paused` is a different, registered member) |
| player | `movementlimit` | not registered |
| player | `adminworlds` | not registered |
| NPC | `hidetoclients` | not registered |
| level | `dontswapoutlevel` | not registered |
| level | `tilemap` | not registered |
| level | `getnpcindex` | not registered; use `testnpc(x, y)` or search `level.npcs` |
| level | `getz` | the GS1 form exists and always returns 0 (levels have no ground height) |
| level | `testplayer` | listed as a client-only name; does nothing |
| any variable | `ignoreevents`, `loadini`, `timershow` | not registered |
| socket | `requesturlasgamefile`, `adddnsentry`, `usegamesockets` (binding with it fails) | see [Other objects](server-objects-other.md) |
| level | `tiledefs`, images of a level | not implemented |

Also `player.maxhearts`, `this.maxhearts` and `player.iscarrying` (used in some examples of [Functions reference](functions-reference.md) and [Events reference](events-reference.md)) are **not registered** on the server: use `player.fullhearts` or `player.maxhp`, and the `carries*` members (`carriesbush` ... `carriesnpc`). `iscarrying` is a client-side variable.

Available: `ipaddress`, `computerid`, `adminlevel`, `testnpc`.

## Corrections to other pages

- [Functions reference](functions-reference.md) lists `player.maxhearts` and `this.maxhearts`; the server has `fullhearts` (alias `maxhp`).
- [Math](../basics/math.md) describes `randomstring(length)` as a random alphanumeric string. The server's `randomstring(list)` returns **one random entry of a comma-separated list or array**.
- [Strings](../basics/strings.md) shows `str.starts(...)` / `ends(...)` as plain comparisons: on the server they ignore case (see [string methods](server-objects-vars.md#string-methods)).
- [Strings](../basics/strings.md) documents `substring(start, end)`; the server's second argument is a **length**, not an end index (see [string methods](server-objects-vars.md#string-methods)).
- [Strings](../basics/strings.md) uses `player.level.starts("...")`; `player.level` is a level object, use `player.level.name.starts("...")`.

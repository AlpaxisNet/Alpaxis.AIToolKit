# Server globals: players, levels, NPCs, weapons and messaging

Part of the [server globals reference](server-globals.md). This page covers the globals that act on the game world: the "current player" and "current level" functions, finders, messaging to the RC and NPC-Control, the NPC image display commands, guilds, the word filter, rating and card helpers, the GS1 commands kept for old scripts, the client-only functions, and the kingdoms feature. Read the legend in [server-globals.md](server-globals.md#how-to-read-this-reference) first.

The member side of these objects (what you can do with `player.x`, `level.npcs`, an NPC's `image`, and so on) is in [server objects](server-objects.md), [player](server-objects-player.md), [NPC](server-objects-npc.md) and [level](server-objects-level.md).

## Context: what "current player" and "current level" mean

Many old GS1 and early GS2 commands are written as bare calls (`say("hi")`, `setani("idle")`, `updateboard(0, 0, 64, 64)`). On Alpaxis such a bare name is resolved in this order:

1. A function the script itself defines, or one from a class it joins.
2. A global function registered by the server (this page).
3. For the context functions below, the global then forwards to the matching **member**: of the **script's own NPC** first (database NPC or level NPC, but not a weapon), then of the **current player**, or of the **script's level** for the level functions.

The "current player" is the `player` of the running event (the player that triggered it). The "script's level" is the level of the script's NPC, or the level of the current player for a weapon. When there is no player (a timeout event, a database NPC event without a player), the player functions **do nothing and return 0**. This is not an error.

## Functions of the current player

These forward to the `player` member of the same name. Parameters are those of the member, see [server-objects-player.md](server-objects-player.md).

| Signature | Behaviour |
| --- | --- |
| `addweapon(name)` | Gives the player the weapon. A default weapon name (`bomb`, `bow`, ...) gives that default weapon. A number is read as the text it spells. |
| `removeweapon(name)` | Takes the weapon from the player. |
| `findweapon(name)` | The server-side object of a weapon the player has, or null. |
| `hasright(rights, file)` | Whether the player's folder rights allow `rights` (such as `"rw"`) for the file. No right reaches a folder `world/`, the old name of `levels/`. Parameter order: rights first, then file. |
| `say(textOrSignIndex)` | Shows a text, or the text of the sign with that index in the player's level (a whole non-negative number). New lines become `#b`. |
| `say2(text)` | Shows a text as a sign. |
| `sendpm(text)` | Private message from the NPC-Server to the player. |
| `setani(animation, params...)` | Sets the animation of the **script's NPC** if it has one (and the script is not a weapon), otherwise of the current player. |
| `setbeltcolor(color)`, `setcoatcolor(color)`, `setshoecolor(color)`, `setskincolor(color)`, `setsleevecolor(color)` | Sets that colour by name or, from client 7.048, as [`#rrggbb`](server-objects-player.md#hex-colors). |
| `setgender("male" or "female")` | Sets the gender. |
| `sethead(image)`, `setbody(image)` | Sets the head or body image. |
| `setsword(image, power)`, `setshield(image, power)` | Sets image and power. |
| `setlevel2(level, x, y)` | Warps the player to a level at a tile position. |
| `freezeplayer2()` | Freezes the player until `unfreezeplayer()`. (The GS1 `freezeplayer seconds` is different, see below.) |
| `unfreezeplayer()` | Lets the player move again. |
| `disableweapons()`, `enableweapons()` | Block or allow weapon use. |
| `attachplayertoobj(type, id)` | Attaches the player to an object. Type `0` is an NPC by id. |
| `detachplayer()` | Detaches the player from the NPC. |
| `triggerclient(type, name, params...)` | Triggers a client-side action of the player. `type` is `"gui"` or `"weapon"`. Each parameter arrives as one item: quoted on the wire when it holds a comma, space, quote or backslash, and an array parameter becomes one item of its own text. For a weapon the name is not quoted. |
| `callweapon(index, event, args...)` | Triggers an event of the weapon with that index in `player.weapons`. |
| `setpm(textOrFunction)` | With a **text**: the NPC-Server's default answer to a private message. With a **function**: the script's NPC handler for private messages (`this.setpm(function)`). |

```gs2
function onPlayerChats() {
  if (player.chat == "/gift") {
    addweapon("bow");           // forwards to player.addweapon
    triggerclient("gui", "MyHud", "gift", "bow");
  }
}
```

## Functions of the script's level

These forward to the `level` member. Parameters are those of the member, see [server-objects-level.md](server-objects-level.md). Without a level they do nothing.

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `findareanpcs(x, y, w, h)` | array | The NPC objects whose position is in the rectangle, without the NPC whose script asks. |
| `getareanpcs(x, y, w, h)` | array | The **indexes** in `level.npcs` of those NPCs. |
| `testnpc(x, y)` | number | Index in `npcs` of the NPC at the position, or `-1`. |
| `onwater(x, y)` | bool | Whether the tile is water. |
| `onwater2(x, y, w, h)` | bool | Whether the rectangle touches water. |
| `onwaterpath(x, y, w, h, dx, dy)` | bool | Whether the rectangle touches water anywhere on its way along `(dx, dy)`. |
| `tiletype(x, y)` | number | Tile type at the tile position. |
| `updateboard(x, y, w, h)`, `updateboard2(x, y, w, h)` | none | Sends the tiles of the rectangle to the level's players. On a gmap the position is in **gmap tiles** and the rectangle may cross several parts. An empty rectangle, or one outside the level, sends nothing. `updateboard2` also saves every part it touches when the options `savelevels` and `levelsautosave` are on. |
| `putexplosion(radius, x, y)` | none | Explosion at a position. |
| `putexplosion2(power, radius, x, y)` | none | Explosion with a power. |
| `putnpc2(x, y, script)` | NPC | Puts a new NPC with that script and returns it. |
| `shoot(x, y, z, angle, zangle, speed, animation, params...)` | none | Shoots a projectile. Extra parameters follow `setshootparams`. |
| `triggeraction(x, y, action, params...)` | none | Triggers an action at a position. |
| `hitobjects(power, x, y)` | none | Hits whatever is at the position as the script's NPC (power in hearts); players' clients there are hurt. |
| `savelevel(name)` | none | Saves a level by name to its file at once. |
| `noplayerkilling()` / `isnopkzone()` | bool | Whether the script's level is a no-player-killing level. |
| `callnpc(index, event, args...)` | none | Triggers an event of `level.npcs[index]`. Index `-1` means the innermost `with` target when it has `trigger` and is not a player, otherwise the script's own NPC. Other negative numbers are ignored. |
| `setshootparams(params...)` | none | Sets the parameters of the next `shoot()` (a function of the `server` object too). |

## Finders and lists

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `findlevel(name)` | level or null | A loaded level by name. Given a level object, it finds that level again (a gmap's players see the gmap as their level). |
| `findlevelmarkers(file, type)` | array or null | The [markers](level-scripting.md#markers-of-a-level) of an `.apx` level or `.apm` map by file name, without loading it. `type` can be left out. GameServer 1.0.171 or newer. |
| `findnpc(name)` | NPC or null | A database NPC by name. A number is read as the text it spells. For an NPC by number use `findnpcbyid`. |
| `findnpcbyid(id)` | NPC or null | A database NPC by numeric id. |
| `findplayer(account)` | player or null | A **client** by account name, ignoring case. A number is read as text. RC clients are not found. |
| `findplayer2(name)`, `findplayerbycommunityname(name)` | player or null | A client by account, then by community name. A player object may be given instead of a name: a connected player (RC too) is returned as it is, other objects are looked up by their account. |
| `findplayerbyid(id)` | player or null | A client or RC by its numeric id. |
| `findrc(account)` | player or null | A connected Remote Control by account. |
| `findweaponnpc(name)` | weapon or null | The server-side object of a weapon, by name. |
| `findobject(name)` | object or null | The global variable of that name (a weapon, class or database NPC), exact case. |
| `findnearestplayer(x, y)` | player or null | Nearest player of the script's level, measured to the middle of the player (+1.5, +2 tiles). Null if none is within 1000 tiles. |
| `findnearestplayers(x, y)` | array | Players of the script's level, nearest first. |
| `getnearestplayer(x, y)` | number | Index in `level.players` of the nearest one, `-2` if none. |
| `getnearestplayers(x, y)` | array | The indexes, nearest first. |
| `getplayerindex(account)` | number | Index in `players[]` of the script's level, `-1` if absent. Ignores case. |
| `getmemstats()` | array | The lines of the server's `/stats`, one text per line. |

## Variables

| Name | Behaviour |
| --- | --- |
| `allplayers` | Array of every connected client and RC. |
| `allplayerscount` | Number of them. |
| `players`, `npcs` | Bare names: the players and the NPCs of the script's level. `server.players`, `server.npcs` are the server-wide lists. |
| `gravity` | Server-wide gravity. Read and write. Default `2.0`. |
| `waterheight` | Server-wide water height. Read and write. Default `0`. |
| `server`, `serverr`, `serveroptions` | Global objects, exact case. `serveroptions.<name>` gives the text of an option of `config/serveroptions.txt` by its exact name (read-only, refreshed at most once a second). `serverr.<name>` are the server flags. See [server objects](server-objects.md). |

## Messaging and the RC

| Signature | Behaviour |
| --- | --- |
| `echo(text)` / `trace(text)` | Writes to the server log and sends the text to the NPC-Control chat of every connected NPC-Control client. **Only the first argument is used.** |
| `printf(format, ...)` | `echo(format(format, ...))`. |
| `sendtonc(text)` | Sends the **first line** of the text (cut at the first new line) to every NPC-Control client. |
| `sendtorc(text)` | Sends the first line to every RC, after the nickname of the NPC-Server. If the text **starts with `/`** it is run as an RC command with the rights of the NPC-Server. See the list below. |
| `sendrpgmessage(text)` | Only writes the text to the server log. It is not sent to any player. |
| `savelog(text)`, `savelog2(file, text)` | Log files, see [server-globals-time-files.md](server-globals-time-files.md#logs). |

Commands that `sendtorc("/...")` runs: `/reset account`, `/disconnect account [reason]`, `/clearnpcs`, `/updatelevel level...`, `/updatelevelall`, `/refreshservermessage`, `/refreshfilesystem` (or `/refreshfilelist`), `/reloadserver`, `/updateserverhq`, `/reloadwordfilter`, `/reloadipbans`, `/reloadweapons`. Commands that are **not** run from a script: `/npc...`, `/open...`, `/help`, `/version`, `/credits`, `/stats`, `/scriptscan`, `/find`, `/findmissing`, `/restartserver`, `/npckill`, `/npcshutdown`, `/npcstart`.

## NPC image display commands

These draw on the client side from the server, as the NPC's own images. They work **only in an NPC context** (not in a weapon) and do nothing otherwise. The number of arguments must be exact, and the **index must be 0 to 199**; any other call is ignored.

| Signature | Behaviour |
| --- | --- |
| `showimg(index, image, x, y)` | Shows an image. |
| `showimg2(index, image, x, y, z)` | With a z coordinate. |
| `showani(index, x, y, direction, animation)` | Shows an animation. |
| `showani2(index, x, y, z, direction, animation)` | With a z coordinate. |
| `showtext(index, x, y, font, style, text)` | Shows text. |
| `showtext2(index, x, y, z, font, style, text)` | With a z coordinate. |
| `showpoly(index, coordinates)`, `showpoly2(index, coordinates)` | Polygon with 2D or 3D coordinates. |
| `changeimgcolors(index, r, g, b, a)` | Colour and alpha. |
| `changeimgmode(index, mode)` | Drawing mode. |
| `changeimgpart(index, sx, sy, w, h)` | Source rectangle. |
| `changeimgvis(index, visibility)` | Visibility layer. |
| `changeimgzoom(index, zoom)` | Scale. |
| `findimg(index)` | The image object of that index. |
| `hideimg(index)` | Hides one image. |
| `hideimgs(start, end)` | Hides the indexes from `start` to `end` inclusive. |

Script polygons did not show in the web client at the time of writing (a client drawing fault, not a script fault).

## Guilds

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `addguildmember(guild, account, nick)` | none | Adds an account to the guild file with the nickname it must use (empty for any). |
| `removeguildmember(guild, account)` | none | Removes it from the guild file. |
| `removeguild(guild)` | none | Deletes the guild file and takes the tag off online members. |
| `getguildnick(guild, account)` | text | The nickname the guild file gives the account, empty if none. |
| `findplayersbyguild(guild, allies)` | array | Players whose guild is `guild` or one of the `allies` (a list). |

## Word filter, address ranges, ratings, poker

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `wordfiltertext(text, type)` | number | Runs the word filter. `type` is `chat`, `pm`, `toall` or `nick`. Returns a bit mask of actions: 1 log, 2 tell RCs, 4 replace, 8 warn, 16 jail, 32 ban. |
| `getwordfilternewtext()` | text | The text the last `wordfiltertext` made (replacements applied). |
| `getwordfiltermessage()` | text | The warning of the last call, or empty. |
| `getwordfiltermatches(max)` | array | Up to `max` words the last call matched. |
| `isipinranges(ranges, ip, computerid)` | bool | Whether the IP matches a comma-separated range (`*` and `?` wildcards). `computerid` is accepted and ignored. |
| `updateratings({r1, d1, r2, d2})` | array | Glicko rating after a spar: `{winner rating, winner deviation, loser rating, loser deviation}`. Ratings are kept inside 0 to 4000 and deviations inside 50 to 350. |
| `updateratingdeviation(deviation, lastspar)` | number | A deviation grown by the days since `lastspar` (Unix seconds). |
| `pokereval(type, {{cards}, ...}, common, dead, iterations)` | array | Each player's chance to win, 0 to 1, by simulation. `iterations` is capped at 100000. |

## GS1 commands that still work

These are the old GS1 command names, registered as globals so old scripts (and GS2 scripts that call them) keep working. Most act on the current player or the script's NPC.

| Signature | Behaviour |
| --- | --- |
| `setplayerx(x)`, `setplayery(y)`, `setplayerdir(dir)`, `setbody(image)` | Sets that property of the current player. |
| `setx(x)`, `sety(y)` | Sets the script's NPC position (not a weapon). |
| `toweapons(name)` | The script's NPC becomes the player's weapon of that name: created from the NPC's image and script if it does not exist, updated if its script differs, otherwise just given. A default weapon name gives that weapon. Does nothing outside a level NPC or without a player. |
| `playersays(text)` | True when the current player's chat, trimmed, equals the text ignoring case. |
| `playersays2(text)` | True when the chat contains the text ignoring case. |
| `freezeplayer(seconds)` | Freezes the current player for that many seconds, then sends the unfreeze packet. Zero or no argument freezes nothing. Maximum one day. |
| `setlevel(level)` | Warps the player to the level, keeping its position (`setlevel2(level, player.x, player.y)`). |
| `setmap(...)`, `setminimap(image, levelnames, x, y)` | Sends the big map or minimap definition (four parts). If the first part does not end in `.txt` but the second does, the two are swapped. |
| `serverwarp(server)` | Asks the list server to move the player to another server. |
| `putbomb(power, x, y)` | Bomb in the script's level (power clamped 0 to 3). `level.putbomb` and `level.putbomb2(power, x, y, image)` also exist; the image is cut to 223 characters. |
| `puthorse(image, x, y)` | A horse at a position. |
| `putnpc(image, scriptfile, x, y)` | GS1 form: an NPC with the text of the script file (looked up as given, then under `levels/`). With a number as first argument it is the GS2 `level.putnpc(x, y, script)`. |
| `getz()` | Always `0`. |
| `noplayerkilling()` | As the level function above. |

Local-only GS1 commands (`hidelocal`, `showlocal`, `dontblocklocal`, `blockagainlocal`) are accepted and do nothing on the server.

## Client-only functions (do nothing on the server)

A function that exists only on the client and is called in a server part does **nothing, returns `0`, and logs one line** (once per script and function). The registered no-ops include `hideplayer`, `loadmap`, `play`, `playlooped`, `setcoloreffect`, `seteffect`, `setfocus`, `setletters`, `disabledefmovement`, `enableselectweapons`, `setmusicvolume`, `drawovertrees`, and the input readers `keydown`, `keydown2`, `screenx`, `screeny`, `textheight`, `textwidth`, `worldx`, `worldy` (they return 0). The generated list of client-only names also covers, among others: `addcontrol`, `addtiledef`, `cursoron`, `cursoroff`, `emit`, `findani`, `getimgpixel`, `getkeycode`, `getplatform`, `hidesword`, `hitnpc`, `hitplayer`, `isclassloaded`, `keyname`, `lay2`, `openurl`, `popdialog`, `pushdialog`, `putleaps`, `removeparticles`, `replaceani`, `makescreenshotgame`, `setcursor2`, `setstatusimage`, `stopmusic`, `stopsound`, `triggerserver`, `uploadfile`, `wraptext`. Put such code in a `//#CLIENTSIDE` part. A bare `setcoloreffect(...)` is one of them, but the member of a player or NPC works on the server: `player.setcoloreffect(...)` (see [color effects](server-objects-player.md#color-effects)). See [server-client.md](../basics/server-client.md).

## Kingdoms (feature `kingdoms`)

A library for kingdoms (or guilds, clans, factions) with members, ranks, rights, allies and enemies, kept by the server. A hosted server needs the script feature `kingdoms`; without it every function does nothing and answers as for an unknown kingdom.

The full reference is on its own page: [Kingdoms](kingdoms.md).

`mudavailable()` (1 when the optional MUD extension link is up, otherwise 0) is an Alpaxis function, not an Alpaxis one. The MUD extension's own functions (such as `findarchetype`) depend on that extension and are out of scope.

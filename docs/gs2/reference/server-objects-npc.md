# TServerNPC and TServerWeapon: `this` in NPCs and Weapons

Members of NPCs (level NPCs and database NPCs) and weapons as a **server-side** script sees them. Back to the [overview](server-objects.md).

Conventions: **R** read-only, **RW** read-write, **fn** function. Positions are tiles unless the member says pixels.

## Getting an NPC

```gs2
temp.n = findnpc("Boss");          // by name, null when missing
temp.n = findnpcbyid(1000);        // by id (database NPCs)
temp.list = level.npcs;            // NPCs of a level (on a gmap: of all its levels, ordered by id)
temp.near = this.level.findareanpcs(x, y, w, h);   // visible NPCs in a rectangle
```

- `findnpc(text)` on the `server` object treats a **string as a name** and a **number as an id**.
- `level.npcs` is a collection with `add` and `remove` (see [levels](server-objects-level.md#collections)); `level.npcs.add(x, y, script)` creates an NPC.
- `putnpc(x, y, script)` / `putnpc2(x, y, script)` (level functions, exactly 3 arguments) create a `LOCALN` NPC at a position.
- After `destroy()` or `scriptdone()` (below) do not keep the object.

## Where and what

| Member | Kind | Notes |
|--------|------|-------|
| `x`, `y` | RW | position in tiles (gmap tiles on a gmap) |
| `pixelx`, `pixely`, `pixelz` | RW | pixels |
| `z` | RW | tiles |
| `level` | R | the level object (`null` for a weapon) |
| `name` | R | the NPC's name. Reserved: read-only on the object, not a variable you can declare ([Variables](../basics/variables.md#the-reserved-name-name)) |
| `id` | R | unique id |
| `npcsindex` | R | index in `level.npcs` |
| `width`, `height` | R | **tiles** (shape pixels / 16) |
| `image` | RW | image; `setimg` also shows the NPC |
| `visible` | RW | visibility |
| `layer` | RW | draw layer as scripts number it; a negative write is ignored |
| `z2` | RW | height among the [tile layers](tile-layers.md#links-and-npcs-on-a-layer) at which players meet the NPC and at which it is drawn, 0 to 200, `-1` for none (every height). From client 7.048 |
| `dir`, `sprite`, `ani`, `aniparams`, `attr`, `colors`, `red`, `green`, `blue`, `alpha`, `mode`, `rotation`, `zoom`, `stretchx`, `stretchy` | RW | same members as a player (see [player](server-objects-player.md)); NPC values have **no limits** |
| `attr` on a database NPC | RW | `attr[1]..attr[255]`; all of them are saved with the NPC (servers older than client 7.021 saved only the first 30) |
| `chat` | RW | text shown above the NPC |
| `nick` | RW | |
| `head`/`headimg`, `body`/`bodyimg`, `sword`/`swordimg`, `shield`/`shieldimg`, `horseimg` | RW | character images (cropped to 123 / 200 / 120 / 200 / 200 characters) |
| `hearts`, `ap`, `arrows`, `bombs`, `darts`, `glovepower`, `rupees` / `pax` | RW | stored values, no limits |
| `hp`, `mp` | plain | **not inherited**: ordinary script variables on NPCs |
| `actionplayer` | R | the player that triggered the last action |
| `dontsave` | RW | do not save the NPC |
| `save` | RW | the save slot index |
| `savelocally` | RW | works with the option `newnpcstorage` |
| `timeout` | RW | seconds to the next `onTimeOut` (`0` stops it) |
| `hurtdx`, `hurtdy` | RW | knock-back |
| `isblockingprojectiles` | RW | |
| `peltwith*` | RW | pelt flags |
| `isweapon` | R | true only on weapons |

String properties are cropped to 223 characters by default. `x`/`y` on a gmap NPC are gmap tiles; the engine converts to the level's own pixels.

## Showing and hiding

| Function | Notes |
|----------|-------|
| `hide()`, `show()` | server-side visibility for everyone |
| `hidelocal()`, `showlocal()` | for the running client only |
| `setimg(image)` / `setimage(image)` | shows the NPC and resets the image part |
| `setimgpart(image, sx, sy, w, h)` | image part; values clamped (`0..16000`, size minimum 0); does **not** change visibility |
| `showcharacter()` | the NPC draws as a character: image `#c#`, animation idle/swim, `sword1.png`, `body.png`, `shield1.png`, `head26.png` and colors `2,5,18,5,18,0x12`. Set `this.body` yourself to override the body |
| `setcharani(animation, params...)` | animation of the shown character |
| `setchargender(text)` | `"male"`, anything else is female |
| `setbow(image)` | |
| `setcoloreffect(r, g, b, a)`, `seteffectmode(mode)`, `setzoomeffect(zoom)` | drawing effects |
| `drawaslight()` | layer 8 |
| `drawoverplayer()` | layer 1 |
| `drawunderplayer()` | layer -1 |
| `message(text)` | sets `chat` |

## Blocking, shape and collisions

| Function | Notes |
|----------|-------|
| `blockagain()` | blocks again, layer 0 |
| `blockagainlocal()` | blocks for the running client only |
| `dontblock()`, `dontblocklocal()` | stop blocking |
| `setshape(type, w, h)` | `type` must be `0` or `1` (else ignored); `w`/`h` in **pixels** |
| `setshape2(w, h, tilesArray)` | `w`/`h` in **tiles**; the shape is 16 * w by 16 * h; if the array holds fewer than `w * h` entries the shape is cleared |
| `canbecarried()`, `cannotbecarried()`, `canbepulled()`, `cannotbepulled()`, `canbepushed()`, `cannotbepushed()` | interaction flags |
| `canwarp()` | allows all links |
| `canwarp2()` | allows overworld links only |
| `cannotwarp()` | no links |
| `disabledamagereactions()`, `enabledamagereactions()` | |
| `onwall(x, y)`, `onwall2(x, y, w, h)`, `onwallpath(x, y, w, h, dx, dy)`, `noplayeronwall()`, `playeronwall()` | the level's wall tests with the NPC as the asker (see [levels](server-objects-level.md#positions-and-collisions)) |

## Movement and warping

| Function | Behaviour |
|----------|-----------|
| `move(dx, dy, time, options)` | tiles; `time` in seconds. `options` is a sum: time mode `&3` (0 scale, 1 scale if the start is more than 5 tiles away, 2 and 3 append), `+4` wall check, `+8` raise `onMovementFinished`, `+16` face the direction, `+32` water check, `+64` the client chooses the animation. Moves are always queued, at most 100, and run in 0.05 s ticks |
| `warpto(level, x, y)` | moves the NPC to the level, position in tiles (gmap tiles for a gmap). Returns whether the warp happened |
| `lay()`, `take()`, `take2(index)` | lay down / pick up carried objects |
| `carryobject(...)`, `throwcarry(...)` | carry / throw |

Patrolling, wandering, following, fleeing and noticing players without a timer of your own (`patrolpath`, `wanderaround`, `followtarget`, `fleefrom`, `walktoplace`, `watchplayers`): [NPCs that walk by themselves](npc-behaviour.md), from the GameServer that belongs to client 7.045.

## Timers, events and calls

| Function | Behaviour |
|----------|-----------|
| `settimer(delay)` | acts only when the argument is a number |
| `timereverywhere()` | lifts the hold of NPCs in levels without players (option `holdidlelevelnpcs`, default on, otherwise NPCs of a level no player is near are held) |
| `scheduleevent(delay, eventName, args...)` | the NPC variant: `int(delay * 20)` frames, the result must be above 0, otherwise it returns false |
| `registerTrigger(action, callback)` | registers a trigger; the action name is lower-cased |
| `setpm(callback)` | handler for private messages. Works **only** for the NPC named exactly `Control-NPC` |
| `trigger(eventName, args...)` | see [variables](server-objects-vars.md) |
| `hurt(power)` | damages the action player, power in half hearts |
| `shootarrow(dir)`, `shootfireball(dir)`, `shootfireblast(dir)`, `shootnuke(dir)` | projectile in a direction |
| `shootball(...)` | |
| `scriptdone()` | the NPC leaves `level.npcs`, `findareanpcs` and `getareanpcs`, gets no more server events, and **still shows on clients** |
| `destroy()` | removes the NPC |

## Show-image functions

The NPC functions `showimg`, `showimg2`, `showani`, `showani2`, `showtext`, `showtext2`, `showpoly`, `showpoly2`, `hideimg`, `hideimgs`, `findimg`, `changeimgcolors`, `changeimgmode`, `changeimgpart`, `changeimgvis`, `changeimgzoom` exist both as globals and as NPC members (`npc.showimg(...)`) and **act on the NPC they are called on**.

| Function | Arguments (index first) | Behaviour |
|----------|-------------------------|-----------|
| `showimg(index, image, x, y)` | | creates/replaces the image; layer = NPC layer + 1; `z` = the NPC's z |
| `showimg2(index, image, x, y, z)` | | same with a z |
| `showani(index, x, y, dir, ani)` | | image text `&<dir % 4>,<ani>` on the NPC's layer |
| `showani2(index, x, y, z, dir, ani)` | | |
| `showtext(index, x, y, font, style, text)` | | text shown as `@font@style@text` (empty font/style are left out) |
| `showtext2(index, x, y, z, font, style, text)` | | |
| `showpoly(index, points)` / `showpoly2(index, points)` | | polygon from the array of numbers (2D / 3D) |
| `hideimg(index)` | | hides one image |
| `hideimgs(start, end)` | | `end` must be `0..199` and not below `start` |
| `findimg(index)` | image object | creates an empty image at the NPC's place if there is none, so `findimg(i).rotation = ...` works before `showimg` |
| `changeimgcolors(index, r, g, b, a)` | | |
| `changeimgmode(index, mode)` | | |
| `changeimgpart(index, x, y, w, h)` | | only for an image that exists |
| `changeimgvis(index, layer)` | | only for an image that exists |
| `changeimgzoom(index, zoom)` | | |

- The **index must be a number from 0 to 199** and the argument count must be exact, otherwise the call does nothing. Argument numbers given as text are converted.
- Positions are in tiles of the level (gmap tiles on a gmap); on a NPC in a gmap the image's own position adds the gmap offset.
- All of them require the NPC to be in a level.

Members of a shown-image object (`findimg(i)`, `showimg` return): `alpha`, `blue`, `green`, `red`, `image`, `layer` (0..2 in the level, 2 above its NPC, 3 above everything in the level, 4 and up on the screen), `mode`, `parth`, `partw`, `partx`, `party`, `x`, `y`, `z`, `zoom` are read-write; `imageindex` is read-only. Writing a member sends it to the clients.

## Messaging

| Function | Notes |
|----------|-------|
| `sendtext(type, option, params...)` | to the hub; the answer comes as `onReceiveText(type, option, lines)`. The hub answers `lister` (`getaccountisgold`, `getitems`, `list`, `checkguildexists`, `checkinguild`); an `irc` text creates a bot in the hub chat |
| `requesttext(type, option)` | same, request form |

### Questions to the list server

`onReceiveText(type, option, lines)` gets the answer; `lines` is an array.

| Call | Answer: option and lines |
|------|--------------------------|
| `requesttext("lister", "list")` | `serverlist`: a line `name,name,players` for each server in the list |
| `sendtext("lister", "getaccountisgold", account)` | `accountisgold`: the account, `1` or `0` (`0` for guests and accounts that do not exist or are banned) |
| `sendtext("lister", "checkguildexists", guild)` | `guildexists`: the name, `1` or `0` |
| `sendtext("lister", "checkinguild", account, guild)` | `inguild`: both names and, for a member, the registered nickname and the rank (`10` leader, `2` officer, `1` recruiter, `0` member) |
| `requesttext("getmyrights", account)` | `myrights`, see [rights of an account](server-objects-player.md#rights-of-an-account) |

Other questions get no answer, and neither does any question while the server has no connection to the list server, so do not wait without a time limit. Limits: 64 lines and 4,096 characters a text; 300 texts at once and 20 more each second for the whole server.

### A bot in the network's chat

A script can put one bot into the chat that players see as "Global Chat":

```gs2
function onCreated() {
  sendtext("irc", "login", "HelpBot");
  sendtext("irc", "join", "#help");
}

function onReceiveText(texttype, textoption, textlines) {
  // privmsg: who wrote, the channel (or the bot's name), the message
  if (texttype == "irc" && textoption == "privmsg" && textlines[2] == "!players")
    sendtext("irc", "privmsg", textlines[1], "Online:" SPC allplayers.size());
}
```

- Sent: `login`, `join`, `part`, `privmsg`, `notice`, `topic`, `logout`. Received: `join`, `part`, `privmsg`, `notice`, `topic`, `addchanneluser`, `deletechanneluser`.
- A bot's name has 1 to 32 letters, digits, spaces and a few signs, and cannot be the name of an account. A server has at most 8 bots, a bot 10 channels.
- 10 lines at once and 2 more each second; a line has at most 2,048 characters.
- Guests have no chat. `player.sendtoirc(command, params...)` writes only to the chat window or RC of that player.

## Weapons

`this` in a weapon (`TServerWeapon`) has the NPC's table **minus** account, alpha, ani, aniparams, ap, bombs, chat, colors, dir, hearts, hp, id, the image-like members, level, levelname, x, y, width, height, save, sprite and a few others. It adds `isweapon` (true) and `objecttype()` returning `TServerWeapon`. A weapon has no position; use the event's `player`.

The client part of a weapon starts at the line `//#CLIENTSIDE` ([server and client](../basics/server-client.md)); the server compiles the text before it.

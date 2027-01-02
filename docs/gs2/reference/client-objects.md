# Client objects: what client-side scripts can call on NPCs, players, levels and show images

Members that client-side GS2 (after `//#CLIENTSIDE`) can use on the client's objects: the NPC (`this` in an NPC or weapon script), players, the level and show images. Unqualified calls resolve on `this`, so `showimg(...)` and `this.showimg(...)` are the same.

Server members of the same classes are in [server objects](server-objects.md), [server NPC](server-objects-npc.md), [server player](server-objects-player.md) and [server level](server-objects-level.md); members of every variable (`join`, `trigger`, `savestring`, `loadlines`, arrays, strings) are in [server objects: TScriptVar](server-objects-vars.md). Global functions are in [client globals](client-globals.md). GUI controls are in [GUI controls](gui-controls.md), particle emitters in [particle engine](particle-engine.md).

Class chain on the client: `TServerNPC` is a `TServerPlayer`, which is a `TGaniObject`, which is a level object. The main player is a `TPlayer` (a `TServerPlayer` too). A member of a base class works on every derived class.

Letters in signatures: `i` integer, `d` number, `s` text, `b` boolean, `o` object or array. `->` is the return value; `v` is none. Calls with **too few** arguments fail with `Not enough parameters for NAME (N needed, M given)` and return `0`; extra arguments are dropped (see [client globals](client-globals.md#how-a-call-is-checked)).

## NPC functions (`TServerNPC`)

### Showing things on the screen

All `show...` functions return the `TShowImg` object for `index` (see below), creating it when it does not exist, and reset it as a new show. `index` is any integer and identifies the image **of this NPC or weapon**.

| Function | Signature | Behaviour |
| --- | --- | --- |
| `showimg(index, image, x, y)` | `isdd -> o` | Shows the picture file `image` centred at world tile (x, y), at the height of the owner. Layer: one above the owner. A fresh `showimg` also clears the part set by `changeimgpart`. |
| `showimg2(index, image, x, y, z)` | `isddd -> o` | Same with an explicit height `z`. The fifth argument is the **height**, not a layer. |
| `showani(index, x, y, dir, ani)` | `iddis -> o` | Shows the animation `ani` facing `dir` (only `dir % 4` counts: 0 up, 1 left, 2 down, 3 right). Layer: **the same as the owner** (not above). `red`, `green`, `blue`, `alpha` and `mode` of the image colour the whole animation. |
| `showani2(index, x, y, z, dir, ani)` | `idddis -> o` | Same with height `z`. |
| `showtext(index, x, y, font, style, text)` | `iddsss -> o` | Shows text. `font` empty is the default font. `style` is a word list; letters in it include `c` (centre) and `r` (right-align) which move the text by half / the full part width. |
| `showtext2(index, x, y, z, font, style, text)` | `idddsss -> o` | Same with height `z`. |
| `showpoly(index, points)` | `io -> o` | Polygon from an array of points (the point format is not verified), polygon kind 2. |
| `showpoly2(index, points)` | `io -> o` | Polygon, kind 3. |
| `findimg(index)` | `i -> o` | Finds the image, or **creates an empty one** at the owner's position when it does not exist. |
| `hideimg(index)` | `i -> v` | Removes the image; nothing if it does not exist. |
| `hideimgs(first, last)` | `dd -> v` | Removes every image whose index is in `first..last` (both included). The range may be of any size: `hideimgs(0, 999999999)` removes them all. Nothing if `last < first`. |
| `changeimgvis(index, layer)` | `ii -> v` | Moves the image to a layer (below). Negative layers are ignored. |
| `changeimgcolors(index, r, g, b, a)` | `idddd -> v` | Colour and alpha of the image (0..1). |
| `changeimgmode(index, mode)` | `ii -> v` | Drawing mode: 0 add, 1 transparent, 2 subtract, 3 day/night. |
| `changeimgpart(index, x, y, w, h)` | `iiiii -> v` | Shows only that part of the picture, in pixels. |
| `changeimgzoom(index, zoom)` | `id -> v` | Zoom factor. |

The first argument of `changeimg*` is the index of an image that exists; for `changeimgvis` an unknown index is ignored, for the others it is unverified.

**Layers.** A script layer `L` becomes: `L < 0` ignored; `0..2` the owner's draw layer plus `L - 1` (so `1` is the owner's layer, `0` one below, `2` one above); `3` a fixed layer above the world objects; `4` or more become layer `L + 6`, and `4` is **layer 10, the screen**. For layer 10, `x` and `y` are **screen pixels** (also for `showimg`'s first positioning); for the other layers they are world tiles including the level's place in a gmap (`this.x` plus the level's column times 64).

**What `image` may be.** A picture file name, or a text that starts with `#` (polygon), `%` (textured polygon), `&` (animation, as `&dir,ani`) or `@` (text, as `@font@style@text`). A text starting with `ATTR` or `PARAM` names an attribute or animation parameter and is not a picture.

**Which images other players see (the "200 rule").** Only images attached to the **main player's weapons** (and its emoticon) with an index of **0 to 199** are sent to the server and shown to other players. Images with an index of **200 or more**, and all images of level NPCs, are local to the client. The sent copy has no particle emitter, whatever the index. In it, screen (layer 10) coordinates are clamped to 0..440 pixels and the other positions to -2..64 tiles of the level cell; colours and zoom are quantised (zoom in tenths, at most 20). Resending of all attached images happens about every 100 rounds.

### Look, movement and state

| Function | Signature | Behaviour |
| --- | --- | --- |
| `setimg(image)` | `s` | Shows the NPC with the picture; it stops being a character and forgets the shown part. |
| `setimgpart(image, x, y, w, h)` | `siiii` | Shows a part of the picture. `x`, `y` clamped to 0..16000, `w`, `h` at least 0; the NPC cannot be hit afterwards. |
| `setcharani(ani, params)` | `ss` | Plays the animation as the NPC's character (comma-separated `params`); the NPC loses its picture. |
| `setchargender(g)` | `s` | Character gender text. |
| `showcharacter()` | | The NPC looks like a standard character. Also set `this.body`. |
| `show()` / `hide()` | | Show / hide for everyone (the server is told). |
| `showlocal()` / `hidelocal()` | | Show / hide on this client only. |
| `setcoloreffect(r, g, b, a)` | `dddd` | Colour and alpha of the whole NPC (0..1); the properties `red`, `green`, `blue`, `alpha` do the same. |
| `seteffectmode(mode)` | `i` | Drawing mode 0 add, 1 transparent, 2 subtract, 3 day/night. |
| `setzoomeffect(zoom)` | `d` | Zoom (greater than 1) or shrink the NPC. |
| `drawoverplayer()`, `drawunderplayer()`, `drawaslight()` | | Draw layer relative to the player / as a light. |
| `message(text)` | `s` | The NPC says `text` (chat bubble). |
| `destroy()` | | Marks the NPC destroyed and tells the server to delete it (unless it shows its images through another object). |
| `move(dx, dy, time, options)` | `dddi` | Queues a smooth move by (dx, dy) tiles over `time` **seconds** (steps of 0.05 s). The queue holds at most 100 moves; a full queue, or a paused main player, empties it and puts the NPC at the start. Options: the help calls the low two bits the cache type (0, 1 cache, 2 append); the code reads them as the time mode: `0` scales the times of the queue so that all moves fit in the time given, `1` scales only when the move starts more than 5 tiles (x and y together) from the NPC, `2` and `3` do not scale. Add `4` check blocking, `8` raise `onMovementFinished` when done, `16` face the move direction, `32` water check, `64` play walk animations. |
| `setshape(kind, w, h)` | `iii` | `kind` 1: rectangular blocking shape of `w` x `h` **pixels**; `kind` 0 removes it; other kinds ignored. |
| `setshape2(w, h, tiles)` | `iio` | Tile-grid blocking, `w` x `h` **tiles of 16 pixels**; `tiles` is an array with at least `w*h` tile types, otherwise the shape gets no size. |
| `blockagain()`, `dontblock()` | | Blocking on / off (server is told). `blockagainlocal()`, `dontblocklocal()` do it on this client only. |
| `canbepushed()`, `cannotbepushed()`, `canbepulled()`, `cannotbepulled()`, `canbecarried()`, `cannotbecarried()` | | Interaction flags. |
| `timereverywhere()` | | Listed in the client's help; behaviour not verified. |

### Items, carrying and shots

| Function | Signature | Behaviour |
| --- | --- | --- |
| `hurt(amount)` | `i` | The NPC hurts **the player of this client** with `amount` **half hearts**, as an NPC standing where it stands. It does nothing when there is no player or the player cannot be hit. (It does not damage an NPC.) |
| `lay(item)` | `s` | Puts the named item on the ground in the level of the player the script runs for; position depends on where the player stands relative to the NPC's middle. Not on an Alpaxis 2002 server. |
| `take(item)` | `s` | The NPC takes the first item of that name within `half its diagonal + 10` tiles of its middle. The server is told; the item is removed. |
| `take2(n)` | `i` | Takes item number `n` of the level's items. |
| `takehorse(n)` | `i` | A character takes horse number `n`; its animation becomes `ridestill`. |
| `carryobject(name)` | `s` | A character carries `bush`, `sign`, `vase`, `stone`, `blackstone`, `bomb`, `hotbomb`, `superbomb`, `joltbomb`, `hotjoltbomb` or `none`. |
| `throwcarry()` | | Throws what the NPC carries (needs a character in a carry animation). |
| `setbow(params)` | `s` | Parameters of the bow animation sprite. |
| `shootarrow(dir)`, `shootfireball(dir)`, `shootfireblast(dir)`, `shootnuke(dir)` | `i` | Shoot in direction `dir` (0 up, 1 left, 2 down, 3 right). |
| `shootball()` | | Shoots a ball at the player the script runs for, starting two tiles from the NPC's middle, one tile per step. |

### Properties of `TServerNPC`

| Property | Type | Access | Notes |
| --- | --- | --- | --- |
| `x`, `y` | number | read, write | Position in tiles, **relative to the level**. |
| `width`, `height` | number | read | Size in tiles. |
| `image` | text | read, write | Picture file. |
| `visible` | boolean | read, write | Writing calls `show()` / `hide()`. |
| `layer` | integer | read, write | Draw layer. |
| `sortoffset` | number | read, write | Tiles added to the depth the NPC is drawn at; see [below](#drawing-depth-sortoffset). |
| `sprite` | integer | read, write | Sprite number. |
| `hearts`, `hp` | number | read, write | The same value. |
| `swordpower`, `shieldpower` | integer | read, write | |
| `horseimg` | text | read, write | |
| `isblocking`, `isblockingprojectiles` | boolean | read, write | `isblocking` overrides what the server sent. |
| `hurtdx`, `hurtdy` | number | read, write | Direction the NPC is pushed. |
| `actionplayer` | integer | read | Number of the player of the running event, `-2` without event or connection. |
| `npcsindex` | integer | read | Position in the `npcs` array. |
| `peltwithnpc`, `peltwithbush`, `peltwithsign`, `peltwithvase`, `peltwithstone`, `peltwithblackstone` | boolean | read | Valid inside `onWasPelt`: what landed on the NPC. |
| `save` | object | read | The NPC's saved-variable object. |

### Drawing depth: `sortoffset`

Players and NPCs of the same layer are drawn over or under each other by their depth. An NPC's depth is its position plus 3 tiles, whatever its picture. For a tall picture that something can walk behind (a billboard, a tree), `sortoffset` moves that depth to the picture's base: with the top at `y` and the base `h` tiles lower, use `h - 3`. Combine it with `setshape2` to block only the feet.

```gs2
//#CLIENTSIDE
function onCreated() {
  setimg("tree.png");              // 6 tiles high
  this.sortoffset = 6 - 3;         // drawn by where the trunk stands
}
```

## Members of `TGaniObject` (every NPC, player and weapon object)

| Member | Type | Access | Notes |
| --- | --- | --- | --- |
| `ani` | object | read, write | Current animation. Takes a name or, from client 7.025, the `ani` of another object (`this.ani = player.ani;`), without its parameters. `aniparams` (text) and `anistep` (integer) are read only. |
| `dir` | integer | read, write | 0 up, 1 left, 2 down, 3 right. |
| `body`, `bodyimg`, `head`, `headimg`, `shield`, `sword` | text | read, write | Look images. |
| `colors` | object | read | The colour slots (skin, coat, sleeves, shoes, belt); from client 7.048 each also takes [`#rrggbb`](server-objects-player.md#hex-colors). `attr` holds the attributes `attr[1]` to `attr[255]` (see [Animations](../formats/older-animations.md#82-attributes-attr1attr255)). |
| `sprite` | integer | read, write | |
| `gmap` | object | read | The gmap the object is on. |
| `attachedtoobject` | object | read | `attachid`, `attachtype` (integers) describe the attachment. |
| `rotation` | float | read, write | Degrees. `rotationcenter` (text `"x,y"`, sixteenths of a tile) only works with `useowncenter = true`. |
| `stretchx`, `stretchy`, `zoom` | float | read, write | |
| `red`, `green`, `blue`, `alpha` | float | read, write | Colour effect, 0..1. |
| `mode` | integer | read, write | 0 add, 1 transparent, 2 subtract, 3 day/night. |
| `setcoloreffect(r, g, b, a)`, `seteffectmode(mode)` | | | As above. |

## Players: `TServerPlayer` (other players and NPCs that act like players)

| Member | Type | Access | Notes |
| --- | --- | --- | --- |
| `account`, `communityname`, `nick` | text | read; `nick` read, write | |
| `id`, `playersindex` | integer | read | Server id / position in `players`. |
| `x`, `y` | number | read, write | |
| `head`, `headimg`, `horseimg`, `shieldimg`, `swordimg` | text | read, write | `shieldimg` / `swordimg` only for GS1; use `shield` / `sword`. |
| `headset` | integer | read, write | |
| `ap`, `mp`, `bombs`, `darts`, `glovepower`, `rupees`, `pax` | integer | read, write | `pax` is the same money as `rupees`, on clients after 7.035. |
| `hearts`, `hp` (number), `fullhearts`, `maxhp` (integer) | | read | |
| `swordpower`, `shieldpower` | integer | read | |
| `chat` | text | read, write | |
| `chatoffset` | text | read, write | `"deltax,deltay"`: moves chat and emoticons for big characters; chat uses `deltay` only. |
| `guild` | text | read | |
| `isadmin`, `isfemale`, `ismale`, `isbuddy` (read, write), `isignored` (read, write), `isignoring`, `isloggedin`, `isexternal`, `ischannel`, `ischannelopen`, `ischanneluser`, `attached`, `paused` (read, write) | boolean | | |
| `isblocking` | boolean | read, write | Blocking for **this client only**. |
| `language`, `languagedomain`, `platform` | text | read | Name and code of the language: [translations](translations.md). |
| `castshadow` | integer | read, write | The shadow it throws in a `Light` with `castshadows`, also on NPCs and images: [shadows on the ground](client-shaders.md#castshadow). Client 7.030. |
| `levelname` | text | read | Level the player is in, even if it is not loaded. |
| `mapicon` | object | read | A `TDrawingPanel` on the mini-map. |
| `messagebubble`, `playerlisticon` | integer | read | |
| `rating`, `ratingd` | number | read | |
| `attachedtoobject` | object | read, write | |
| `isguildpm()`, `ismasspm()`, `pmswaiting()`, `openexternalhistory()` | `-> b` | function | Info about private messages. |
| `openexternalpm(showSent)` | `b -> b` | function | Opens a PM window; with `true` shows the message the player sent, else a blank one. |
| `showprofile()` | | function | Raises `onOpenProfileWindow(player)`. |

## The local player: `TPlayer` (`player` in a weapon script)

Everything of `TServerPlayer` plus:

| Member | Type | Access | Notes |
| --- | --- | --- | --- |
| `alliedguilds` | text | read, write | Guilds that do not hurt the player. |
| `ap`, `chat`, `hearts`, `hp`, `horseimg`, `sprite`, `shield`/`shieldimg`, `sword`/`swordimg` | | read, write | |
| `defaultwalkspeed` | number | read, write | Default 0.5. |
| `diagonalwalkspeed` | number | read, write | Default 1.0; `0.7071` equalises diagonal speed. |
| `freezetime` | number | read, write | |
| `isinvincible`, `isinvincible2` | boolean | read, write | `isinvincible2` also covers bombs and lava. |
| `isjumping`, `hurt`, `hurted`, `isobserver`, `map`, `onhorse`, `online`, `reading`, `swimming` | boolean | read | |
| `hurtdx`, `hurtdy`, `hurtpower` | number | read | |
| `letters` | text | read, write | |
| `nick` | text | read | |
| `playerlisticon` | integer | read, write | |
| `paused` | boolean | read, write | |
| `zoomfactor` | float | read, write | The factor set by Alt+8/9 (needs the zoom feature). |
| `camerasize` | text | read, write | Camera size with the new tile maps. |
| `tilemap` | object | read | Current tile map (new tile maps). |
| `z2` | integer | read, write | Height level among the [tile layers](tile-layers.md#putting-a-player-among-the-layers-playerz2), 0 to 200. Other players see it. Client 7.0.1.9 and later. |
| `weapon`, `weapons` | object | read | Selected weapon / all. |
| `showemoticonbykey(vk)` | `i` | function | Shows the emoticon of a key (`VK_A` or `getascii("a")`). |
| `showemoticon(file)`, `hideemoticon()` | | function | |
| `scrollsign(action)` | `i` | function | While reading a sign: scroll one page (`0` up, anything else down). |
| `hidesign()` | | function | Stop reading. |
| `getnohit(name)` | `s -> i` | function | Error code telling whether the player can be hurt. |
| `findweapon(name)` | `s -> o` | function | A weapon by name. |

## The level: `TServerLevel` (`level`)

| Member | Signature / type | Behaviour |
| --- | --- | --- |
| `width`, `height` | integer, read | Size in tiles. |
| `tilelayercount` | integer, read and write | Number of tile layers. |
| `tilelayers` | array, read | The layers of tiles: position, colour, drawing over the players (`z2`) and tiles. See [Tile layers](tile-layers.md). |
| `tilemap` | object, read | The tile map in the new level format. |
| `isnopkzone`, `nopkzone` | boolean, read and write | Same value. |
| `issparringzone`, `compsdead` | boolean, read | |
| `getmappartfile(x, y)` | `dd -> s` | File name of a map part. |
| `findareanpcs(x, y, w, h)` | `dddd -> o` | Array of the NPCs in the rectangle. |
| `putbomb(power, x, y)`, `putbomb2(power, x, y, image)` | `idd`, `idds` | Classic bomb (default image `bomb1.png`). |
| `putexplosion(power, x, y)`, `putexplosion2(a, b, x, y)` | `idd`, `iidd` | Explosion. |
| `puthorse(image, x, y)` | `sdd` | A horse. `removehorse(n)`, `testhorse(x, y)` (`-> i`). |
| `shoot(x, y, z, angle, zangle, strength, ani, params)` | `ddddddss` | Shoots a projectile. |
| `reflectarrow(n)`, `removearrow(n)`, `removebomb(n)`, `removeexplo(n)`, `removeitem(n)`, `removecompus()` | | Remove by number. |
| `hitcompu(a, b, x, y)` | `iidd` | Hit a baddy. |
| `setz(a, b, c, d, w, x, y, z)` | `iiiidddd` | Terrain height patch (eight numbers). |
| `testbomb(x, y)`, `testexplo(x, y)`, `testitem(x, y)`, `testsign(x, y)`, `testnpc(x, y)`, `tiletype(x, y)` | `dd -> i` | What is at the point: index or `-1`/type. |

## Show images: `TShowImg`

The object `showimg(...)` returns. Properties:

| Property | Type | Notes |
| --- | --- | --- |
| `x`, `y`, `z`, `width`, `height` | number | Position (see layers above), and size. |
| `image` | text | The string described above (`#`, `%`, `&`, `@` prefixes). |
| `ani`, `dir` | text, integer | Animation and direction when the image is an animation. `playerlook` (boolean, read and write): take head, body, sword, shield and `attr[]` from the owner; set it to `false` to set `showimg.actor.head` etc. yourself. `actor` (object, read only). |
| `text`, `font`, `style`, `textshadow`, `shadowoffset`, `shadowcolor` | | Text images. `code` is the old form `font@style@text`. |
| `polygon` | object | Polygon points; `dimension` integer. |
| `flashfile` | text | A Flash file. |
| `layer` | integer | Script layer (same mapping as `changeimgvis`). |
| `red`, `green`, `blue`, `alpha`, `mode` | float, float, float, float, integer | Colour effect and drawing mode. |
| `partx`, `party`, `partw`, `parth` | integer | Shown part. |
| `rotation`, `spin`, `stretchx`, `stretchy`, `zoom` | float | Transform. `rotationcenter` (text) only with `useowncenter = true`. |
| `position` | text | Position as text. |
| `imageindex` | integer, read | The index given to `showimg`. |
| `attachtoowner` (boolean), `attachoffset` (text) | | Keep the image attached to its owner at an offset. |
| `castshadow` | integer | The [shadow](client-shaders.md#castshadow) it throws: `-1` by its layer, `0` none, `1` always, `2` only the shadow. |
| `emitter` | object, read | The particle emitter (see [particle engine](particle-engine.md)); `uniqueparticle`, `angle`, `lifetime`, `movementvector`, `speed`, `zangle` and `sound` configure its particles. |

## Notes on units

- Positions are **tiles** (1 tile = 16 pixels) except where "pixels" is written: `setshape`, `changeimgpart`, `hitobjects`, screen layer images.
- Angles in `rotation` are degrees; `arccos`/`arcsin`/`degtorad` use radians.

## Alpaxis additions

Objects and controls added by the Alpaxis client. Each has its own page.

| Page | What it covers |
| --- | --- |
| [Shaders and lights](client-shaders.md) | `new Shader("function")` (pixel shaders on images, GUI controls, particles and whole-view scene passes), `Light`, shadows on the ground (`castshadows`, `castshadow`), `setshadowcaster` |
| [ParticleSystem](particle-system.md) | `new ParticleSystem()`: emission shapes, sprite sheets, walls, trails, falling particles, weather over the whole view |
| [GuiHtmlCtrl](gui-html-ctrl.md) | A control that draws HTML and CSS pages, with templates, events, popups, animation, web pages and videos |
| [Tile layers](tile-layers.md) | `level.tilelayers[n]`, layers drawn over the players, `player.z2` |
| [Login globals](login-globals.md) | The standard windows (F2 to F8, PMs, profile) from a script: replace them, turn their keys off, add entries to the F8 menu |
| [Gamepads](gamepads.md) | `gamepadcount`, `gamepadbutton`, `gamepadaxis`, motion sensors, `onGamepadButton`, gamepad keys |
| [Voice chat](voice-chat.md) | Microphone, voice recognition (`setvoicewords`, `onVoiceWord`) and the server side |

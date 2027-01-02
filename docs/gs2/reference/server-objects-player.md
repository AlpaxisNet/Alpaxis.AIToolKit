# TServerPlayer: the `player` Object

Members of a player as a **server-side** script sees it (NPC-Server, Alpaxis game server). Back to the [overview](server-objects.md) for how to obtain objects, argument conversion and units.

Conventions: **R** read-only, **RW** read-write, **fn** function. "Sends" means the change is replicated to the clients that draw it. Positions are in tiles, `pixel*` members in pixels. A "number" write that is out of the stated range is **ignored** (the old value stays) when the table says so, and **clamped** when it says clamp.

## Getting a player

```gs2
function onPlayerEnters() {
  player.chat = "Hello " @ player.nick;     // the event's player
}
function onCreated() {
  temp.p = findplayer("someaccount");       // null when offline
  if (temp.p != null) temp.p.chat = "hi";
}
```

- `player` exists only inside an event a player caused. Never store it in `this.` for a later timeout; store `player.account` and call `findplayer(account)` again (it can be `null`).
- `findplayer(text)` finds **clients** by account (case-insensitive). A number is read as its text. `findplayer2` and `findplayerbycommunityname` also take a community name or a player object; `findplayerbyid(id)` uses the player id; `findrc(account)` finds Remote Controls.
- A player object keeps working only while the player is online. After the player disconnects, writes do nothing useful and reads return the last values or defaults. Always re-find.

## Identity and state

| Member | Kind | Type / values | Notes |
|--------|------|---------------|-------|
| `account` | R | text | account name |
| `id` | R | number | player id of this session |
| `communityname` | R | text | community (display) name |
| `nick` | RW | text | nickname; sends. A parenthesized part is the guild, see `guild` |
| `guild` | RW | text | reads the guild in the nickname's parentheses. A write **rewrites the nickname** with ` (guild)` and sends the nickname only when it changed |
| `isadmin` | R | boolean | whether the player's IP is within the rights' IP range |
| `isstaff` | R | boolean | staff-list account (also true for a network staff session) |
| `adminlevel` | R | number | `1` for a staff-list account, otherwise `0` |
| `isclient` | R | boolean | a normal client connection |
| `isexternal`, `ischannel*`, `isbuddy`, `isignored`, `isignoring`, `isblocking` | R | boolean | relationship/connection flags of the shared character object |
| `isloggedin` | R | boolean | |
| `isobserver` | RW | boolean | observer mode |
| `ipaddress` | R | text | the address as text; empty when unknown |
| `ipaddresshash` | R | text | 32 hex digits of an HMAC of the address (stable per address; never reveals it) |
| `computerid` | R | number | the device id; `-1` without one |
| `computerfirstlogin` | R | number | derived from the address |
| `gameversion` | R | number | the build of the player's Alpaxis client, for example `7.022`; for a client that sent none, the number of its protocol version, or `0` |
| `platform` | R | text | the operating system of the client, for example `"android"` |
| `logintime` | R | number | time of login |
| `onlinetime` | R | number | seconds online |
| `lastdead` | R | number | |
| `trial` | R | number | `1` when the upgrade status is trial (guest), else `0` |
| `upgradestatus` | R | text | `"trial"` for a guest account, otherwise `"gold"` |
| `playersindex` | R | number | position in `level.players` |
| `saysnumber` | R | number | |
| `language`, `languagedomain` | RW | text | name (`Deutsch`) and code (`de`) of the language the client chose; a write is stored on the server, **not sent** to the client. See [translations](translations.md) |
| `hurtpower` | R | number | |
| `level` | R | level object | the player's current level (a gmap is one level). Do not assign |
| `levelname` | R | text | the level's name or `""`. **Writable only for script-made players** (`new TServerPlayer`) |
| `paused` | R | boolean | |

The help lists `version`, `pause`, `movementlimit`, `adminworlds`; they are not registered ([list](server-objects.md#help-members-that-are-not-implemented-on-alpaxis)).

## Position

| Member | Kind | Notes |
|--------|------|-------|
| `x`, `y` | RW | tile position (float). On a gmap: **gmap tiles** (`column * 64 + local`). A write outside the level is clamped to `0..64` (`-1..64` when the player is not on a gmap, as a player can stand just outside) |
| `z` | RW | height in tiles; `pixelz / 16` |
| `pixelx`, `pixely`, `pixelz` | RW | pixels |
| `dir` | RW | direction 0 up, 1 left, 2 down, 3 right; writing changes the sprite and sends |
| `sprite` | RW | byte (cast); `sprite = n` sets the animation `def[n]` |
| `layer` | RW | draw layer |

Move a player to another level or position with `setlevel2(level, x, y)` (below). Writing `x`/`y` only moves within the current level.

In a 3D map these do not count: use `player.place3d()`, `player.warp3d(x, y, z, turn)` and the other functions of [players in 3D maps](../3d/map-players.md).

## Appearance

| Member | Kind | Notes |
|--------|------|-------|
| `head`, `headimg` | RW | head image; sends |
| `body`, `bodyimg` | RW | body image; sends |
| `sword`, `swordimg` | RW | sword image (see `setsword` for the power) |
| `shield`, `shieldimg` | RW | shield image |
| `horseimg` | RW | |
| `bowimg` | RW | |
| `chat` | RW | chat bubble text; sends |
| `chatoffset` | RW | |
| `colors` | RW array | six colors (skin, coat, sleeves, shoes, belt, ...), index 0..5. Reading outside gives `null`, writing outside is ignored |
| `color` | RW | the shared colors member (unverified details) |
| `attr` | RW array | 255 animation attributes `attr[1]..attr[255]` (index **1-based**); a value is cut to 223 characters and sent only when it changes; an array is stored as its comma text; a write outside 1..255 is ignored and a read there gives `""`. Saved with the account. See [Animations](../formats/older-animations.md#82-attributes-attr1attr255) |
| `ani` | RW | the current animation (an animation object when read) |
| `aniparams` | RW | replaces the animation parameters |
| `anistep` | R | |
| `red`, `green`, `blue`, `alpha` | RW | color effect, kept within `0..1` in steps of 1/200; sent to the player and to everyone who sees them (see [color effects](#color-effects)) |
| `mode` | RW | draw mode: 0 add, 1 transparent, 2 subtract, 3 day/night (anything else becomes 0); sent |
| `rotation`, `rotationcenter`, `stretchx`, `stretchy`, `zoom`, `useowncenter`, `material` | RW | drawing effects |
| `canspin` | RW | status bit |
| `ishidden` | RW | status bit |
| `ismale`, `isfemale` | RW | sends the status |
| `headset` | R | |
| `playerlisticon` | RW | player list icon |

### Color effects

`player.red`, `green`, `blue`, `alpha` and `mode`, or `player.setcoloreffect(r, g, b, a)` and `player.seteffectmode(mode)`, color the whole player on every client that sees them. The clients need version 7.018 or later, and 7.019 to see the effect being taken away again (all four back to `1`).

```gs2
// A ghost: half transparent for everyone.
function onActionServerSide(cmd) {
  if (cmd != "ghost") return;
  player.seteffectmode(1);
  player.setcoloreffect(1, 1, 1, 0.5);
}
```

Color names accepted when assigning a color (`colors[i] = ...`, `setskincolor`): the 20 Alpaxis names (`white`, `yellow`, `orange`, `pink`, `red`, `darkred`, `lightgreen`, `green`, `darkgreen`, `lightblue`, `blue`, `darkblue`, `brown`, `cynober`, `purple`, `darkpurple`, `lightgray`, `gray`, `black`, `transparent`, matched with exact case) then the HTML names (`silver`, `maroon`, `fuchsia`, `lime`, `olive`, `navy`, `teal`, `aqua`, ... matched without case, index +20). A number is the color index and is clamped to the valid range; text that is not a name is read as the number it starts with.

### Hex colors

From client 7.048 and the GameServer that belongs to it. The colors of a character (`colors[0]` skin, `[1]` coat, `[2]` sleeves, `[3]` shoes, `[4]` belt) take any color as `"#rrggbb"`, besides the names and numbers:

```gs2
function onPlayerEnters() {
  player.colors[1] = "#ff8800";
  player.colors[2] = "orange";
  player.setbeltcolor("#3060c0");
}
```

- It works the same for players, NPCs and, on the client, animations of show images, and for `setskincolor`, `setcoatcolor`, `setsleevecolor`, `setshoecolor` and `setbeltcolor`.
- Reading gives the number of a color set by name or number, as before, and the text `#rrggbb` in small letters for one set that way.
- The code has exactly six hex digits. Any other text that begins with `#` is no color.
- The color is kept in the account of the player and in the files of the NPCs.

## Health, items and counters

| Member | Kind | Behaviour |
|--------|------|-----------|
| `hearts` / `hp` | RW | cut to half hearts and kept within `0..fullhearts` |
| `fullhearts` / `maxhp` | RW | limited by the option `heartlimit` (and at most 20); `0` minimum |
| `swordpower` | RW | within the option `swordlimit` (down to `-limit` with `healswords`) |
| `shieldpower` | RW | within `shieldlimit`, minimum 0 |
| `glovepower` | RW | minimum 0 |
| `bombpower` | RW | |
| `bowpower` | RW | |
| `mp` | RW | clamp `0..100` |
| `ap` | RW | alignment points; clamp `0..100` |
| `rupees` / `pax` | RW | a write **outside `0..999999999` is ignored** (not clamped) |
| `arrows` | RW | sends only when it changes |
| `darts` | RW | a write outside `0..99` is ignored |
| `bombs` | RW | a write outside `0..99` is ignored |
| `kills` / `deaths` | RW | minimum 0; writes are ignored when the option `dontchangekills` is on |
| `playerkiller` | RW | |
| `shootpower` | RW | byte |
| `letters`, `statusmessage`, `playerlistcategory`, `gmap` | RW | shared character members |
| `kingdom`, `rank`, `kingdommember` | RW | Alpaxis Kingdoms values |
| `rating`, `ratingd` | RW | rating and deviation; set and sent as one packed rating. The read is truncated to an integer |
| `carrysprite` | RW | byte of the carried object's sprite |
| `carriesbush`, `carriesstone`, `carriesvase`, `carriessign`, `carriesblackstone` | R | true when `carrysprite` is 1, 3, 5, 7 or 201 respectively |
| `carriesnpc` | R | true when a carried NPC is set |

Traps: a hearts write of `3.7` becomes `3.5`. Because out-of-range `rupees`, `darts` and `bombs` writes are **ignored**, `player.rupees = player.rupees + 1000000000` silently does nothing.

## Hits and kills

Since GameServer 1.0.89. A hit or a kill that a client reports counts only when the other player is in the same level, or near on the same map. A client can report one kill every three seconds. What a server script does to a player has no such limit, so an attack that reaches across a map belongs on the server.

From the same version a client gets no addresses of other players and cannot set its own community name, and a line break inside a text that a client sends is taken out.

## Flags, variables and weapons

| Member | Kind | Notes |
|--------|------|-------|
| `flags` | RW object | the account's flags as fields: `player.flags.quest = 1`. Assigning an empty text, or removing the field, deletes the flag. Written back when the script ends |
| `client`, `clientr` | RW object | the flag groups of the flags named `client.*` / `clientr.*`: `player.clientr.gold` is the flag `clientr.gold`. Nested names are nested fields; a name is exact (`Gold` and `gold` differ). Changes go back to the player's flags **when the script is done** or before `addweapon`, and are sent to the client |
| (own variables) | RW | any other member name you assign on a player is a flag **without a prefix** |
| `weapons` | R array | the player's weapons as weapon objects (read as their name), or the name text when the weapon object does not exist |
| `attached` | R | the NPC/player this player is attached to |
| `attachedtoobject` | RW | assign an NPC to attach (the same as `attachnpc`) |
| `attachid`, `attachtype` | R | |

```gs2
player.clientr.gold = (player.clientr.gold + 10);   // flag clientr.gold
if (player.hasweapon("Bow")) { ... }
```

## Functions

| Function | Returns | Behaviour |
|----------|---------|-----------|
| `setani(animation, params...)` | | plays an animation on the player; extra arguments are the animation parameters |
| `setcharprop(code, value)` | | `#1` sword, `#2` shield, `#3` head, `#5` horse, `#8` body, `#c` chat, `#n` nick, `#C0`..`#C4` colors |
| `setcoloreffect(r, g, b, a)` | | color effect, values 0..1, see [color effects](#color-effects) |
| `seteffectmode(mode)` | | draw mode 0..3 of the effect |
| `setbody(image)`, `sethead(image)` | | change the image |
| `setsword(image, power)`, `setshield(image, power)` | | image and power; power limited by the server options |
| `setgender(text)` | | only `"male"` or `"female"` is accepted |
| `setskincolor`, `setcoatcolor`, `setsleevecolor`, `setshoecolor`, `setbeltcolor` `(color)` | | name or number, see above |
| `setlevel2(level, x, y)` | | warps the player. **Exactly 3 arguments**, finite numbers, and the player must have a connection. `x`/`y` in tiles of the level (gmap tiles for a gmap) |
| `freezeplayer(seconds)` | | freezes the player; what the argument means is unverified (the generic help says seconds) |
| `freezeplayer2()` | | freezes until `unfreezeplayer()` |
| `unfreezeplayer()` | | |
| `disableweapons()`, `enableweapons()` | | changes the weapons status and sends it |
| `attachnpc(npc)`, `detachnpc()` / `detachplayer()` | | attach/detach. `npc` may be an NPC object or a positive whole id |
| `addweapon(name)` | boolean | gives a weapon. A default weapon (`bow`, `bomb`, `superbomb`, `fireball`, `fireblast`, `nukeshot`, `joltbomb`) is sent as a default-weapon packet and returns true. An unknown weapon returns **false**. A weapon the client already has is not sent again. The `client`/`clientr` changes are committed **before** the weapon is sent. During login the weapons go with the login packets |
| `removeweapon(name)` | boolean | true when removed, false when the player had no such weapon; the client is told |
| `hasweapon(name)` | boolean | |
| `findweapon(name)` | object | the weapon object |
| `callweapon(index, event, args...)` | | call an event of the player's weapon (index into `weapons`) |
| `hasright(rights, file)` | boolean | folder rights check; a path starting with `levels/` is mapped to the game files folder |
| `hasrightflag(name)` | boolean | admin right by name (the help's names in any case, plus older names); `"invisible"` is false |
| `say(textOrIndex)` | | shows a sign text: a whole non-negative number takes the sign `level.signs[index]`; `"\n"` becomes `#b` |
| `say2(text)` | | shows the text itself |
| `sendpm(message)` | | private message from the NPC-Server (id 2) |
| `sendrpgmessage(message)` | | RPG window message |
| `sendtorc(message)` | | message to the RCs |
| `sendtoirc(command, params...)` | | an array argument contributes its elements |
| `sendping()` | request object | see [ping requests](server-objects-other.md#ping-requests) |
| `getpersonaluploadfolder()` | text | `personaluploads/<account>/` (unsafe characters become `_`) |
| `triggeraction(x, y, action, params...)` | | sends the trigger to the client; `x` and `y` are sent doubled, as bytes. |
| `triggerclient(type, action, params...)` | | `type` is `"gui"` or `"weapon"`; the packet action is `clientside,<action>,<params quoted>` |
| `saveaccount()` | 1 | only for script-made players (see below) |
| `loadaccount()` | | only for script-made players |
| `destroy()` | | only for script-made players |
| `objecttype()` | text | `TServerPlayer` |

### Traps

- `setlevel2` with the wrong number of arguments, or non-finite numbers, does nothing.
- `triggeraction` values in bytes: positions are `int(x * 2)`; do not pass large coordinates.

## Rights of an account

Server side only; a client script gets no answer. `requesttext("getmyrights", account)` in an NPC or the server side of a weapon gives that script `onReceiveText` with the type `myrights`, the account as asked and the rights as lines. It works for accounts that are offline too, and without a connection to the list server. An account the server does not have gives no lines.

The lines are one `key=1` or `key=0` per right (`warptoxy`, `warptoplayer`, `warpplayers`, `updatelevel`, `disconnectplayers`, `viewattributes`, `setattributes`, `setownattributes`, `resetattributes`, `adminmessage`, `changerights`, `banplayers`, `changecomments`, `changestaffaccounts`, `setserverflags`, `changeoptions`, `changefolderconfig`, `changefolderrights`, `NPC-Control`), then the folder rights, such as `rw levels/*`. For one right of a connected player, `player.hasrightflag("banplayers")` is shorter.

```gs2
function onCreated() {
  requesttext("getmyrights", "Account");
}

function onReceiveText(texttype, textoption, textlines) {
  if (texttype == "myrights")
    echo(textoption SPC "may ban:" SPC (textlines.index("banplayers=1") >= 0));
}
```

## Scripted players (`new TServerPlayer(account)`)

`new TServerPlayer("account")` creates a player for **reading and changing an account that may be offline**.

- Only an account with a file is loaded. Any other account gives a player with default values, and `saveaccount()` will **not** write it (a typo never creates an account).
- The player has no connection: nothing is sent to a client, and it is not in `allplayers`, `level.players` or any other list.
- `saveaccount()` returns `1` when the file was written (flags changed through `flags`, `client`, `clientr` are included). `loadaccount()` reloads from the file, discarding unsaved changes. `destroy()` makes later loads and saves do nothing and leaves the file as it is.
- After a load the event `onLoadedAccount` runs for the player (in joined classes, then in the creating script's `function Account.onLoadedAccount()` and `catchevent` handlers). A class joined right after `new` gets the first one.
- Every `new TServerPlayer("account")` makes a fresh player, loaded again from the file.
- Anything stored on a player's own members (`temp.p.score = 1`) is a flag **without prefix**.

```gs2
function onCreated() {
  temp.p = new TServerPlayer("offlineaccount");
  temp.p.clientr.coins = temp.p.clientr.coins + 5;
  temp.p.saveaccount();
  temp.p.destroy();
}
```

## Voice chat

How voice chat works, the client side and the server options are in [voice chat](voice-chat.md).

| Member | Kind | Type / values | Notes |
|--------|------|---------------|-------|
| `voicerange` | RW | number | tiles within which others hear the player. `-1` (default) uses the server option `voicerange` (32 unless set), `0` is the whole level area; a write below `-1` becomes `-1`. Not saved with the account |
| `voicemuted` | RW | boolean | `true`: the server drops the player's voice (nobody hears it, it is not recorded for `savevoice()`, no talking events). Default `false`; not saved with the account |
| `istalking` | R | boolean | `true` from `onStartedTalking` to `onStoppedTalking` |
| `savevoice()` | fn | text | saves the player's last 30 seconds of voice as an Ogg Opus file in `logs/voice` (`logs/voice/account_yyyyMMdd-HHmmss.opus`, UTC) and returns its path in the server's folder; an empty text when the player said nothing in that time. Silences are left out |

The events `onStartedTalking(pl)` and `onStoppedTalking(pl)` are in [server events](server-globals-events.md#voice-chat-events).

```gs2
function onPlayerEnters() {
  player.voicerange = 0;   // the whole stage hears the speaker
}
function onPlayerLeaves() {
  player.voicerange = -1;
}
```

## Events related to the player's appearance

`onBodyChanges`, `onHeadChanges`, `onNickChanges` and `onSwordChanges` (new value, then old value) are raised for changes that **the client** makes. A script that writes `player.body` does not raise them.

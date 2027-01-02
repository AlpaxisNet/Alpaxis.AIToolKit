# Client globals reference

Every global function, variable and event that **client-side** GS2 can use: code after `//#CLIENTSIDE` in weapons, NPCs and classes, and the scripts of GUI controls. Where an older help text or an older page of this documentation disagrees with the client, the client's behaviour is documented and the difference is listed in [Differences from older pages](#differences-from-older-pages). "Unverified" marks a statement that has not been confirmed.

What the server (NPC-Server) offers is in [server globals](server-globals.md); the language itself is in [functions](../basics/functions.md), [events reference](events-reference.md) and the compiler pages ([compiler reference](compiler-reference.md), [runtime calls](runtime-calls.md)).

## Pages

| Page | Topics |
| --- | --- |
| [Player, world, combat and server requests](client-globals-player-world.md) | `freezeplayer`, `setani`, features and default controls, camera (`setfocus`, `worldx`), `onwater`, finders, `hitplayer`, `triggeraction`, `triggerserver`, `sendtext` |
| [Input, screen, text measuring, GUI and screenshots](client-globals-screen-input-gui.md) | `keydown`, mouse variables, window, `gettextwidth`, `wraptext`, `pushdialog`, `makescreenshot2`, video |
| [Sound, images, files, downloads, web, time, text, crypto](client-globals-files-sound-net.md) | `play`, `getimgpixel`, file rules, `requesturl`, `formattimestring`, `findpathinarray`, `md5` |
| [Variables and `$pref` preferences](client-globals-variables.md) | `gravity`, `weapons`, `timevar`, `$pref::audio::sfxvolume`... |
| [Restrictions](client-restrictions.md) | what links, files and web requests of a script may not do since client 7.038 |
| [Level scripting](level-scripting.md) | `.apx` levels: `findspot`, `findarea`, `findzone`, marks, `loadtiledef`; `.apa` animations: `anipoint`, `onAniEvent` |
| [Voice chat](voice-chat.md) | microphone preferences, `setmicrokeypressed`, `getmicrogain`, `mutevoice`, voice recognition (`setvoicewords`, `onVoiceWord`); the server side (`player.voicerange`, `onStartedTalking`, options) |
| [Mouse capture](mouse-capture.md) | `capturemouse`, `hidemouse`, `onMouseCaptureMove` (client 7.043) |
| [VR](../3d/vr-client.md) | `vractive`, `vrhead`, `vrhand`, `vrpointer`, `attachtohand`, `showvrpanel`, `onVRButton` (client 7.048) |
| [Fonts of a server](fonts.md) | Own `.ttf` files for `showtext`, controls and HTML windows |
| [3D maps](../3d/map-clientside.md) | `find3d`, `addbox3d`, `toscreen3d`, `look3d` and the others (client 7.043) |
| [3D: own character, other players, shared values](../3d/map-client-character.md) and [screens, cameras](../3d/map-client-screens.md) | `body3d`, `camera3d`, `players3d`, `share3d`, `signal3d`, `showgui3d`, `addcamera3d` (from client 7.045) |
| [Camera shots](camera-shots.md) | `playcamerashots`, `setcamerabars`, `shakecamera` (from client 7.045) |
| [Events](client-globals-events.md) | universe events (`onPlayerLogin`...), object events (`onKeyPressed`, `onWasHit`...), named events, exact arguments |
| [Client objects](client-objects.md) | NPC members (`showimg`, `move`, `setshape`), `TGaniObject`, `TServerPlayer`, `TPlayer`, `TServerLevel`, `TShowImg` |

## How a call is checked

Every registered function has a **signature**, one letter per parameter. The machine converts the arguments by letter before the function runs:

| Letter | Argument is converted to |
| --- | --- |
| `b d f i u` | a number (`b` boolean, `i` integer, `u` unsigned integer, `d`/`f` floating point). Text that is not a number reads as `0`. |
| `s c` | a text (a number becomes its text). |
| `o` | an object: a name is looked up as a variable, creating a missing member. `0`/missing gives no object. |
| `X` | all remaining arguments: a single value becomes a temporary variable, several become an **array**. Used by `callnpc`, `callweapon`, `triggeraction`, `sendtext`. |

Rules that follow from the machine:

- **Too few arguments.** The call is not made, the script log gets `Not enough parameters for NAME (N needed, M given)` and the call returns `0`. `N` counts the signature letters (without a trailing `X`).
- **Too many arguments** are dropped silently, **except** when the signature **ends in `s`**: then every extra argument is appended to that last text as a comma-separated list, each item quoted when it contains a comma or a quote. This is how `triggerserver("gui", "Weapon", "action", p)` works: the text after `"gui"` is `Weapon,action,p`.
- A call to a function that does not exist, or that the script may not call, returns `0`. It is logged (`Function NAME not found` / `not accessible`) only when the script log of missing functions is on (`scriptlogmissingfunctions`).
- Function and variable names are **case-insensitive** (`SetAni`, `setani`). Object member names such as `player.nick` are found without regard to case on the client too.
- Return letters: `v` none (returns `0`), `b` boolean (`1`/`0`), `i`/`u` integer, `d`/`f` number, `s` text, `o` object (`0` when none).

## Internal `adventure_` and `tclient_` functions

Functions whose names start with `adventure_` need an **access level** of the running script of at least 1; `tclient_` functions at least 2. A script's level is the one of the object it belongs to: weapons get the value of `IsOffline()`, which is **0 on a normal game server, 1 on the login server and 2 in the offline server**; GUI controls built by the client itself get 2. A call below the needed level silently does nothing (no log line, returns `0`). Ordinary NPC and weapon scripts of a game server therefore cannot use them. They exist for the login and launcher scripts.

The `tclient_*` functions are internal (`tclient_setplayerprops`, `tclient_setweapon`, `tclient_setscript`, `tclient_downloadadddata`, `tclient_setflagdata`, ...): the client calls them itself, scripts do not. They are not documented one by one.

The `adventure_*` functions, by purpose (level 1 or 2 only):

| Group | Functions |
| --- | --- |
| Program | `adventure_quit`, `adventure_restartapplication`, `adventure_reconnect`, `adventure_installgame(folder, desktopIcon, startMenu)`, `adventure_addmenulink(title, args, icon)`, `adventure_adddesktopicon(title, args, icon)`, `adventure_savegameoptions`, `adventure_setgamecontrolrecreate(b)`, `adventure_setremovevars(b)`, `adventure_runfailsafeconnector`, `adventure_getbuildtime`, `adventure_setframetick(ms)`, `adventure_getframetick` |
| Account | `adventure_geteditnickname`, `adventure_geteditaccountnames`, `adventure_setnickname(text)`, `adventure_setaccountname(text)`, `adventure_setpassword(text)`, `adventure_setchat(text)` (says a chat line as if typed) |
| System ids | `adventure_getosid`, `adventure_getnetworkid`, `adventure_getsystemid(0..3)` (product id hash, network id, volume serial hash, OS version), `adventure_getmacaddress` (six hex numbers, each padded to two characters with a **space**, not zero), `adventure_getserverip`, `adventure_getinstallationpath`, `adventure_getapplicationfolder(1 user folder, 2 program folder, other data folder)`, `adventure_getregistryvalue(key, name)`, `adventure_setregistryvalue(key, name, value)` |
| Window and input | `adventure_setfullscreen(b)`, `adventure_openserverlist`, `adventure_openexternalpm`, `adventure_openexternaloptions`, `adventure_invokekeyevent(type, key, text, modifiers)` (type 1 down, 4 repeat, other up), `adventure_invokemouseevent(kind, button, x, y, modifiers, useVideoArea)`, `adventure_settextedittext(control, text)`, `adventure_getcontrolbinding(action, slot)`, `adventure_setcontrolbinding(action, slot, key)`, `adventure_updatemidivolume`, `adventure_updatemp3volume`, `adventure_updateradiovolume`, `adventure_setallowrecordbyscript(b)` |
| Disk files | `adventure_fileexists`, `adventure_fileisfolder`, `adventure_filesize`, `adventure_getfilecontent(path)`, `adventure_getfilemodtimeglobal`, `adventure_setfilemodtime(name, time)`, `adventure_setfilemodtimeglobal(path, time)`, `adventure_getfolder(folder, pattern, files, folders)`, `adventure_opendefaultviewer(path)` (never opens `.exe`, `.bat`, `.sh`), `adventure_uploadfile(path)`. See [the folders they may use](#disk-functions-and-the-players-computer) |
| File dialog | `adventure_selectpath`, `adventure_selectfilesetfolder(index)`, `adventure_selectfilesetfolderbytext(name)`, `adventure_selectfileselect(name)`, `adventure_selectfileshowhiddenfiles(b)` |
| Server files | `adventure_requestfiledeletion(file)`, `adventure_requestfolderdeletion(folder)`, `adventure_requestfilerename(a, b)`, `adventure_requestfilesmove(a, b)`, `Adventure_requestDownload(file)`, `Adventure_requestUpdateCRC(file)`, `Adventure_requestUpdateModTime(file)`, `Adventure_setScriptedDownloadSystem(b)`, `Adventure_getScriptedDownloadSystem`, `Adventure_addFileToIgnore(file)`, `Adventure_clearFilesToIgnore` |

### Disk functions and the player's computer

No script can read the player's personal files or see which programs they run. The disk functions work only inside the client's own folders: the program folder, the data folder and the user folder (`adventure_getapplicationfolder`). `..` does not lead out of them. For a path anywhere else they act as if nothing were there:

| Function | Result outside the client's folders |
| --- | --- |
| `adventure_getfolder(folder, pattern, files, folders)` | empty array |
| `adventure_getfilecontent(path)` | empty text |
| `adventure_fileexists(path)`, `adventure_fileisfolder(path)` | `false` |
| `adventure_filesize(path)`, `adventure_getfilemodtimeglobal(path)` | `0` |
| `adventure_setfilemodtimeglobal(path, time)` | does nothing |

`adventure_setfilemodtime(name, time)` follows the [rules of script files](client-globals-files-sound-net.md#where-script-files-live) instead.

**Removed:** `adventure_getwindowlist()`, `adventure_setcheatwindows(list)`, `tclient_getwindowlist()` and `tclient_gethavewindow(name)`, which read the titles of the windows open on the player's desktop. Calling one does nothing.

## Server only, client only, both

"Both" means the name is registered on the server and on the client. Many behave the same (the server ports the client's code); a few differ.

| Class | Names |
| --- | --- |
| **Client only** (no server version; the NPC-Server ignores or lacks them) | everything about input, window and sound: `keydown`, `keydown2`, `keydownglobal`, `keyname`, `getkeycode`, `mousex`, `mousey`, `mousescreenx`, `screenwidth`, `play`, `play2`, `playlooped`, `stopmusic`, `setmusicvolume`, `setfocus`, `resetfocus`, `seteffect`, `worldx`, `worldy`, `screenx`, `screeny`, `gettextwidth`, `gettextheight`, `wraptext`, `wraptext2`, `pushdialog`, `popdialog`, `addcontrol`, `setcontentcontrol`, `makescreenshot*`, `openurl`, `getimgpixel`, `isimgpixeltransparent`, `preloadimage`, `preloadanimation`, `onwall`, `onwall2`, `testplayer`, `enablefeatures`, `enablemap`, `disablemap`, `enablepause`, `disablepause`, `showstats`, `setsword`, `setshield`, `triggerserver`, `sendtext`, `requesttext`, `setminimap`, `loadmap`, every `$pref::*` variable, and the events `onKeyPressed`, `onMouseDown`, `onControlKeyDown`, `onOpenProfileWindow` (see [client events](client-globals-events.md)) |
| **Both** (same name, may differ in details) | `findplayer`, `findplayerbyid`, `findplayer2`, `findnpcbyid`, `findlevel`, `findweapon`, `findnearestplayer(s)`, `getnearestplayer(s)`, `callnpc`, `callweapon`, `setani`, `setgender`, `sethead`, `setskincolor` and the other colour setters, `setplayerdir`, `freezeplayer`, `say`, `say2`, `triggeraction`, `onwater`, `onwater2`, `hitobjects`, `updateboard`, `serverwarp`, `getservername`, `fileexists`, `filesize`, `getfilemodtime`, `deletefile`, `decompressfile`, `findfiles`, `extractfile*`, `escapefilename`, `echo`, `trace`, `savelog`, `timevar`, `timevar2`, `getutctime`, `formattimestring`, `converttimetostring`, `lowercase`, `uppercase`, `strcmp`, `strequals`, `contains`, `regex*`, `randomstring`, `format2`, `escapestring`, `aindexof`, `arccos`, `arcsin`, `degtorad`, `radtodeg`, `getascii`, `getstringkeys`, `getcallstack`, `findobject`, `isobject`, all `vector*`, `rotation*`, `matrix*`, `box*`, `md5`, `sha256`, `checksum`, `base64*`, `des_*`, `aes_*`, `rc4_cipher`, `rsa_*`, `requesturl`, `requesthttp`, `urlencode`, `urldecode`, `resolvehost`, `parsejson`, `gravity`, `waterheight`, `allplayerscount`, `loadclass`, `noplayerkilling`, `attachplayertoobj`, `detachplayer`, `getz`, `getmapx`, `getmapy`, and the NPC members `showimg`, `showani`, `showtext`, `showpoly`, `findimg`, `hideimg`, `hideimgs`, `changeimg*`, `putbomb`, `puthorse`, `shoot`, `testnpc`, `tiletype`, `findareanpcs`. Server pages: [players, levels, NPCs](server-globals-game.md), [math and strings](server-globals-math-strings.md), [time and files](server-globals-time-files.md), [events](server-globals-events.md) |
| **Server only** (not registered on the client: found no client function of that name; a call returns `0`) | `addweapon`, `removeweapon`, `hasweapon`, `setplayerprop`, `setlevel`, `setlevel2`, `seturllevel`, `warpto`, `savelog2`, `sendtonc`, `triggerclient`, `toweapons`, `putnpc`, `requestsql`, `requestcurl`, `kingdom*`, `freezeplayer2`, `unfreezeplayer` (the client only has the internal `tclient_unfreezeplayer`), and the server events such as `onActionServerside`. Names such as `sleep`, `random`, `int`, `sin`, `printf`, `waitfor` are compiled by the compiler on both sides, see [compiler builtins](compiler-builtins.md) |

## Traps

| Trap | What actually happens |
| --- | --- |
| `showimg2`, `showtext2`, `showani2` extra parameter | It is the **height** `z`, not a layer. Use `changeimgvis` or `.layer` for layers. |
| `showimg` coordinates | World tiles (the level's place in a gmap included). On layer 10 (script layer 4 or higher) they are **screen pixels**. |
| The 200 rule | Only images of the main player's weapons with index 0..199 are sent to other players; index 200+ and every NPC image is local. A particle emitter is never sent. |
| `setani("walk")` | Needs both arguments (`setani("walk", "")`): one argument fails with `Not enough parameters`. |
| `hurt(n)` on an NPC | Hurts the **player** of this client, in half hearts. It does not hurt the NPC. |
| `hitplayer(index, power, x, y)` | `index` is the position in the **NPC's player list**, not the account or the `players` index; the hearts lost are `int(power) / 2`. |
| `worldx(sx, sy)` | The second argument is unused but required. `worldy` needs both. |
| `gettextheight` | Has **no text parameter** (size, font, style). |
| `wraptext` vs `wraptext2` | The first counts **characters**, the second **pixels** (and a size factor). |
| `gettextwidth` size | A **factor** of 24: `1.0` is 24 pixels, not "1 pixel". |
| `mousex` vs `mousescreenx` | `mousex` is world tiles, `mousescreenx` is pixels in the game view. |
| `play2(file, x, y, volume)` | A `volume` of 1 or more is replaced by the distance volume; use `0.99` for nearly full volume at a place. |
| `setsoundpitchbynote(file, base, wanted)` | Base note first, wanted note second. |
| `triggerserver(kind, ...)` | `kind` must be `weapon`, `gui` or `npc`; every other kind is dropped without a message. |
| `triggeraction` to your own weapons | An action raised for the main player by its own NPC does not reach its own weapons. |
| `findpathinarray` | The grid is an array of **columns** (`grid[x][y]`) and the start is `startX, startY`. |
| `randomstring` | Takes a **comma-separated list** and returns one entry; it does not make a random string of a length. |
| `escapestring` | Doubles a single quote (`''`), it does not put a backslash before it. |
| `sha256` | Returns the 32 raw bytes, not hexadecimal (unlike `md5`). |
| `isdemoversion()`, `ispremiumversion()`, `carriesnpc` | Always `false` in this client. |
| `getdisplaydevicelist()` | Always returns no list. |
| Key release | There is no `onKeyReleased`; releases arrive as `onKeyPressed(code, text, 0)`. |
| `onMouseDown` middle button | Raises no event. |
| Rounding | Do not use `floor`, `ceil`, `round` or `Math.floor` on Alpaxis (they return `0` silently); use `int()`. |
| Files | Reads and writes go through the script area; a path with no extension or a program extension is refused silently. See [files](client-globals-files-sound-net.md#where-script-files-live). |
| Time units | `move()` takes seconds; `freezeplayer`, `hideplayer`, `hidesword` take seconds clamped to 0..30. |

## Differences from older pages

These pages of this documentation say something the client's code contradicts. The older page keeps its text; this page and the pages above are the checked ones.

| Page | Claim | What actually happens |
| --- | --- | --- |
| [functions reference](functions-reference.md) | `showimg2(index, image, x, y, layer)`, `showtext2(..., layer, ...)`, `showani2(..., layer, ...)`: "with layer". | The extra parameter is the height `z`. |
| [functions reference](functions-reference.md) | `findpathinarray(grid, walkable, blocking, stop, nostop, startY, startX, maxLength)` and `grid[y][x]`. | `startX, startY`, and the grid is an array of columns `grid[x][y]`. `maxLength` is the number of nodes the search may expand (at most 10000). |
| [functions reference](functions-reference.md) | `hurt(damage)`: "Deals damage to NPC". | The client NPC function hurts the player of the client by `amount` half hearts. |
| [functions reference](functions-reference.md) | `freezeplayer2`, `unfreezeplayer` listed as player control functions. | Not registered for scripts on the client. |
| [functions reference](functions-reference.md) | `say2(text)`: "Displays text over player". | Opens the message (sign) window with the text; use `player.chat` for a bubble. |
| [functions reference](functions-reference.md) | `savelog(message)`: "Logs to F2 window". | Writes to the console like `echo`; no file. |
| [functions reference](functions-reference.md) | `setplayerprop`, `setlevel2`, `seturllevel`, `warpto`, `addweapon`, `removeweapon`, `hasweapon` in the NPC/player tables. | Server functions. They do not exist on the client. |
| [functions reference](functions-reference.md) | `showimg`: "index >= 200 is private, < 200 is public". | Only images of the main player's **weapons**, index 0..199, are sent to others; NPC images are never sent. |
| [functions reference](functions-reference.md) | `callnpc(id, params...)`: calls "NPC script by index". | Correct, but the first argument is the index in the `npcs` array of the client. |
| [events reference](events-reference.md) | `onKeyPressed(keycode, key, scancode)`. | `(code with modifier bits, typed text, down)`; the third value is `1`/`0`, not a scan code. |
| [events reference](events-reference.md) | `onKeyReleased(key, scancode)`. | Does not exist in the client's event table. |
| [events reference](events-reference.md) | `onMouseDown`/`onMouseUp` values: `"left"`, `"right"`, `"middle"`, `"double"`. | `"left"`, `"right"` and an extra `"double"` event. Middle raises nothing. |
| [events reference](events-reference.md) | `onPlayerLogin(account, communityname)` as a client event. | The client raises `onPlayerLogin(player, id)`. |

## Index of names

Alphabetical. `variable ($pref)` entries are preferences; `NPC function` and `NPC property` are members of `this` in an NPC or weapon script. The Where column links to the page with the entry.

| Name | Kind | Where |
| --- | --- | --- |
| `$pref::audio::choosenvoicecodec` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::microactivatebyvolume` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::microactivationlevel` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::microinputdevice` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::micronoisesuppression` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::microon` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::microvolumefactor` | variable ($pref) | [globals-variables](client-globals-variables.md), [voice chat](voice-chat.md#preferences) |
| `$pref::audio::midivolume` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::mp3volume` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::radiovolume` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::reversestereo` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::sfxvolume` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::audio::voicevolume` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::allowbyscript` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::area` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::audiobitrate` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::disabledaynight` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::format` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::fps` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::hideinterface` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::recordaudio` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::showmouse` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::size` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::capture::videobitrate` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::allowglobalpms` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::automapping` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::discord::clearpresence()` | function | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::details` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::isready` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::largeimage` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::largeimagetext` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::smallimage` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::smallimagetext` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::state` | variable ($pref) | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::discord::updatepresence()` | function | [globals-variables](client-globals-variables.md#status-on-discord) |
| `$pref::game::defaultfontname` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::defaultfontsize` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::discordpresence` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::displaytrayicon` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::dontsavepasswords` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::dontsavepms` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::filescan` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::gamepads` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::language` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::limitnicknames` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::loadbuddylistfromserver` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::mousespeed` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::nicknamelimit` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::nomassmessages` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::notoalls` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::showyourselfonbuddylists` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::game::utf8fontfile` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::net::logpackets` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::scripting::sockets` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::scripting::strictsockets` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::antialias` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::creases` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::defaultguistyle` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::externalguistyle` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::fps` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::fullscreenmode` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::glow` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::maxlights` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::refreshrate` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::resolution` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::screenshotformat` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::shadowquality` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::sunshadows` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::useopengl` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `$pref::video::windowmode` | variable ($pref) | [globals-variables](client-globals-variables.md) |
| `actionplayer` | NPC property | [objects](client-objects.md) |
| `addcontrol` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `adddnsentry` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `addtiledef` | function | [globals-player-world](client-globals-player-world.md) |
| `addtiledef2` | function | [globals-player-world](client-globals-player-world.md) |
| `addutf8fontrange` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `aes_decrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `aes_encrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `aindexof` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `allfeatures` | variable | [globals-variables](client-globals-variables.md) |
| `allowedimageanimations` | variable | [globals-variables](client-globals-variables.md) |
| `allowloginreconnect` | variable | [globals-variables](client-globals-variables.md) |
| `allplayerscount` | variable | [globals-variables](client-globals-variables.md) |
| `allrenderobjecttypes` | variable | [globals-variables](client-globals-variables.md) |
| `allstats` | variable | [globals-variables](client-globals-variables.md) |
| `arccos` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `arcsin` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `attachplayertoobj` | function | [globals-player-world](client-globals-player-world.md) |
| `attachtohand` | function | [VR](../3d/vr-client.md) |
| `base64decode` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `base64encode` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `blockagain` | NPC function | [objects](client-objects.md) |
| `blockagainlocal` | NPC function | [objects](client-objects.md) |
| `bodycacheperplayer` | variable | [globals-variables](client-globals-variables.md) |
| `boxcontains` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `boxcontainsvector` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `boxintersect` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `boxoverlaps` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `boxscale` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `callnpc` | function | [globals-player-world](client-globals-player-world.md) |
| `callweapon` | function | [globals-player-world](client-globals-player-world.md) |
| `canbecarried` | NPC function | [objects](client-objects.md) |
| `canbepulled` | NPC function | [objects](client-objects.md) |
| `canbepushed` | NPC function | [objects](client-objects.md) |
| `cannotbecarried` | NPC function | [objects](client-objects.md) |
| `cannotbepulled` | NPC function | [objects](client-objects.md) |
| `cannotbepushed` | NPC function | [objects](client-objects.md) |
| `canspin` | variable | [globals-variables](client-globals-variables.md) |
| `capturemouse` | function | [mouse capture](mouse-capture.md) |
| `carriesblackstone` | variable | [globals-variables](client-globals-variables.md) |
| `carriesbush` | variable | [globals-variables](client-globals-variables.md) |
| `carriesnpc` | variable | [globals-variables](client-globals-variables.md) |
| `carriessign` | variable | [globals-variables](client-globals-variables.md) |
| `carriesstone` | variable | [globals-variables](client-globals-variables.md) |
| `carriesvase` | variable | [globals-variables](client-globals-variables.md) |
| `carryobject` | NPC function | [objects](client-objects.md) |
| `changeimgcolors` | NPC function | [objects](client-objects.md) |
| `changeimgmode` | NPC function | [objects](client-objects.md) |
| `changeimgpart` | NPC function | [objects](client-objects.md) |
| `changeimgvis` | NPC function | [objects](client-objects.md) |
| `changeimgzoom` | NPC function | [objects](client-objects.md) |
| `checksum` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `clearemptyglobalvars` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `clearutf8fontranges` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `contains` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `convertlatintoutf8` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `converttimetostring` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `convertutf8tolatin` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `copystrings` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `cursoroff` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `cursoron` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `decompressfile` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `degtorad` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `deletefile` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `des_decrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `des_encrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `destroy` | NPC function | [objects](client-objects.md) |
| `detachplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `disable3d` | function | [3D view](../3d/scenes-and-assets.md#switching-to-the-3d-view) |
| `disableapnoheal` | variable | [globals-variables](client-globals-variables.md) |
| `disableapsaint` | variable | [globals-variables](client-globals-variables.md) |
| `disabledefmovement` | function | [globals-player-world](client-globals-player-world.md) |
| `disabledsoundeffects` | variable | [globals-variables](client-globals-variables.md) |
| `disablemap` | function | [globals-player-world](client-globals-player-world.md) |
| `disablenpchits` | variable | [globals-variables](client-globals-variables.md) |
| `disablenpconnpchits` | variable | [globals-variables](client-globals-variables.md) |
| `disablepause` | function | [globals-player-world](client-globals-player-world.md) |
| `disableselectweapons` | function | [globals-player-world](client-globals-player-world.md) |
| `disableweapons` | function | [globals-player-world](client-globals-player-world.md) |
| `dontblock` | NPC function | [objects](client-objects.md) |
| `dontblocklocal` | NPC function | [objects](client-objects.md) |
| `downloadfile` | variable | [globals-variables](client-globals-variables.md) |
| `downloadfiletofolder` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `downloadpos` | variable | [globals-variables](client-globals-variables.md) |
| `downloadsize` | variable | [globals-variables](client-globals-variables.md) |
| `drawallinsidenpcs` | variable | [globals-variables](client-globals-variables.md) |
| `drawaslight` | NPC function | [objects](client-objects.md) |
| `drawoverplayer` | NPC function | [objects](client-objects.md) |
| `drawunderplayer` | NPC function | [objects](client-objects.md) |
| `echo` | function | [globals-player-world](client-globals-player-world.md) |
| `emoticonchar` | variable | [globals-variables](client-globals-variables.md) |
| `enable3d` | function | [3D view](../3d/scenes-and-assets.md#switching-to-the-3d-view) |
| `enabledefmovement` | function | [globals-player-world](client-globals-player-world.md) |
| `enablefeatures` | function | [globals-player-world](client-globals-player-world.md) |
| `enableganimoviereposition` | variable | [globals-variables](client-globals-variables.md) |
| `enablemap` | function | [globals-player-world](client-globals-player-world.md) |
| `enablepause` | function | [globals-player-world](client-globals-player-world.md) |
| `enableselectweapons` | function | [globals-player-world](client-globals-player-world.md) |
| `enableutf8` | variable | [globals-variables](client-globals-variables.md) |
| `enableweapons` | function | [globals-player-world](client-globals-player-world.md) |
| `escapefilename` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `escapestring` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `escapestringkeepnewline` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `explodebomb` | function | [globals-player-world](client-globals-player-world.md) |
| `extractfilebase` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `extractfileext` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `extractfilename` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `extractfilepath` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `fileexists` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `filesize` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `fileupdate` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `fileupdateignore` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `findani` | function | [globals-player-world](client-globals-player-world.md) |
| `findfiles` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `findimg` | NPC function | [objects](client-objects.md) |
| `findlevel` | function | [globals-player-world](client-globals-player-world.md) |
| `findnearestplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `findnearestplayers` | function | [globals-player-world](client-globals-player-world.md) |
| `findnpcbyid` | function | [globals-player-world](client-globals-player-world.md) |
| `findobject` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `findpathinarray` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `findplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `findplayer2` | function | [globals-player-world](client-globals-player-world.md) |
| `findplayerbycommunityname` | function | [globals-player-world](client-globals-player-world.md) |
| `findplayerbyid` | function | [globals-player-world](client-globals-player-world.md) |
| `findweapon` | function | [globals-player-world](client-globals-player-world.md) |
| `focusx` | variable | [globals-variables](client-globals-variables.md) |
| `focusy` | variable | [globals-variables](client-globals-variables.md) |
| `format2` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `formattimestring` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `freeallresources` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `freefileresources` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `freezeplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `gamecontrolhasfocus` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `gameplugincookie` | variable | [globals-variables](client-globals-variables.md) |
| `gameversion` | variable | [globals-variables](client-globals-variables.md) |
| `getascii` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getbasepackage` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getboxcenter` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getcallstack` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getdesktopresolution` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getdisplaydevicelist` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getdownloadedupdatepackagesize` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getdownloadingpackage` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getdownloadingpackagescount` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getdownloadprogress` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getextension` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getfilemodtime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getgamesubversion` | function | [globals-player-world](client-globals-player-world.md) |
| `gethttprequest` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `gethttprequestforurl` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `gethttprequests` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getimgheight` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getimgpixel` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getimgwidth` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getkeycode` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getlastfiledownloadtime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getlastfilerequesttime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getlastwebdownloadtime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getlastwebrequesttime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getloginaccountname` | function | [globals-player-world](client-globals-player-world.md) |
| `getmapx` | function | [globals-player-world](client-globals-player-world.md) |
| `getmapy` | function | [globals-player-world](client-globals-player-world.md) |
| `getmemoryusage` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getmicrogain` | function | [globals-files-sound-net](client-globals-files-sound-net.md#voice-chat) |
| `getmicroinputdevices` | function | [globals-files-sound-net](client-globals-files-sound-net.md#voice-chat) |
| `getmusicfilename` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getmusicstatus` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getmusictags` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getnearestplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `getnearestplayers` | function | [globals-player-world](client-globals-player-world.md) |
| `getpackagesdownloadcomplete` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getpackagesdownloaded` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getplatform` | function | [globals-player-world](client-globals-player-world.md) |
| `getplayerlisticons` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getpremiumoption` | function | [globals-player-world](client-globals-player-world.md) |
| `getrefreshrates` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getresolutionlist` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `getscriptaccessfile` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getservername` | function | [globals-player-world](client-globals-player-world.md) |
| `getstringkeys` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `gettextheight` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `gettextwidth` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `gettileset` | function | [globals-player-world](client-globals-player-world.md) |
| `gettilesettype` | function | [globals-player-world](client-globals-player-world.md) |
| `gettotalupdatepackagesize` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getupdatepackage` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getutctime` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `getz` | function | [globals-player-world](client-globals-player-world.md) |
| `ghostsnear` | variable | [globals-variables](client-globals-variables.md) |
| `gravity` | variable | [globals-variables](client-globals-variables.md) |
| `hearts` | NPC property | [objects](client-objects.md) |
| `height` | NPC property | [objects](client-objects.md) |
| `hide` | NPC function | [objects](client-objects.md) |
| `hideimg` | NPC function | [objects](client-objects.md) |
| `hideimgs` | NPC function | [objects](client-objects.md) |
| `hidelocal` | NPC function | [objects](client-objects.md) |
| `hidemouse` | function | [mouse capture](mouse-capture.md) |
| `hideplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `hidesword` | function | [globals-player-world](client-globals-player-world.md) |
| `hidevrpanel` | function | [VR](../3d/vr-client.md) |
| `hitnpc` | function | [globals-player-world](client-globals-player-world.md) |
| `hitobjects` | function | [globals-player-world](client-globals-player-world.md) |
| `hitplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `horseimg` | NPC property | [objects](client-objects.md) |
| `hp` | NPC property | [objects](client-objects.md) |
| `hurt` | NPC function | [objects](client-objects.md) |
| `hurtdx` | NPC property | [objects](client-objects.md) |
| `hurtdy` | NPC property | [objects](client-objects.md) |
| `image` | NPC property | [objects](client-objects.md) |
| `installedlanguages` | variable | [globals-variables](client-globals-variables.md) |
| `isadminguild` | function | [globals-player-world](client-globals-player-world.md) |
| `isapplicationactive` | variable | [globals-variables](client-globals-variables.md) |
| `isblocking` | NPC property | [objects](client-objects.md) |
| `isblockingprojectiles` | NPC property | [objects](client-objects.md) |
| `iscarrying` | variable | [globals-variables](client-globals-variables.md) |
| `isclassloaded` | function | [globals-player-world](client-globals-player-world.md) |
| `iscursoron` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `isdemoversion` | function | [globals-player-world](client-globals-player-world.md) |
| `isdownloading` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isdownloadingfiles` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isfocused` | variable | [globals-variables](client-globals-variables.md) |
| `isfullscreenmode` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `isgame3d` | variable | [globals-variables](client-globals-variables.md) |
| `isgameplugin` | variable | [globals-variables](client-globals-variables.md) |
| `isimgpixeltransparent` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isimgrectangletransparent` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isleader` | variable | [globals-variables](client-globals-variables.md) |
| `ismousecaptured` | function | [mouse capture](mouse-capture.md) |
| `ismusicplaying` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isobject` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isofflinemode` | function | [globals-player-world](client-globals-player-world.md) |
| `isonmap` | variable | [globals-variables](client-globals-variables.md) |
| `isopengl` | variable | [globals-variables](client-globals-variables.md) |
| `ispremiumversion` | function | [globals-player-world](client-globals-player-world.md) |
| `isrecordingvideo` | variable | [globals-variables](client-globals-variables.md) |
| `issoundplaying` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isstreamingvideo` | variable | [globals-variables](client-globals-variables.md) |
| `isstringutf8` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `isvoicemuted` | function | [globals-files-sound-net](client-globals-files-sound-net.md#voice-chat) |
| `jpegquality` | variable | [globals-variables](client-globals-variables.md) |
| `keydown` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `keydown2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `keydown2global` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `keydownglobal` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `keyname` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `keyname2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `lastdownloadfile` | variable | [globals-variables](client-globals-variables.md) |
| `lay` | NPC function | [objects](client-objects.md) |
| `lay2` | function | [globals-player-world](client-globals-player-world.md) |
| `layer` | NPC property | [objects](client-objects.md) |
| `leftmousebutton` | variable | [globals-variables](client-globals-variables.md) |
| `leftmousebuttonglobal` | variable | [globals-variables](client-globals-variables.md) |
| `levelorgx` | variable | [globals-variables](client-globals-variables.md) |
| `levelorgy` | variable | [globals-variables](client-globals-variables.md) |
| `lighteffectsenabled` | variable | [globals-variables](client-globals-variables.md) |
| `loadclass` | function | [globals-player-world](client-globals-player-world.md) |
| `loadingscreenenabled` | variable | [globals-variables](client-globals-variables.md) |
| `loadmap` | function | [globals-player-world](client-globals-player-world.md) |
| `loadtranslation` | function | [translations](translations.md) |
| `lowercase` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `makescreenshot2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `makescreenshotfull` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `makescreenshotgame` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `matrixcreate` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `matrixcreatefromeuler` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `matrixmulpoint` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `matrixmultiply` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `matrixmulvector` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `md5` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `message` | NPC function | [objects](client-objects.md) |
| `middlemousebutton` | variable | [globals-variables](client-globals-variables.md) |
| `middlemousebuttonglobal` | variable | [globals-variables](client-globals-variables.md) |
| `minfilecachesize` | variable | [globals-variables](client-globals-variables.md) |
| `mousebuttons` | variable | [globals-variables](client-globals-variables.md) |
| `mousebuttonsglobal` | variable | [globals-variables](client-globals-variables.md) |
| `mousescreenx` | variable | [globals-variables](client-globals-variables.md) |
| `mousescreeny` | variable | [globals-variables](client-globals-variables.md) |
| `mousewheeldelta` | variable | [globals-variables](client-globals-variables.md) |
| `mousex` | variable | [globals-variables](client-globals-variables.md) |
| `mousey` | variable | [globals-variables](client-globals-variables.md) |
| `move` | NPC function | [objects](client-objects.md) |
| `musiclen` | variable | [globals-variables](client-globals-variables.md) |
| `musicpos` | variable | [globals-variables](client-globals-variables.md) |
| `mutevoice` | function | [globals-files-sound-net](client-globals-files-sound-net.md#voice-chat) |
| `noplayerkilling` | function | [globals-player-world](client-globals-player-world.md) |
| `npcsindex` | NPC property | [objects](client-objects.md) |
| `onaction<name>` | event | [globals-events](client-globals-events.md) |
| `onactionprojectile2` | event | [globals-events](client-globals-events.md) |
| `onclassesdownloaded` | event | [globals-events](client-globals-events.md) |
| `onclassloaded` | event | [globals-events](client-globals-events.md) |
| `oncompusdied` | event | [globals-events](client-globals-events.md) |
| `onconnectingtoserver` | event | [globals-events](client-globals-events.md) |
| `oncontrolkeydown` | event | [globals-events](client-globals-events.md) |
| `oncontrolkeyup` | event | [globals-events](client-globals-events.md) |
| `oncreated` | event | [globals-events](client-globals-events.md) |
| `ondefaultstylechanges` | event | [globals-events](client-globals-events.md) |
| `onemoticon` | event | [globals-events](client-globals-events.md) |
| `onexploded` | event | [globals-events](client-globals-events.md) |
| `onexternalstylechanges` | event | [globals-events](client-globals-events.md) |
| `onfilechunkreceived` | event | [globals-events](client-globals-events.md) |
| `onfiledownloaded` | event | [globals-events](client-globals-events.md) |
| `onfilerequests` | event | [globals-events](client-globals-events.md) |
| `onfilesuploaded` | event | [globals-events](client-globals-events.md) |
| `onfiredonhorse` | event | [globals-events](client-globals-events.md) |
| `onfirstresponderchanges` | event | [globals-events](client-globals-events.md) |
| `onfolderlog` | event | [globals-events](client-globals-events.md) |
| `oninitframe` | event | [globals-events](client-globals-events.md) |
| `oninitialized` | event | [globals-events](client-globals-events.md) |
| `onkeypressed` | event | [globals-events](client-globals-events.md) |
| `onlevelfileupdated` | event | [globals-events](client-globals-events.md) |
| `onlogmessage` | event | [globals-events](client-globals-events.md) |
| `onmapclick` | event | [globals-events](client-globals-events.md) |
| `onmousedown` | event | [globals-events](client-globals-events.md) |
| `onmouseup` | event | [globals-events](client-globals-events.md) |
| `onmousewheel` | event | [globals-events](client-globals-events.md) |
| `onmouseyawpitch` | event | [globals-events](client-globals-events.md) |
| `onmovementfinished` | event | [globals-events](client-globals-events.md) |
| `onmusicdatareceived` | event | [globals-events](client-globals-events.md) |
| `onopenhelpwindow` | event | [globals-events](client-globals-events.md) |
| `onopenlogwindow` | event | [globals-events](client-globals-events.md) |
| `onopenoptionswindow` | event | [globals-events](client-globals-events.md) |
| `onopenplayerlist` | event | [globals-events](client-globals-events.md) |
| `onopenplayerpositionwindow` | event | [globals-events](client-globals-events.md) |
| `onopenprofilewindow` | event | [globals-events](client-globals-events.md) |
| `onopenserverlist` | event | [globals-events](client-globals-events.md) |
| `onpackagesdownloadcomplete` | event | [globals-events](client-globals-events.md) |
| `onpackagesdownloaded` | event | [globals-events](client-globals-events.md) |
| `onpkzonechanges` | event | [globals-events](client-globals-events.md) |
| `onplayanimation` | event | [globals-events](client-globals-events.md) |
| `onplayerchanges` | event | [globals-events](client-globals-events.md) |
| `onplayerchats` | event | [globals-events](client-globals-events.md) |
| `onplayerdies` | event | [globals-events](client-globals-events.md) |
| `onplayerendsreading` | event | [globals-events](client-globals-events.md) |
| `onplayerenters` | event | [globals-events](client-globals-events.md) |
| `onplayerhurt` | event | [globals-events](client-globals-events.md) |
| `onplayerlanguagechanges` | event | [globals-events](client-globals-events.md) |
| `onplayerlaysitem` | event | [globals-events](client-globals-events.md) |
| `onplayerleaves` | event | [globals-events](client-globals-events.md) |
| `onplayerlogin` | event | [globals-events](client-globals-events.md) |
| `onplayerlogout` | event | [globals-events](client-globals-events.md) |
| `onplayertouchsme` | event | [globals-events](client-globals-events.md) |
| `onplayertouchsother` | event | [globals-events](client-globals-events.md) |
| `onpm` | event | [globals-events](client-globals-events.md) |
| `onrcchat` | event | [globals-events](client-globals-events.md) |
| `onreceivedata` | event | [globals-events](client-globals-events.md) |
| `onremoteplayerchats` | event | [globals-events](client-globals-events.md) |
| `onselectedfileforupload` | event | [globals-events](client-globals-events.md) |
| `onserverlisterconnect` | event | [globals-events](client-globals-events.md) |
| `onserverlogin` | event | [globals-events](client-globals-events.md) |
| `onshapetrigger` | event | [globals-events](client-globals-events.md) |
| `ontimeout` | event | [globals-events](client-globals-events.md) |
| `ontoall` | event | [globals-events](client-globals-events.md) |
| `ontranslationupdated` | event | [globals-events](client-globals-events.md) |
| `onupdate` | event | [globals-events](client-globals-events.md) |
| `onupdatepackagedownloaded` | event | [globals-events](client-globals-events.md) |
| `onvrbutton` | event | [VR](../3d/vr-client.md) |
| `onvrend` | event | [VR](../3d/vr-client.md) |
| `onvrgrab` | event | [VR](../3d/vr-client.md) |
| `onvrrelease` | event | [VR](../3d/vr-client.md) |
| `onvrstart` | event | [VR](../3d/vr-client.md) |
| `onwall` | function | [globals-player-world](client-globals-player-world.md) |
| `onwall2` | function | [globals-player-world](client-globals-player-world.md) |
| `onwashit` | event | [globals-events](client-globals-events.md) |
| `onwashitnpc` | event | [globals-events](client-globals-events.md) |
| `onwaspelt` | event | [globals-events](client-globals-events.md) |
| `onwasshot` | event | [globals-events](client-globals-events.md) |
| `onwater` | function | [globals-player-world](client-globals-player-world.md) |
| `onwater2` | function | [globals-player-world](client-globals-player-world.md) |
| `onweaponfired` | event | [globals-events](client-globals-events.md) |
| `opengameurl` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `openurl` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `openurl2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `parsejson` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `particleeffectsenabled` | variable | [globals-variables](client-globals-variables.md) |
| `peltwithblackstone` | NPC property | [objects](client-objects.md) |
| `peltwithbush` | NPC property | [objects](client-objects.md) |
| `peltwithnpc` | NPC property | [objects](client-objects.md) |
| `peltwithsign` | NPC property | [objects](client-objects.md) |
| `peltwithstone` | NPC property | [objects](client-objects.md) |
| `peltwithvase` | NPC property | [objects](client-objects.md) |
| `play` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `play2` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `play3d` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `playlooped` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `playlooped2` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `popdialog` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `preloadanimation` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `preloadimage` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `preloadleveldefaulttile` | variable | [globals-variables](client-globals-variables.md) |
| `pushdialog` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `putleaps` | function | [globals-player-world](client-globals-player-world.md) |
| `radtodeg` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `randomstring` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rc4_cipher` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `recentervr` | function | [VR](../3d/vr-client.md) |
| `regexescape` | function | [strings](../basics/strings.md#regular-expressions) |
| `regexmatch` | function | [strings](../basics/strings.md#regular-expressions) |
| `regexmatchall` | function | [strings](../basics/strings.md#regular-expressions) |
| `regexpos` | function | [strings](../basics/strings.md#regular-expressions) |
| `regexreplace` | function | [strings](../basics/strings.md#regular-expressions) |
| `regexsplit` | function | [strings](../basics/strings.md#regular-expressions) |
| `regextest` | function | [strings](../basics/strings.md#regular-expressions) |
| `releasehand` | function | [VR](../3d/vr-client.md) |
| `releasemouse` | function | [mouse capture](mouse-capture.md) |
| `removeescapesfromfilename` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `removetiledefs` | function | [globals-player-world](client-globals-player-world.md) |
| `replaceani` | function | [globals-player-world](client-globals-player-world.md) |
| `requesthttp` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `requesttext` | function | [globals-player-world](client-globals-player-world.md) |
| `requesturl` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `requesturlasgamefile` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `resetfocus` | function | [globals-player-world](client-globals-player-world.md) |
| `resetimageanimation` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `resolvehost` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rightmousebutton` | variable | [globals-variables](client-globals-variables.md) |
| `rightmousebuttonglobal` | variable | [globals-variables](client-globals-variables.md) |
| `rotationadd` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rotationaddeuler` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rotationfromeuler` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rotationsub` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rotationtoeuler` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rsa_decrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rsa_encodesignature` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rsa_encrypt` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rsa_sign` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rsa_verify` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `rungarbagecollector` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `safebottom` | variable | [globals-variables](client-globals-variables.md) |
| `safeleft` | variable | [globals-variables](client-globals-variables.md) |
| `saferight` | variable | [globals-variables](client-globals-variables.md) |
| `safetop` | variable | [globals-variables](client-globals-variables.md) |
| `save` | NPC property | [objects](client-objects.md) |
| `savelog` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `say` | function | [globals-player-world](client-globals-player-world.md) |
| `say2` | function | [globals-player-world](client-globals-player-world.md) |
| `screendpi` | variable | [globals-variables](client-globals-variables.md) |
| `screenheight` | variable | [globals-variables](client-globals-variables.md) |
| `screenpixelscale` | variable | [globals-variables](client-globals-variables.md) |
| `screenwidth` | variable | [globals-variables](client-globals-variables.md) |
| `screenx` | function | [globals-player-world](client-globals-player-world.md) |
| `screeny` | function | [globals-player-world](client-globals-player-world.md) |
| `scriptedcontrols` | variable | [globals-variables](client-globals-variables.md) |
| `scriptedplayerlist` | variable | [globals-variables](client-globals-variables.md) |
| `scriptlogwritetoreadonly` | variable | [globals-variables](client-globals-variables.md) |
| `selectedlistplayers` | variable | [globals-variables](client-globals-variables.md) |
| `selectedsword` | variable | [globals-variables](client-globals-variables.md) |
| `selectedweapon` | variable | [globals-variables](client-globals-variables.md) |
| `selectfilefordownload` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `selectfileforupload` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `sendrpgmessage` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `sendtext` | function | [globals-player-world](client-globals-player-world.md) |
| `sendtorc` | function | [globals-player-world](client-globals-player-world.md) |
| `servername` | variable | [globals-variables](client-globals-variables.md) |
| `serverstartconnect` | variable | [globals-variables](client-globals-variables.md) |
| `serverstartparams` | variable | [globals-variables](client-globals-variables.md) |
| `serverwarp` | function | [globals-player-world](client-globals-player-world.md) |
| `setani` | function | [globals-player-world](client-globals-player-world.md) |
| `setbeltcolor` | function | [globals-player-world](client-globals-player-world.md) |
| `setbow` | NPC function | [objects](client-objects.md) |
| `setcharani` | NPC function | [objects](client-objects.md) |
| `setchargender` | NPC function | [objects](client-objects.md) |
| `setcoatcolor` | function | [globals-player-world](client-globals-player-world.md) |
| `setcontentcontrol` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `setcursor2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `seteffect` | function | [globals-player-world](client-globals-player-world.md) |
| `setfocus` | function | [globals-player-world](client-globals-player-world.md) |
| `setgender` | function | [globals-player-world](client-globals-player-world.md) |
| `sethead` | function | [globals-player-world](client-globals-player-world.md) |
| `setimg` | NPC function | [objects](client-objects.md) |
| `setimgpart` | NPC function | [objects](client-objects.md) |
| `setletters` | function | [globals-player-world](client-globals-player-world.md) |
| `setmicrokeypressed` | function | [globals-files-sound-net](client-globals-files-sound-net.md#voice-chat) |
| `setminimap` | function | [globals-player-world](client-globals-player-world.md) |
| `setmusicvolume` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `setplayerdir` | function | [globals-player-world](client-globals-player-world.md) |
| `setshape` | NPC function | [objects](client-objects.md) |
| `setshape2` | NPC function | [objects](client-objects.md) |
| `setshield` | function | [globals-player-world](client-globals-player-world.md) |
| `setshoecolor` | function | [globals-player-world](client-globals-player-world.md) |
| `setshootparams` | function | [globals-player-world](client-globals-player-world.md) |
| `setskincolor` | function | [globals-player-world](client-globals-player-world.md) |
| `setsleevecolor` | function | [globals-player-world](client-globals-player-world.md) |
| `setsoundpitch` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `setsoundpitchbynote` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `setspritesimage` | function | [globals-variables](client-globals-variables.md) |
| `setstatusimage` | function | [globals-variables](client-globals-variables.md) |
| `setstreamingmode` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `setsword` | function | [globals-player-world](client-globals-player-world.md) |
| `setvrhand` | function | [VR](../3d/vr-client.md) |
| `setvrmove` | function | [VR](../3d/vr-client.md) |
| `setvrscale` | function | [VR](../3d/vr-client.md) |
| `setzoomeffect` | NPC function | [objects](client-objects.md) |
| `sha256` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `shieldpower` | NPC property | [objects](client-objects.md) |
| `shootarrow` | NPC function | [objects](client-objects.md) |
| `shootball` | NPC function | [objects](client-objects.md) |
| `shootfireball` | NPC function | [objects](client-objects.md) |
| `shootfireblast` | NPC function | [objects](client-objects.md) |
| `shootnuke` | NPC function | [objects](client-objects.md) |
| `shotbybaddy` | variable | [globals-variables](client-globals-variables.md) |
| `shotbyplayer` | variable | [globals-variables](client-globals-variables.md) |
| `show` | NPC function | [objects](client-objects.md) |
| `showani` | NPC function | [objects](client-objects.md) |
| `showani2` | NPC function | [objects](client-objects.md) |
| `showcharacter` | NPC function | [objects](client-objects.md) |
| `showimg` | NPC function | [objects](client-objects.md) |
| `showimg2` | NPC function | [objects](client-objects.md) |
| `showlocal` | NPC function | [objects](client-objects.md) |
| `showmouse` | function | [mouse capture](mouse-capture.md) |
| `showpoly` | NPC function | [objects](client-objects.md) |
| `showpoly2` | NPC function | [objects](client-objects.md) |
| `showstats` | function | [globals-player-world](client-globals-player-world.md) |
| `showterraingrid` | variable | [globals-variables](client-globals-variables.md) |
| `showtext` | NPC function | [objects](client-objects.md) |
| `showtext2` | NPC function | [objects](client-objects.md) |
| `showvrpanel` | function | [VR](../3d/vr-client.md) |
| `sortoffset` | NPC property | [objects](client-objects.md) |
| `sprite` | NPC property | [objects](client-objects.md) |
| `spritesimage` | variable | [globals-variables](client-globals-variables.md) |
| `spyfire` | function | [globals-player-world](client-globals-player-world.md) |
| `startrecordvideo` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `statusimage` | variable | [globals-variables](client-globals-variables.md) |
| `stopmidi` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `stopmusic` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `stoprecordvideo` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `stopsound` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `stopsounds` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `strcmp` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `strequals` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `supportsopenglshader` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `swordpower` | NPC property | [objects](client-objects.md) |
| `take` | NPC function | [objects](client-objects.md) |
| `take2` | NPC function | [objects](client-objects.md) |
| `takehorse` | NPC function | [objects](client-objects.md) |
| `takeplayercarry` | function | [globals-player-world](client-globals-player-world.md) |
| `takeplayerhorse` | function | [globals-player-world](client-globals-player-world.md) |
| `testplayer` | function | [globals-player-world](client-globals-player-world.md) |
| `throwcarry` | NPC function | [objects](client-objects.md) |
| `tilelayers` | level property | [tile-layers](tile-layers.md) |
| `timereverywhere` | NPC function | [objects](client-objects.md) |
| `timevar` | variable | [globals-variables](client-globals-variables.md) |
| `timevar2` | variable | [globals-variables](client-globals-variables.md) |
| `toggledebugger` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `TouchScreenKeyboard::issupported` | variable | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `TouchScreenKeyboard::open` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `TouchScreenKeyboard::visible` | variable | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `trace` | function | [globals-player-world](client-globals-player-world.md) |
| `triggeraction` | function | [globals-player-world](client-globals-player-world.md) |
| `triggerserver` | function | [globals-player-world](client-globals-player-world.md) |
| `updateboard` | function | [globals-player-world](client-globals-player-world.md) |
| `updateterrain` | function | [globals-player-world](client-globals-player-world.md) |
| `uploadfile` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `uppercase` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `urldecode` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `urlencode` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectoradd` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectorcross` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectordist` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectordot` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectorlen` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectornormalize` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectororthobasis` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectorscale` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vectorsub` | function | [globals-files-sound-net](client-globals-files-sound-net.md) |
| `vibratehand` | function | [VR](../3d/vr-client.md) |
| `visible` | NPC property | [objects](client-objects.md) |
| `vractive` | variable | [VR](../3d/vr-client.md) |
| `vravailable` | variable | [VR](../3d/vr-client.md) |
| `vrhand` | function | [VR](../3d/vr-client.md) |
| `vrhead` | function | [VR](../3d/vr-client.md) |
| `vrpointer` | function | [VR](../3d/vr-client.md) |
| `wasshooted` | variable | [globals-variables](client-globals-variables.md) |
| `watercolorflags` | variable | [globals-variables](client-globals-variables.md) |
| `waterheight` | variable | [globals-variables](client-globals-variables.md) |
| `weapons` | variable | [globals-variables](client-globals-variables.md) |
| `weaponsenabled` | variable | [globals-variables](client-globals-variables.md) |
| `weathereffectsenabled` | variable | [globals-variables](client-globals-variables.md) |
| `width` | NPC property | [objects](client-objects.md) |
| `worldx` | function | [globals-player-world](client-globals-player-world.md) |
| `worldy` | function | [globals-player-world](client-globals-player-world.md) |
| `wraptext` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `wraptext2` | function | [globals-screen-input-gui](client-globals-screen-input-gui.md) |
| `x` | NPC property | [objects](client-objects.md) |
| `y` | NPC property | [objects](client-objects.md) |

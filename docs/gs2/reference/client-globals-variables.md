# Client globals: variables and preferences

Global variables of client-side GS2: names that read (and sometimes write) state of the client without an object in front of them. The mouse variables are explained in [input, screen and GUI](client-globals-screen-input-gui.md#mouse-variables) and listed here too. Index and traps: [client globals](client-globals.md).

- **read only**: assigning is ignored without an error.
- Boolean variables read as `1`/`0`; assign `true`/`false`.
- Names are case-insensitive, except that `$pref::...` names in the table are written as in the client.

## Player and world state

| Variable | Type | Access | Meaning |
| --- | --- | --- | --- |
| `allfeatures` | integer | read only | `0xFFFF`, all feature bits (see `enablefeatures()`). |
| `allstats` | integer | read only | `0x7FF`, all bits for `showstats()`. |
| `allrenderobjecttypes` | integer | read only | `0x3F`, all render bits for the screenshot functions. |
| `canspin` | boolean | read only | The main player has the spin attack. |
| `carriesbush`, `carriessign`, `carriesvase`, `carriesstone`, `carriesblackstone` | boolean | read only | The current player carries that object (by its carry sprite). |
| `carriesnpc` | boolean | read only | Always `false` in this client (the getter is wired to the "premium version" flag, which is false). |
| `iscarrying` | boolean | read only | The main player carries something. |
| `isonmap` | boolean | read only | The current player is not in another gmap. |
| `ghostsnear` | boolean | read only | The ghost icon is shown for the main player. |
| `isleader` | boolean | read only | `true` when not connected, or when the player has not yet entered its first level. |
| `levelorgx`, `levelorgy` | number | read only | Position of the object the current NPC is attached to (the object the player is attached to when the NPC belongs to the player); `0` without NPC or attachment. |
| `focusx`, `focusy`, `isfocused` | number, number, boolean | read only | Camera; see [camera](client-globals-player-world.md#camera). |
| `selectedweapon`, `selectedsword` | integer | read and write | Weapon list position of the weapon in slot 1 / slot 2; `-1` none; invalid positions are ignored. |
| `weapons` | array | read only | The weapons of the main player. |
| `weaponsenabled` | boolean | read and write | Weapons usable by the current player (same as `enableweapons()` / `disableweapons()`). |
| `selectedlistplayers` | array of players | read and write | Players selected in the player list. Writing an array keeps only elements that are server players. |
| `emoticonchar` | text | read only | Number (as text) of the last emoticon character used. |
| `allplayerscount` | integer | read only | Number of players the client knows. |
| `shotbyplayer`, `shotbybaddy`, `wasshooted` | boolean | read only | Meaningful **only inside the `onWasShot` handler**: the NPC was last hit by a shot of the main player / not of the main player; `wasshooted` is `true` while the running event is `wasshot`. `false` everywhere else. |
| `gravity` | number | read and write | Gravity applied to shots that have none of their own. Starts at `2`; reset when the game resets. |
| `waterheight` | number | read and write | Height of the water plane of the terrain. |
| `watercolorflags` | integer | write (read returns the stored byte) | Colour of the 3D terrain water, bit flags: `1` red highlight, `2` green highlight, `4` blue highlight (default), `8` red clear, `16` green clear, `32` blue clear. Only the lowest byte is kept. |
| `showterraingrid` | boolean | read and write | Draw the terrain grid. |
| `spritesimage`, `statusimage` | text | read and write | Picture file of the sprites sheet / the status (hearts, rupees) images; same as `setspritesimage()` / `setstatusimage()`. |
| `disableapnoheal` | boolean | read and write | Allows healing when below 40 AP. |
| `disableapsaint` | boolean | read and write | Allows hurting a player that has 100 AP. |
| `disablenpchits` | boolean | read and write | Turns off detection of NPCs hitting players or baddies (speed-up on maps with many NPCs). |
| `disablenpconnpchits` | boolean | read and write | Turns off detection of client-side NPCs hitting each other with the sword. |
| `preloadleveldefaulttile` | integer | read and write | Tile used to fill a new level that is preloaded; the game uses the lower 16 bits. Default `0`. |
| `enableganimoviereposition` | boolean | read and write | Allows animation movie tracks to reposition objects. |
| `drawallinsidenpcs` | boolean | read and write | Draw all NPCs in non-gmap levels, also those inside; needed with many NPCs that use `showimg`. Default `false`. |
| `lighteffectsenabled`, `weathereffectsenabled`, `particleeffectsenabled` | boolean | read and write | The three effect switches of the options window. |

## Connection and files

| Variable | Type | Access | Meaning |
| --- | --- | --- | --- |
| `servername` | text | read only | Name of the connected server. |
| `serverstartconnect`, `serverstartparams` | text | read and write | Texts the program was started with for connecting to a server. |
| `allowloginreconnect` | boolean | read and write | Lets the client log in again by itself after the connection broke. Writing it resets the reconnect state. |
| `gameversion` | number | read only | Build of the client, for example `7.030`. The server reads it as `player.gameversion`. |
| `isgame3d` | boolean | read only | The client shows the [3D view](../3d/scenes-and-assets.md#switching-to-the-3d-view): on a 3D server, or after `enable3d()`. |
| `downloadfile`, `lastdownloadfile`, `downloadpos`, `downloadsize` | text, text, integer, integer | read only | See [download state](client-globals-files-sound-net.md#download-state). |
| `minfilecachesize` | integer | read and write | Files below this size in bytes are kept in memory instead of on disk; `0` or less saves everything (default `0`). |
| `scriptlogwritetoreadonly` | boolean | read and write | Allows writing to read-only script variables with a log line. |
| `gameplugincookie` | text | read only | Cookie when running as a browser plug-in. |
| `isgameplugin` | boolean | read only | Running inside a parent window. |

## Time, sound, screen

| Variable | Type | Access | Meaning |
| --- | --- | --- | --- |
| `timevar`, `timevar2` | integer, number | read only | See [time](client-globals-files-sound-net.md#time). |
| `musicpos`, `musiclen` | float | read only | See [sound](client-globals-files-sound-net.md#sound-and-music). |
| `disabledsoundeffects` | text | read and write | Comma-separated list of sound files that must not play. |
| `mousex`, `mousey` | number | read and write | World tiles. |
| `mousescreenx`, `mousescreeny` | integer | read and write | Pixels in the game view. |
| `mousebuttons`, `mousebuttonsglobal`, `leftmousebutton`, `leftmousebuttonglobal`, `middlemousebutton`, `middlemousebuttonglobal`, `rightmousebutton`, `rightmousebuttonglobal`, `mousewheeldelta` | integer / boolean | read only | See [mouse variables](client-globals-screen-input-gui.md#mouse-variables). |
| `screenwidth`, `screenheight`, `screenpixelscale` | integer, integer, float | read only | Window size in pixels; the scale is always `1`. |
| `screendpi`, `safeleft`, `safetop`, `saferight`, `safebottom` | integer | read only | Since client 7.035. Pixels per inch, and the pixels covered at each edge of the screen; see [screen](client-globals-screen-input-gui.md#screen-and-window). |
| `isapplicationactive`, `isopengl` | boolean | read only | Window active / OpenGL window. |
| `scriptedcontrols` | boolean | read only | `true` (nothing in the program changes it). |
| `scriptedplayerlist` | boolean | read only | Always `true`. |
| `installedlanguages` | text | read only | Names of the languages to choose from, separated by commas (`Deutsch,English,...`), not codes. See [translations](translations.md#changing-the-language). |
| `bodycacheperplayer` | integer | read and write | Coloured body sprites cached per player; clamped to 1..16. Higher means fewer texture updates and more texture memory. |
| `jpegquality` | unsigned | read and write | Quality of saved JPEG screenshots. |
| `loadingscreenenabled` | boolean | read and write | The loading screen; a script must switch it off itself. |
| `enableutf8` | boolean | read and write | Show UTF-8 text. Changing it clears the font cache. |
| `allowedimageanimations` | text | read and write | Comma-separated list of images allowed to animate, or `all`. Setting a list frees the extra frames of every other image that holds frames. |
| `isrecordingvideo` | boolean | read only | A video is being recorded. |
| `isstreamingvideo` | text | read only | `rtp`, `rtmp` or empty. |

## Preferences (`$pref`)

These variables are the player's saved options. Read or assign them by their full name, for example `$pref::audio::sfxvolume = 50;`. Several take effect at once.

### Alpaxis and chat

| Name | Type | Meaning |
| --- | --- | --- |
| `$pref::game::language` | text | Name of the language in use, such as `English` (not its code). Assigning another one saves it, loads its [translations](translations.md) and raises `onPlayerLanguageChanges`. |
| `$pref::game::defaultfontsize` | integer | Font size of player chat and nicknames. |
| `$pref::game::defaultfontname` | text | Font of player chat and nicknames. |
| `$pref::game::utf8fontfile` | text | Font file for UTF-8 text (all code pages from 1). Assigning clears the ranges set by `addUTF8FontRange`. |
| `$pref::game::dontsavepasswords`, `$pref::game::dontsavepms` | boolean | Do not store passwords / private messages. |
| `$pref::game::automapping` | boolean | Automatic mapping. |
| `$pref::game::nomassmessages`, `$pref::game::notoalls` | boolean | Refuse mass messages / to-all messages. |
| `$pref::game::loadbuddylistfromserver` | boolean | Load the buddy list from the server. |
| `$pref::game::allowglobalpms` | boolean | Accept private messages from anyone. |
| `$pref::game::showyourselfonbuddylists` | boolean | Let others see you online. |
| `$pref::game::displaytrayicon` | boolean | Tray icon. |
| `$pref::game::limitnicknames` | boolean | Shorten long nicknames. |
| `$pref::game::nicknamelimit` | integer | The length they are shortened to. |
| `$pref::game::filescan` | boolean | Scan the whole Alpaxis folder for files at start (default off). |
| `$pref::game::discordpresence` | boolean | Whether the player's Discord profile shows the server and level they are in, or what the server's scripts [show there](#status-on-discord) (default on; a change shows within 15 seconds). Scripts of every server can read and assign it since client 7.046; before, assignment worked only on the Login server. |
| `$pref::game::gamepads` | boolean | Whether [gamepads](gamepads.md) are read (default on), for a player who uses the controller in another game. Off, every pad counts as not connected. Readable everywhere; assignment works **only on the Login server**. |
| `$pref::game::mousespeed` | integer | Since client 7.043. How fast the mouse turns the first person view in 3D maps, in percent, `10` to `500` (default `100`). |

### Status on Discord

Since client 7.046. Any client script of any server can choose what the player's Discord profile shows while they are on the server. Set the texts and pictures, then call `$pref::discord::UpdatePresence()`. Names are not case-sensitive.

```gs2
//#CLIENTSIDE
function onCreated() {
  if ($pref::Discord::isReady) onDiscordConnected();
}

function onDiscordConnected() {
  $pref::Discord::details = "Exploring the caves";
  $pref::Discord::state = "Level 12 knight";
  $pref::Discord::largeImage = "https://example.com/logo.png";
  $pref::Discord::largeImageText = "My server";
  $pref::Discord::smallImage = "https://example.com/knight.png";
  $pref::Discord::smallImageText = "Knight";
  $pref::Discord::UpdatePresence();
}

function onDiscordDisconnected() {
  echo("Discord was closed");
}
```

| Name | What it is |
| --- | --- |
| `$pref::discord::details` | First line. |
| `$pref::discord::state` | Second line. |
| `$pref::discord::largeImage`, `$pref::discord::smallImage` | The pictures: an `https://` address, or the name of a picture uploaded to the game's application on Discord. |
| `$pref::discord::largeImageText`, `$pref::discord::smallImageText` | Texts shown when the mouse is over the pictures. |
| `$pref::discord::isReady` | Read only. Whether Discord is connected. Always false on phones and in the browser, which have no Discord to connect to, and while the player has turned `$pref::game::discordpresence` off. |
| `$pref::discord::UpdatePresence()` | Shows the values. |
| `$pref::discord::ClearPresence()` | Shows nothing until the next `UpdatePresence()`. |
| `onDiscordConnected()`, `onDiscordDisconnected()` | Events for the player's weapons and the NPCs around the player. |

- Discord is usually connected before the player enters a server, so check `isReady` in `onCreated` as above.
- Empty values are left out. Discord wants texts of 2 to 128 characters.
- Changes less than 4 seconds apart are put together; the last one is shown.
- An error from Discord is written to the F2 console and, while a script's status is shown, to the RC, once per server visit for each error.
- The values are not saved. On another server, or after leaving, the game's own status comes back.

### Audio

All volumes are integers, default `100`. `$pref::audio::reversestereo` (boolean) swaps left and right.

| Name | Meaning |
| --- | --- |
| `$pref::audio::midivolume` | MIDI music volume. Calling `adventure_savegameoptions` stops music at `0`. |
| `$pref::audio::mp3volume` | Volume of music files. |
| `$pref::audio::radiovolume` | Volume of web radio streams (music names with `://`). |
| `$pref::audio::voicevolume` | Volume of other players' voices in [voice chat](voice-chat.md); `0` plays none. |
| `$pref::audio::sfxvolume` | Sound effects volume; `0` stops all effects when options are saved. |

Voice chat adds more preferences, all saved with the settings; `voiceoutputdevice`, `microkey`, `microemoticon` and the voice recognition ones are in the [voice chat](voice-chat.md#preferences) page. Defaults, ranges and behaviour: [voice chat](voice-chat.md#preferences).

| Name | Type | Default | Meaning |
| --- | --- | --- | --- |
| `$pref::audio::microon` | boolean | `false` | The microphone records. **Writable only on the Login server.** |
| `$pref::audio::microactivatebyvolume` | boolean | `true` | Writable only on the Login server since client 7.038. Send while the voice is loud enough (`false`: only while `setmicrokeypressed(true)` holds). |
| `$pref::audio::microactivationlevel` | integer | `50` | Writable only on the Login server since client 7.038. Level 0..100 from which voice activation sends. |
| `$pref::audio::microvolumefactor` | integer | `64` | Microphone gain 1..100; `64` leaves it as recorded. |
| `$pref::audio::choosenvoicecodec` | integer | `-1` | Quality: `0` high, `1` medium, `2` low, `-1` by the players in the level. |
| `$pref::audio::microinputdevice` | integer | `0` | The microphone's number in `getmicroinputdevices()`. |
| `$pref::audio::micronoisesuppression` | boolean | `false` | Removes background noise from the recorded voice. |

### Video and window

| Name | Type | Meaning |
| --- | --- | --- |
| `$pref::video::vsync` | boolean | Since client 7.048. `true` (the default) draws one frame for every refresh of the monitor and shows it with that refresh; `$pref::video::fps` then does not count. `false` draws at the pace of `$pref::video::fps`, which answers keys and the mouse slightly sooner. Counts at once, in 2D and 3D. Saved with the player's settings. |
| `$pref::video::fps` | integer | Frames drawn per second while `$pref::video::vsync` is off, `21` to `480`, `60` by default (`0` before client 7.039). `0` and anything up to `20` draw once per game tick. Saved with the player's settings. The game tick does not change, so scripts, timers and movement speed stay the same: your own player and the camera move smoothly between ticks; other players, NPCs, images and projectiles still move at the tick rate. |
| `$pref::video::shadowquality` | integer | Since client 7.039. Shadows of [lights](client-shaders.md#shadows-on-the-ground): `0` none, `100` (the default) in full. Lower values are faster and coarser; below `50` the simpler shadows of `shadow(place, i)` are off too. |
| `$pref::video::maxlights` | integer | Since client 7.039. The most lights in view that reach the shaders, `4` to `36` (the default). Suns do not count. |
| `$pref::video::antialias` | integer | Since client 7.043. Edges of 3D pictures: `0` not smoothed, `1` a fast filter over the picture, `2`, `4` (the default) or `8` samples a pixel. Where samples are not possible (browser, phones) the last three do the same as `1`. Shows at once. |
| `$pref::video::refreshrate` | integer | Since client 7.043. Refresh rate of the monitor in full screen, in hertz; `0` (the default) leaves it to the system. Counts from the next change to full screen on. A rate that is not in `getrefreshrates()` is ignored. From client 7.045, when the monitor has a rate at smaller sizes only, the client keeps the chosen size where the system can send the monitor the smaller signal, and otherwise goes to the largest size with that rate. |
| `$pref::video::sunshadows` | integer | Since client 7.043. Shadows of the sun in 3D maps: `0` none, `1` near the camera, `2` (the default) far ones too. |
| `$pref::video::glow` | boolean | Since client 7.043. Whether bright places of 3D maps glow (default `true`). |
| `$pref::video::creases` | boolean | Since client 7.043. Whether corners between things in 3D maps are darkened (default `true`); only computers draw it. |
| `$pref::video::vr` | boolean | Since client 7.048. `true` shows 3D maps in the headset of the player, `false` (the default) in the window. A script that sets it to `true` only asks: it stays `false` until the player says yes. See [VR](../3d/vr-client.md#turning-it-on). |
| `$pref::video::vrturn` | integer | Since client 7.048. By how many degrees the stick turns a player with a headset, `0` to `180`; `30` by default, `0` turns smoothly. |
| `$pref::video::vrmove` | text | Since client 7.048. How a player with a headset [gets around](../3d/vr-client.md#getting-around): `smooth`, `teleport` or `seated`; empty (the default) is what the map says with `setvrmove()`. |
| `$pref::video::defaultguistyle` | text | Style of in-game windows. Assigning a different value raises `onDefaultStyleChanges(style)`. |
| `$pref::video::externalguistyle` | text | Style of external windows. Raises `onExternalStyleChanges(style)`. |
| `$pref::video::screenshotformat` | text | Format of manual screenshots. |
| `$pref::video::windowmode` | text | Window size `"WxH"`. Assign two numbers separated by a space, comma or `x`; fewer than two numbers changes nothing; ignored while streaming. |
| `$pref::video::fullscreenmode` | text | Full-screen size, same form. |
| `$pref::video::resolution` | integer | Full-screen bit depth. |
| `$pref::video::useopengl` | boolean | Switches between OpenGL and Direct3D 9; the window is recreated. |

**Drawing on one core.** From client 7.045 the client draws on a second processor core where the system allows it. The line `disabledrawingthread=true` in the player's settings file `game_config.txt` lets it draw on the core of the game, as before. It is no script value.

### Capture

| Name | Type | Meaning |
| --- | --- | --- |
| `$pref::capture::size`, `$pref::capture::area` | text | Size and area of the video recording. |
| `$pref::capture::fps` | integer | Clamped to 1..20. |
| `$pref::capture::videobitrate` | integer | Clamped to 100000..6400000. |
| `$pref::capture::audiobitrate` | integer | Clamped to 16000..512000. |
| `$pref::capture::format` | text | Container format. |
| `$pref::capture::disabledaynight`, `$pref::capture::hideinterface`, `$pref::capture::showmouse`, `$pref::capture::recordaudio` | boolean | Recording options. |
| `$pref::capture::allowbyscript` | boolean, read only | May scripts record (`startrecordvideo()`). |

### Scripting and network

| Name | Type | Meaning |
| --- | --- | --- |
| `$pref::scripting::sockets` | boolean | May scripts use `TSocket`. Assignment works **only on the login server**; elsewhere it is ignored. |
| `$pref::scripting::strictsockets` | boolean | Only login-server scripts may use `TSocket`; same login-server rule. |
| `$pref::net::logpackets` | boolean | The 3D connection writes a console line per packet. |

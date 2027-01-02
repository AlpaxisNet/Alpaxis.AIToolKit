# Client events

Every event the GS2 client raises to client-side scripts (code after `//#CLIENTSIDE` of weapons, NPCs, GUI scripts and classes), with its exact argument list. Taken from the client's event tables and the places that raise them. For general event rules (declaration, `this` and `player`, `sleep`, queuing) see [events reference](events-reference.md) and [runtime events](runtime-events.md); for GUI control events (`onAction`, `onSelect`, `onMouseDown(mods, x, y, clicks)` on a control...) see [GUI controls](gui-controls.md). Server events are in [server events](server-globals-events.md).

## How events reach a script

- A function is an event handler when its name is `on` plus the event name; event names are case-insensitive: `onPlayerLogin`, `onplayerlogin`.
- **Universe events** (first table) are raised on the global script universe. A script receives one simply by defining the function (a weapon, an NPC or a class): the client registers every function whose event name is in its universe list. A weapon that defines `onPlayerLogin` runs for every login, not only its owner's.
- **Object events** (second table) are raised on a specific object: the NPCs of the level, the main player's weapons, the main player and its neighbours. A function in a joined class also runs.
- `onCreated`, `onInitialized` and `onInitFrame` are special: every function of those names in a script and its joined classes runs, once each.
- Arguments arrive as the function's parameters, in the order listed. An event given a text that holds commas (`keypressed`) arrives as separate parameters.

## Universe events

| Event | Arguments | Raised when |
| --- | --- | --- |
| `onPlayerLogin` | `player, id` | A player appeared on the server. `player` is the player object, `id` the server player id. (Not `account, communityname`.) |
| `onPlayerLogout` | `player, id` | A player left. `player` **might be null**. |
| `onPlayerChanges` | `player, id` | The look of a player changed, its nickname changed, or a PM state changed. |
| `onPM` | `player` | A private message arrived. The text is not an argument. |
| `onToall` | `player, message` | A to-all message arrived. |
| `onRCChat` | `text` | Scripted RC chat line. |
| `onRemotePlayerChats` | `player, text` | Another player's chat text arrived. |
| `onMapClick` | `player` | A player was clicked on the map. |
| `onOpenProfileWindow` | `player` | Right click on a player, or `showprofile()` was called. |
| `onFolderLog` | `text` | Scripted RC file browser message. |
| `onFilesUploaded` | none | All files finished uploading to the file browser. |
| `onSelectedFileForUpload` | `path` | A file was chosen with `selectfileforupload()`; call `uploadfile(path)`. |
| `onFileChunkReceived` | `file, position, size` | Download progress of a file from the server. |
| `onFileDownloaded` | `file, size` | A game file finished downloading from the web (`requesturlasgamefile`). |
| `onLevelFileUpdated` | `file` | A game file was updated. |
| `onFileRequests` | `array` | Scripted download system only: an array of alternating file names and request kinds. |
| `onServerListerConnect` | none | The connection to the server lister was made. |
| `onServerLogin` | none | Logged into a server. |
| `onConnectingToServer` | `servername, address, port` | The client is connecting. |
| `onOpenServerList` | none | The key for the server list (F8). |
| `onOpenPlayerList` | none | The key for the player list (F7). |
| `onOpenPlayerPositionWindow` | none | The key for the position window (F5). |
| `onOpenOptionsWindow` | none | The key for the options (F3). |
| `onOpenLogWindow` | none | The key for the log (F2). |
| `onOpenHelpWindow` | none | The key for help (F1). |
| `onControlKeyDown`, `onControlKeyUp` | `keycode, keytext, scancode, window` | A control key (Escape, F-keys...) went down / up. `window` is the name of the external window, empty for the main window. |
| `onPackagesDownloaded` | none | Some update packages (`.gupd`) were downloaded. |
| `onUpdatePackageDownloaded` | `package` | An update package finished; the package object. |
| `onPackagesDownloadComplete` | none | All update packages were downloaded. |
| `onLogMessage` | `text, red, green, blue, type` | A console/log line was written. Colour parts are 0..1. |
| `onMusicDataReceived` | `name, value` | Stream metadata (title, artist) arrived. |
| `onClassLoaded` | `name` | A class script was updated. |
| `onPlayerLanguageChanges` | `player, language` | The player chose another language; `language` is its name. |
| `onTranslationUpdated` | `domain` | A [translation](translations.md) (`.po`) file of the language in use arrived or was updated. |
| `onFirstResponderChanges` | `control` | The control that has the keyboard focus changed. |
| `onDefaultStyleChanges`, `onExternalStyleChanges` | `style` | `$pref::video::defaultguistyle` / `externalguistyle` changed. |
| `onDiscordConnected`, `onDiscordDisconnected` | none | Since client 7.046. Discord was connected / was closed, or the player turned the status off. Raised in the player's weapons and the NPCs around the player. Discord is usually connected before the player enters a server, so check `$pref::discord::isready` in `onCreated` too: [Status on Discord](client-globals-variables.md#status-on-discord). |
| `onMouseYawPitch` | `yaw, pitch` | The mouse moved in 3D mode. |

Also in the client's universe list, with no help text and no argument list verified: `onRPGMessage`, `onToggleScriptedPlayerList`, `onAccelerator`, `onDeviceOrientationChanges`, `onOfflineModeStarted`, `onSelectedImage`, `onSelectedContact`, `onDisconnectedFromServer`, `onTextEditStart`, `onFileRequest`, `onSelectedPath` (the last two appear in the file chooser code). Treat their arguments as unverified.

Connector-only events (the object named `connector`, used by the login scripts): `onDisconnected(message, socketState, socketError)` and `onReconnect()`.

## Object events

The event table has fixed positions; the index is only useful for reading engine code. An empty position is an event that no longer exists.

| Event | Raised on | Arguments | When |
| --- | --- | --- | --- |
| `onPlayerEnters` | the level's NPCs; the main player's weapons | none | A level is entered (also when a weapon is added to the main player). |
| `onPlayerTouchsMe` | the NPC | none | The main player's two touch points (in front of it, by facing direction) are over this NPC and it was not touched the frame before. Fires once per touch. |
| `onPlayerTouchsOther` | | unverified | Listed in the table; no raising site found. |
| `onPlayerChats` | main player, neighbours, level | none | The main player sent chat; read `player.chat`. |
| `onPlayerHurt` | main player, neighbours, level | `damage, source, [attacker]` | The main player was hurt (damage in hearts, source text such as `"baddy"`, attacker object if there is one). |
| `onPlayerDies` | same | none | The main player died. |
| `onPlayerLaysItem` | same | none | Raised while laid items fade away (the engine code names it by that). |
| `onPlayerEndsReading` | same | none | A sign window was closed. |
| `onCompusDied` | same | none | The last baddy of the level is gone. |
| `onEmoticon` | same | none | An emoticon key was used. |
| `onMouseDown` | main player, neighbours, level | `button` | `"left"` or `"right"` when pressed; a second event with `"double"` is raised on a double click. The middle button raises nothing. |
| `onMouseUp` | same | `button` | `"left"` or `"right"`. |
| `onMouseWheel` | same | none | The wheel turned (direction is not an argument). |
| `onExploded` | the NPC | none | A bomb explosion reached it. |
| `onWasShot` | the NPC | none | A flying object (arrow, ball...) hit it. Use `shotbyplayer` / `shotbybaddy` to ask who. |
| `onWasPelt` | the NPC | none | A thrown object (bush, sign, vase, stone, black stone, NPC) landed on it. |
| `onKeyPressed` | main player, neighbours, level | `code, text, down` | A key event. `code` is the virtual-key code with modifier bits added; `text` is the typed character (empty for non-printable keys); `down` is `1` for a key going down and `0` otherwise (**key release is also `onKeyPressed`, with `0`**; there is no `onKeyReleased`, and the third value is not a scan code). |
| `onActionProjectile2` | same | `x, y, ...shotParams` | A projectile landed: tile position, then the parameters of the shot (can be switched off with the engine flag `disableactionprojectile2`). |
| `onPlayerLeaves` | | unverified | Listed in the table. |
| `onWasHit` | the NPC | none | The main player's sword hit it. |
| `onShapeTrigger`, `onPlayAnimation` | | unverified | Listed in the table. |
| `onPkZoneChanges` | the main player | none | The main player entered or left a player-killing zone. |

### Events raised by name

| Event | Raised on | Arguments | When |
| --- | --- | --- | --- |
| `onCreated`, `onInitialized`, `onInitFrame` | the object | none | After the script loaded; see above. |
| `onTimeOut` | the object | none | The timer set with `setTimer(seconds)` ran out. |
| `onUpdate` | a weapon or NPC with `this.keepalive = true` | `seconds` | In every turn of the client, [below](#onupdateseconds). From client 7.048. |
| `onVRStart`, `onVREnd`, `onVRButton`, `onVRGrab`, `onVRRelease` | weapons and NPCs | see [VR](../3d/vr-client.md#events) | A headset shows the map or not any more, its buttons and grips. From client 7.048. |
| `onWeaponFired` | the selected weapon of the main player | none | The weapon key was pressed on foot. The weapon is placed so that its position is the player's centre minus half its size first. |
| `onFiredOnHorse` | the selected weapon | none | The weapon key was pressed on a horse. |
| `onMovementFinished` | the NPC | none | A `move()` with option bit 8 finished. |
| `onWasHitNpc` | a character NPC | none | A player hit an NPC that acts like a character. |
| `onAction<name>` | the main player's weapons (within 2 tiles) and the NPCs at the point | the `triggeraction` parameters | `triggeraction(x, y, "name", ...)` ran, here or on another client. The event name is `onAction` plus the action name; `serverside` and `servernpc` are never delivered. The source text is `player:account`. |
| `onClassesDownloaded` | the object | none | The classes of the script finished downloading. |
| `onReceiveData` | an HTTP request object | none | See [web requests](client-globals-files-sound-net.md#web-requests). |

### onUpdate(seconds)

Client side, from 7.048. An event for everything that has to go on all the time, such as smooth movement. A weapon or NPC turns it on with `this.keepalive = true` and off with `false`; without that it never runs. It comes in every turn of the client, which is more often than pictures are drawn and not at an even pace, so move things by `seconds`, the time since the last one.

`application::frameupdated` is true when a picture was drawn since the last `onUpdate`. Leave the function when it is false, and the rest runs once per picture:

```gs2
//#CLIENTSIDE
function onCreated() {
  this.keepalive = true;
  this.px = 100;
  showimg(200, "block.png", this.px, 100);
  changeimgvis(200, 4);
}

function onUpdate(seconds) {
  if (!application::frameupdated) return;
  this.px += 60 * seconds;
  findimg(200).x = this.px;
}
```

It runs for all scripts of the player one after the other, so a slow one slows the game down. For something that is needed a few times a second `setTimer()` is enough. In 3D maps [onMove3d and onCamera3d](../3d/map-client-character.md) come at a fixed point of every picture.

For the contradictions with the older pages see [client globals](client-globals.md#differences-from-older-pages).

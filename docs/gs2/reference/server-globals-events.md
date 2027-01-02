# Server globals: events, sleep and waitfor

Part of the [server globals reference](server-globals.md). This page covers the events the Alpaxis game server raises for server-side scripts, who receives each one, the `sleep` and `waitfor` suspension functions, and the event name rules. Read the legend in [server-globals.md](server-globals.md#how-to-read-this-reference) first. For the generic event list (including client events), see [events-reference.md](events-reference.md).

## Rules for all events

- **Event names are matched without regard to case.** `onactionserverside` and `onActionServerSide` are the same event. Function names inside your script and the names of globals are also case-insensitive; variable and member names are not.
- A function called `onSomething` in your script, or in a class the script joins, is called when the event comes. A script that has no such function is skipped without a message.
- Server events are run **one at a time on the script thread**, under the script lock. A run that takes a second or longer is reported in the server log.
- An event gets the event's `player` (when it has one) as the `player` variable of the script and as the NPC's action player. Server-wide events marked "no player" have none: `player` is null.
- A script that stops at its loop limit or ends with an exception is reported to the server log; the rest of the server goes on.
- **A script that sleeps or waits does not block the server.** Only that script is suspended. See [sleep and waitfor](#sleep-and-waitfor).

## Server-wide events

These go to **every database NPC** (the Control-NPC among them) first, then to the **server-side script of every weapon** the server holds, in the order of the weapon names. They are not delivered to level NPCs (see `onPlayerLogin` for the exception). A weapon receives them also for players that do not own it.

| Event | Raised when | Parameters |
| --- | --- | --- |
| `onPlayerKilled(victim, killer)` | The victim's client claims a kill and the claim names another connected client. Also raised in a sparring zone (where the claim changes ratings). | Two players. `player` is the victim. |
| `onPlayerNickChanges(player)` | A client changes its nickname (property or `setnick` chat), after the player's own `onNickChanges`. | The player. |
| `onPlayerLanguageChanges(player, language)` | A client changes its language. Also raised once right after login when the language is not `English`. | The player and the new language text. See [translations](translations.md). |
| `onServerListerConnect()` | The server's connection to the list server is made (every time, the first as well). The Control-NPC also gets `onServerListConnect`. | None. No player. |
| `onLevelFileUpdated(filename)` | A file of the game files folder (`levels/`) is created, changed or deleted: by the server itself, an upload, a change on disk, or `fileupdate(file)`. Changes are collected in 150 ms batches. | The path **inside** that folder with forward slashes (`images/heads/head1.png`). No player. |
| `onLoadedLevelNPCs(levelname)` | The NPCs that scripts put into a level (`putnpc`, `putnpc2`) were made again from their file: at the level's load, and with the option `newnpcstorage` when the first player enters a level whose NPCs that set `savelocally` were out of memory. Raised after those NPCs' `onInitialized`, once per load that brought at least one NPC. | The level's name. No player. |
| `onLoadedAccount()` | The account of a scripted `new TServerPlayer(account)` was loaded (`loadaccount()`). Raised on that player object. | None. |
| `onAllRCChat(text)` | A line of RC chat. Every database NPC, then weapons. **Not raised for lines sent while a script is running**, so a handler cannot loop. | The line. |

## Login and logout events

| Event | Raised when | Parameters |
| --- | --- | --- |
| `onPlayerLogin(player)` | A **game client** logs in (RCs do not raise it). | The player. |
| `onPlayerLogout(player)` | A game client leaves. | The player. |
| `onRemoteControlLogin(player)` | A **Remote Control** logs in. | The player. |

`onPlayerLogin` and `onPlayerLogout` go to database NPCs, weapons, **and** the NPCs of loaded levels whose script (or joined classes) has the function. Older references mark them "not server side" or database NPCs only; the server does more than both. Their parameter is the player object, not an account and a community name as an older page of this documentation says.

## Events of 3D maps

`onPlayerJumps3d`, `onPlayerLands3d` and `onPlayerClicks3d` in the scripts of the map, and `onClick3d`, `onPrompt3d`, `onPlayerTouchs3d`, `onPlayerEnter3d`, `onPlayerLeave3d`, `onStand3d`, `onCollide3d`, `onWalkEnds3d` and `onAnimationEnds3d` on a part: see [3D maps on one page](../3d/maps-in-short.md#functions). From client 7.048 also `onPlayerVRStart`, `onPlayerVREnd`, and on a part `onPlayerGrabs3d(hand)` and `onPlayerDrops3d(hand)`: see [VR](../3d/vr-server.md#events).

## Voice chat events

See [voice chat](voice-chat.md).

| Event | Raised when | Parameters |
| --- | --- | --- |
| `onStartedTalking(pl)` | A player's first voice frame after a silence arrives (and was not dropped: not muted, voice chat on, level allowed). | The player; `player` is the same player. |
| `onStoppedTalking(pl)` | No voice frame came from a talking player for half a second. The server checks once a second, so it comes 0.5 to 1.5 seconds after the voice stops. | The player; `player` is the same player. |

Both go to every database NPC, then to the weapons, and to the NPCs of loaded levels whose script (or joined classes) has the function, like `onPlayerLogin`. A muted player (`player.voicemuted`) raises neither. `player.istalking` is true between the two.

```gs2
function onStartedTalking(pl) {
  pl.attr[10] = "emoticonmicro.png";
}
function onStoppedTalking(pl) {
  pl.attr[10] = "";
}
```

## Events of the Control-NPC only

| Event | Raised when | Parameters |
| --- | --- | --- |
| `onActionPlayerOnline()` | Raised on the Control-NPC with the player context when a client logs in (next to `onPlayerLogin`). | None. |
| `onPM(sender, line1, line2, ...)` | A player sends the NPC-Server a private message. | `params[0]` is the sender (a player object). The lines of the message follow, split at each `#b` (a new line). |
| `onRCChat(part1, part2, ...)` | An RC types a line that starts with `/npc`. | The parts after `/npc`: separated by blanks, tabs and commas; a part in double quotes stays whole. For `/npcjail bob 2 "bad language"` the parts are `jail`, `bob`, `2` and `bad language`. |
| `onServerListConnect()` | The connection to the list server is made. | None. |
| `onServerUpdatePushed(version, seconds)` | The network has a newer build for this server. | The version, and the seconds until the server installs it and restarts, or `-1` when it does not do so by itself. |
| `onItemDrop(level, x, y, item, z2)` | A player, a broken bush or vase or a baddy drops an item, with the server option [`itemdropevents`](server-options.md#items-and-drops). The item is not laid on the ground then. | The level, the place, the item's name (`greenrupee`) and the height among the tile layers, 0 for the ground (`z2` from GameServer 1.0.239). |

## Events raised per object

These are raised on the NPC, weapon or level NPC concerned. The member side of each object, and what each parameter is, is in [server-objects-npc.md](server-objects-npc.md) and [server-objects-player.md](server-objects-player.md); the generic descriptions are in [events-reference.md](events-reference.md). What this page adds is the receiver and the parameters the server passes.

| Event | Receiver and parameters |
| --- | --- |
| `onCreated()`, `onInitialized()` | Database NPCs at server start (`onCreated` first for all, then `onInitialized` when all NPCs exist); a level NPC when its level loads; an NPC a script puts with `putnpc2` gets `onCreated` (and `onInitialized` when it came back from its file). A weapon's `onCreated` when it is loaded. |
| `onTimeout()` | The NPC or weapon whose timer ran out. |
| `onPlayerEnters(player)` / `onPlayerLeaves(player)` | NPCs of the level (and the player's weapons get the level as the parameter). |
| `onPlayerChats(message)` | NPCs of the player's level or 3D map. `player` is the chatting player. |
| `onPlayerTouchsMe()` | The NPC that was touched. |
| `onPlayerTouchsOther()` | NPCs near the player that the player touches. Whether a parameter is passed is not verified. |
| `onPlayerHurt()`, `onPlayerDies()` | NPCs near the player. |
| `onPlayerLaysItem()` | NPCs near the player. |
| `onCompusdied()` | NPCs of the level. |
| `onWasHit`, `onWasShot`, `onWasThrown`, `onWasPelt`, `onExploded` | The NPC that was hit, shot, thrown, pelted or in an explosion. The exact parameters are not verified here; see [events-reference.md](events-reference.md). |
| `onActionServerSide(action, params...)` | The NPC (action first, then the other parameters) or the weapon, called by a client `triggerserver`. For a weapon the parameters are passed as sent. |
| `onActionProjectile(params...)` | The NPC a projectile hits. It gets **only** the parameters given with `setshootparams` (or after the animation in `shoot`). |
| `onActionProjectile(x, y, params...)` | The Control-NPC, where a projectile lands: the position first, then the same parameters. |
| `onNpcWarped()` | The NPC after it was moved to another level. |
| `onMovementFinished()` | The NPC after a `move` ended. |
| `onUpdateAni()` | A dropped item made from a class (rupees, bombs, darts, hearts and the other item classes), right after `onCreated`, and again each time another drop is added to the same pile. Other NPCs never get it. GameServer 1.0.170 or newer. |
| `onClassLoaded()` | A class when it is loaded or changed by an RC. |
| `onPlayerEntersArea(area)`, `onPlayerLeavesArea(area)`, `onZoneChanges(oldzone, newzone)` | The player's weapons and the NPCs of the level, on `.apx` levels and `.apm` maps, on both sides; see [Level scripting](level-scripting.md). |
| `onReceiveText(type, option, lines...)` | A script that asked for a text (`requesttext`) when the answer comes, such as the [rights of an account](server-objects-player.md#rights-of-an-account). |
| `onBodyChanges(new, old)`, `onHeadChanges(new, old)`, `onNickChanges(new, old)`, `onSwordChanges(new, old)` | A player object (`TServerPlayer`) when that property changes. |

### Network events

Raised on the network object itself (a `TSocket`, a request) and also found by `waitfor`: `onConnect`, `onConnectFailed`, `onClose`, `onBind`, `onBindFailed`, `onNewClient(socket)`, `onReceiveData(part)` (also the web requests' event), `onReceiveDataPackage(package)`, `onReceiveUDPData(data, ip, port)`, `onReceivePing`. A socket needs the `sockets` feature, a web request the `http` feature. See [server-globals-data-network.md](server-globals-data-network.md).

## sleep and waitfor

Both are handled by the compiler; they are not functions you can override.

### `sleep(seconds)`

- Only a value **above 0** suspends the script. The time is rounded to whole milliseconds, up to about 24.8 days. Zero, a negative number and NaN let the script continue at once.
- Only the calling script is suspended. The server and other scripts go on. The server resumes due scripts every 50 ms, so a sleep can end up to 50 ms late.
- After a sleep, `player`, the `temp.` variables, `with` objects and call frames are those of the run that slept. A `for` loop that sleeps in each pass is fine.
- A sleep in a function you called on **another object** suspends your caller too, which goes on with the function's result.
- A sleep inside a native call that needs an answer at once (a getter or setter) cannot suspend and waits for its time.
- A script that is unloaded or replaced while it sleeps does not go on.
- A sleep (or a wait) restarts the count of the loop limit, so a loop with a `sleep` in it can run for as long as the NPC lives; a loop without a sleep is stopped at the limit.
- On the server, `sleep` is kept apart from `setTimer`.

### `waitfor(object, event[, timeout])`

Suspends the script until `event` happens on `object`. Returns **true** when the event came, **false** on timeout or invalid parameters.

- When you write only two arguments, the compiler adds a timeout of **60 seconds**.
- A timeout of 0 or less does not wait: false at once.
- The object is found by its name: the global object of that name, or the running object for its own name or the empty name. No such object, or an empty event, is invalid: false at once.
- The event is compared in lower case without the `on` prefix and without an object name before it, so `onReceiveData`, `ReceiveData` and `obj.onreceivedata` are the same event.
- Returns true at once for an object whose event has already happened. An SQL request is finished before you get it, so `waitfor(req, "onReceiveData", 10)` is true at once.
- When the event has parameters, they **replace the script's `params`** after the wait: after `waitfor(this, "ReceiveText", 15)` you can read `params[0]` and `params[1]`.
- Without the ability to suspend (inside a native synchronous call), it returns false at once.
- If the same object also has a function for that event, that function runs and **every** waiting script resumes.

```gs2
function onCreated() {
  requesttext("lister", "list");
  if (waitfor(this, "ReceiveText", 15) && params[0] == "lister") {
    echo("got " @ params[1]);
  }
}
```

See also [Timeouts and looping](../basics/timeouts.md).

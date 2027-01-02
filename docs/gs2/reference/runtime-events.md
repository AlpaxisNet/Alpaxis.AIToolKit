# Runtime semantics: events and the NPC lifecycle

Which server-side events the Alpaxis NPC-Server raises, to whom, with which arguments and in which order, and how database NPCs,
level NPCs, weapons and classes start up and reload. Part of the [runtime semantics](runtime-semantics.md) set. The older
[Events reference](events-reference.md) lists event names for both sides; where it differs from this page, this page describes the
server engine (see section 8).

The word **unverified** marks a rule that has not been confirmed.

## 1. Threading and ordering

- The NPC-Server runs on **one script thread under one script lock**. Scripts are serialised: no two scripts run at once, and a
  script that never gives control back freezes every script.
- Events raised by `trigger`, `callnpc` and object creation are **queued** and dispatched on the **next** script frame (100 ms),
  not inline. Only the events that were queued when the dispatch began are run in that dispatch.
- A run that takes more than one second prints
  `Script: slow event <event> of <Type> <Name> took N.N seconds (it stops everything that waits for scripts)`; repeat reports come
  every 10 minutes with a count.

## 2. Server start order

Scripts load in this order at start:

1. **Classes** are loaded (`onClassLoaded` after each).
2. **Database NPCs** (`npcs/npc*.txt`): all are created first in ID order, their `this.` variables loaded from their [files](../formats/npc-files.md), then
   **every** NPC gets `onCreated`, then **every** NPC gets `onInitialized`.
3. **Weapons**: each weapon's server part gets `onCreated` as it loads. A weapon whose text, time and checksum did not change is not
   reloaded.
4. **Level NPCs**: their `onCreated` is **held** until classes, database NPCs and weapons are done.
5. Saved put-NPC levels are loaded.
6. Pending `onServerListConnect` / `onServerListerConnect` events run.

Rules around creation:

- Database NPC IDs below `1000` are refused (except old put-NPC files named `LOCALN...`). A duplicate ID is loaded under a free ID.
- A database NPC file replaced at run time gets `onCreated` only (a brand new NPC gets `onCreated` and `onInitialized`).
- NPCs put back from saved state get `onInitialized` only. A level NPC placed by script (`putnpc2`) gets `onInitialized` or
  `onCreated` depending on how it was made.
- A level's NPC `onCreated` is queued for the next frame after the level is registered; a level loaded while NPCs are being created is
  created after the NPC that asked, so chains of levels loading each other never nest.
- Editing a script from the RC/NC re-runs `onCreated` on that object; weapon and class edits re-run their `onCreated` /
  `onClassLoaded`.

> **Trap:** at `onCreated` of a database NPC other NPCs exist (all are created before any `onCreated` runs), but **weapons and
> level NPCs may not**. Do not `findnpc` a level NPC in a database NPC's `onCreated`; wait for a later event or a timeout.

## 3. Stopping and restarting the NPC-Server

- `/npcshutdown` and `/npckill` stop it: no script runs, database NPCs leave the world, and halted scripts end their sleeps.
- `/npcstart` reloads classes (`onClassLoaded`), database NPCs (`onCreated`, `onInitialized`), weapons (their `this.` variables are
  **cleared** and `onCreated` runs again) and level NPC scripts (variables cleared, `onCreated`).

## 4. Event table

"Receiver" is who gets the call; arguments are in the order the handler receives them.

### Player and level events

| Event | Arguments | Receivers | Notes |
| --- | --- | --- | --- |
| `onPlayerEnters` | none (`player` is set) | every NPC of the level; on a gmap the 3x3 levels around once per gmap stay; **then** the player's **own weapons** | |
| `onPlayerLeaves` | none | the player's weapons first, then the level's NPCs, **then** the player leaves the level | `player.level` still names the level inside the handler |
| `onPlayerChats` | `message` | the level's NPCs | not for RC or NC chat |
| `onPlayerTouchsMe` | none | the touched NPC | |
| `onPlayerTouchsOther` | none | NPCs near the player | on gmaps limited by option `eventdistance` |
| `onPlayerHurt`, `onPlayerDies`, `onPlayerLaysItem`, `onCompusdied` | none | level NPCs | `player` is set |
| `onWasHit`, `onExploded`, `onWasShot` | **none** | the NPC | |
| `onWasPelt` | carry object type | the NPC | |
| `onWasThrown`, `onMovementFinished`, `onNpcWarped`, `onUpdateAni` | | the NPC | |
| `onActionProjectile` | `params...` of `setshootparams` | the NPC that is hit | the Control-NPC gets `x, y, params...` where the projectile lands |
| `onActionServerSide` | `params...` | a weapon, a database NPC or a level NPC | from `triggerserver("gui", weapon, ...)` (any weapon on the server, owned or not, unless option `triggerownedweapons`) or `triggerserver("npc", name, ...)`; a level NPC gets the action first |
| `onAction<name>` | `(player, params joined by commas)` for registered triggers | an NPC | from `triggeraction`; the action's shape must cover the position. `level.triggeraction` runs without a player |

### Server-wide events

| Event | Arguments | Receivers |
| --- | --- | --- |
| `onPlayerLogin` / `onPlayerLogout` | the **player object** (it is also `player`) | every database NPC, then every weapon (ordered by name), then level NPCs that define it |
| `onPlayerKilled` | `(victim, killer)`; `player` is the victim | database NPCs, then weapons; only on a client's claim; a self-kill raises nothing |
| `onPlayerNickChanges` | `player` | database NPCs, then weapons |
| `onPlayerLanguageChanges` | `(player, language)`; also once after login if language is not `English` | database NPCs, then weapons |
| `onServerListerConnect` | none | database NPCs, then weapons |
| `onLevelFileUpdated` | `filename` | database NPCs, then weapons (batched over 150 ms; also for the server's own writes) |
| `onLoadedLevelNPCs` | `levelname` | database NPCs, then weapons |
| `onAllRCChat` | `text` | database NPCs, then weapons |
| `onRemoteControlLogin` | | database NPCs, then weapons |
| `onReceiveText` | `(type, option, lines)` | the script waiting for it |
| `onLoadedAccount` | | a script that made `new TServerPlayer(account)` |

### Control-NPC only

`onPM(sender, lines...)` (`params[0]` is the sender, the rest are the lines), `onRCChat(...)` (the parts between commas),
`onServerListConnect`, `onItemDrop(levelname, x, y, type)`, `onActionPlayerOnline`.

### Look events (player's joined classes)

`onBodyChanges`, `onHeadChanges`, `onNickChanges`, `onSwordChanges`, each with `(new, old)`.

### Network objects

`onConnect`, `onReceiveData`, `onClose`, `onNewClient`, `onReceiveUDPData` and the like are raised on the object that made the
socket or request. See [Server objects: other](server-objects-other.md).

### Not raised on the server (no handler is called)

`onPlayerShoots`, `onSwitchPlayerToObserver`, `onFileDownloaded`, `onLogMessage`, `onShieldChanges`. Key and mouse events
(`onKeyDown`, `onMouseDown`, ...), `onWeaponFired` and the like are client-side events.

> **Trap:** `onWasHit` has **no parameters** on the server. The NPC cannot see "who hit me" from the arguments; read `player` and the
> NPC's own members.

> **Trap:** `onPlayerLogin(pl)` is raised for every login to every database NPC, every weapon and any level NPC that defines it. A
> weapon that has `onPlayerLogin` runs for **every** player, not just its owner.

## 5. Events that are not on the table

- `onTimeout`: any script whose timer is due; level NPCs may be **held**, see [timers](runtime-timers.md#5-level-npcs-that-are-held).
- `onCreated`, `onInitialized`: section 2.
- Events raised by `trigger()` / `scheduleevent()` use the name you give; the `on` prefix is added if missing:
  `trigger("Done")` raises `onDone`.
- `catchevent(obj, "event", handler)`: a catcher receives the **sender first**, then the event's own arguments. Events from an object
  named `N` are raised as `N.onEvent` for catchers. `ignoreevent(obj, "event")` removes it.

## 6. Paused scripts and replacement

- With `this.ispaused = true`: no events are queued, no scheduled events fire, `update` does nothing and host events do not run.
  Timers stay **due** and fire after the pause ends. Functions that other objects call still run.
- A script replaced from the RC (edit), reset, or whose object is destroyed ends its own sleeping run when it would resume, and
  cancels its scheduled events. Reloading the script clears scheduled events, registered triggers and the PM handler of that NPC.
- `this.initialized` is true until the main code first ran (read-only).

## 7. Destroying objects

`destroy()` on an NPC removes it; its timer and scheduled events are cancelled, and a run still suspended on that NPC ends when it
would resume. A caller that calls into a destroyed object gets `0`. A database NPC's file is deleted when the NPC is deleted.

## 8. Differences from other pages of this documentation

| Page | Claim | What the server does |
| --- | --- | --- |
| [Events reference](events-reference.md) | `onPlayerLogin(account, communityname)`, scope "Client (RC)" | The server raises `onPlayerLogin(pl)` with the **player object**, to database NPCs, weapons and level NPCs. |
| Events reference | `onWasHit(obj)` with information in `obj` | No parameters. |
| Events reference | `onPlayerDies`, `onPlayerHurt` scope "Client" | The server also raises them on nearby level NPCs. |
| Events reference | `onPlayerEnters` and `onPlayerLeaves` scope "Server" | Also delivered to the player's own weapons. |

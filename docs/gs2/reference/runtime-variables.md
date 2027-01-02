# Runtime semantics: variable scopes, lifetimes and persistence

Which variable prefix lives where, how long it lives, and what reaches the disk on the Alpaxis NPC-Server. Part of the
[runtime semantics](runtime-semantics.md) set. For the one-line table of prefixes see [Variables](../basics/variables.md); this page
adds the lifetimes and the save rules.

The word **unverified** marks a rule that has not been confirmed.

## 1. The prefixes at a glance

| Prefix | Belongs to | Lives until | Saved to disk |
| --- | --- | --- | --- |
| `temp.x` (or a bare undeclared name inside a function) | one function call | the call returns | never |
| function parameters | one function call (a `temp` alias) | the call returns | never |
| `this.x` | the script's own object (NPC, weapon, class instance) | the object is destroyed or its script is replaced and reset | database NPCs only (FLAG lines); see section 4 |
| `thiso.x` | the object that raised the current event, else the script's own | the event | as `this.` of that object |
| `params[n]` | the event or run that started the call | the run | never |
| `player.x`, `player.stat_x` | the event's current player | the player's session | as the player's account flags without prefix, see section 5 |
| `playero.x` | the event's player (kept when a function runs "for" another player) | the session | same |
| `client.x`, `clientr.x` | the current player's account flags | forever (account file) | account flags (`clientr.` is also sent to the client) |
| `server.x`, `serverr.x` | server flags | forever (`serverflags.txt`) | server flags (`serverr.` is readable by clients) |
| a global object (`TStaticVar` named object) | the whole server | server stop | no |
| `level.x` | the event's level (else the NPC's or player's level) | the level in memory | no |

## 2. `temp`, parameters and `params`

- Every call, including a call to a function of the **same script**, gets its **own** `temp` frame. A callee never sees the
  caller's `temp` variables, and the caller never sees the callee's.
- Every parameter is bound in that frame: `function f(a, b)` makes `temp.a` and `temp.b`, and the bare `a` is an alias for
  `temp.a`. A parameter with no argument is `0`.
- A call's `temp` object is named after its function (visible in `getcallstack()` text).
- `temp` variables survive `sleep` and `waitfor` for the same run: the suspended flow keeps its frame.
- `params` belongs to the **run**, not to the call. A function reads the `params` of the **event that started the run**; its own
  arguments are the parameter names. This holds for same-script functions and joined-class functions. A call into **another
  object's** function (`other.f(x)`) starts with its own `params`.
- After `waitfor` resumes because an event with parameters arrived, `params` is replaced in place by the awaited event's
  parameters. A timeout leaves `params` unchanged.

```gs2
function onPlayerChats(msg) {
  helper("x");                // helper's "arg" is "x"; params[0] inside helper is still msg
}
function helper(arg) {
  echo(params[0]);            // the chat message, not "x"
  echo(arg);                  // "x"
}
```

> **Trap:** do not read `params[n]` inside a helper expecting its own call arguments. Name the parameters.

## 3. `this`, `thiso`, `with` and the current player

- `this` is the script's own object.
- `thiso` is the object that **raised** the event; when none, it is the script's own object. It is how a catcher or a
  trigger handler knows its sender.
- `with (obj) { ... }`:
  - `with (aPlayer)` makes the player the "current player" (`player`, `player.` paths and host functions that need a player) but
    does **not** change `this`.
  - `with` of any other target (an NPC, a level, a GUI object) makes it `this` inside the block.
  - `with (this.x)` on a member that was never set, or is empty, **makes the object** and runs the block, so `with (this.settings) { speed = 2; }`
    sets `this.settings.speed`.
  - `with` of `null`, `0` or a value that is not an object **skips the block**.
  - `client` and `clientr` inside `with (aPlayer)` are that player's flags.
  - `this.(@name) = v` inside `with (npc)` sets the variable of that NPC, as `this.x = v` does.
  - A function called inside `with (aPlayer)` inherits that player as the current player.
- A function called **on another player** (`killer.f()`) runs for that player: `player`, `client` and `clientr` are theirs, while
  `playero` stays the event's player.
- A bare name resolves in this order: objects of `with`, local frame, `temp` aliases, the object's members, then globals.
  A function of the script, or of a joined class, wins over a global function of the same name.
- A parameter named `player` or `level` is the function's own variable: `function greet(player)` uses the player it was given.
- Assigning a bare name that is also the name of a weapon, class or NPC makes a variable of your script; it does not change that script.
- A function called on a variable that holds no object does nothing and gives `0`. It is not called on your own script instead.
- `makevar("player.gold")` and `makevar("clientr.x")` reach the same properties and flags as writing the name does.
- `player` is the event's current player. `playero` is the event's player. `level` is the event's level, else the NPC's or player's
  level. A script run with no player (a `timeout` or a server event) has no player, and a player-needing function gives `0`.
- A bare `client` or `clientr` is the current player's group.
- Inside a function **called by another script**, `player` is the **caller's** event player, unless the called script's own event
  provides another ([Server objects](server-objects.md)).

## 4. `this.` variables and what is saved

Where the `this.` variables of an object come back after a restart depends on what the object is.

| Object | `this.` variables after a server restart |
| --- | --- |
| Database NPC (`npcs/npc*.txt`) | **kept**, stored in the block `variables:` of the [NPC file](../formats/npc-files.md), in older files as `FLAG` lines |
| Weapon (server part) | **lost** (reset on NPC-Server restart) |
| Level NPC | **lost**; NPCs put by a script and kept by `putnpcs` keep theirs |
| Class instance | follows the object that joined it |

Database NPCs are written:

- at a clean stop (`SIGTERM` or `/npcshutdown`);
- every **60 minutes** (only NPCs whose variables changed are written);
- when the NC edits the NPC, and when it is warped.

They are **never** written when `this.dontsave = true`.

FLAG line rules:

| Value | On disk, then read back |
| --- | --- |
| number `1` | `1`, number `1` |
| text `"0"` or number `0` | `0`, **empty text** (a stored `0` reads back as `""`) |
| a number whose text reads back to the same number | a number |
| anything else | text (a comma list reads back as an array when it looks like one) |
| empty text, a game object, a function | no line at all |
| array | quoted comma text |

Names keep their case. A fractional timer is stored (`TIMEOUT 49.9222`). The old `npc.flags` property was removed: `this.flags` is
an ordinary variable.

> **Trap:** after a restart a stored `0` is `""`. Both still compare equal to `0` numerically (`"" == 0` is true), so write
> `if (this.count < 1)`, not a text test such as `this.count == "0"`.

> **Trap:** a weapon's `this.` data is gone after `/npcstart` (reload) and after a restart. Keep durable per-player data in
> `player.` / `clientr.` flags, and durable shared data in `server.` flags or a database NPC.

`this.dontsave` also stops `putnpcs` from storing a put NPC.

## 5. Player variables: `client.`, `clientr.` and `player.x`

- `client.x` and `clientr.x` are the account's **flags** of that name (`FLAG clientr.gold=5` in the account file). A field name is the
  exact flag name, so `clientr.gold` is the flag `clientr.gold`. Nested names (`clientr.a.b`) are fields of one flag. Arrays are
  written as comma text. `clientr.` flags are sent to the client.
- Writes are collected and go back to the flags **when the script lock is left**, and before `addweapon` sends its packet. A change
  made by one run is visible to the next run, not to a client reading mid-run.
- A flag can hold a value and be the prefix of longer names: `clientr.node = 1` and `clientr.node.x = 5` are two flags, and both read back.
- A flag's value is kept whole, however long it is. (The old option `cropflags`, which cut it, no longer exists; its line in the server options is ignored.)
- A client may set flags on its own: the server accepts a player's flag write for any name except `gr.x`, `gr.y`, `gr.z` and names
  starting `this.`, `clientr.` or `serverr.` (option `clientflagsonly` narrows this further).
- A player's own variables (`player.stat_x`, or `this.x` inside a class the player joined) are the account's flags **without** a
  prefix. They are loaded at login, refreshed before each script run (so flags changed elsewhere show up),
  and committed before a save (logout, the periodic save every 5 minutes, `saveaccount()`) and at the end of a run that touched one
  by a bare name.
  - An empty text makes **no** flag.
  - `"0"` reads back as empty text.
  - `player.stat_x` written becomes a flag at the next save at the latest. (`name` is reserved: `player.name` is not a variable you can create, see [Variables](../basics/variables.md#the-reserved-name-name).)

## 6. Server flags: `server.` and `serverr.`

- They load as fields when the **outermost** script run takes the script lock and commit when it leaves it. A changed or new field
  sets the flag (saved in `serverflags.txt`, and told to clients when it is a `serverr.` flag). An emptied or removed field deletes the flag.
- Values are text (section 3 of [values](runtime-values.md)): a number is stored as its number text.
- `serverr.time.day` is a flag of that whole name (dots do not nest).
- `server.` flags exist only on the server. `serverr.` flags are readable by clients.
- The fields are the live copy during a run; the flag file is written at the commit when the outermost run leaves the lock.

```gs2
function onPlayerLogin(pl) {
  server.logins = server.logins + 1;     // text in the flag, number while the run lasts
  with (pl)
    clientr.lastseen = timevar2;         // a flag of that player, sent to the client
}
```

(`onPlayerLogin` takes the player object; see [events and lifecycle](runtime-events.md).)

## 7. Global objects

`new TStaticVar("name")` reuses an object of that name (a **global** variable store). Unnamed `new Type()` makes a fresh object each
time (internal name `__anonymous:N`, freed when nothing refers to it). `TStaticVar.destroy()` empties it and cancels its timers.
An unknown `new` type stores empty text and the event goes on. Global objects are not saved.

Details of the object types are in [Server objects](server-objects.md) and [TScriptVar objects](server-objects-vars.md).

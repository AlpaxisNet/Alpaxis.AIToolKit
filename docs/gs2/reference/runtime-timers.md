# Runtime semantics: timers, scheduled events, sleep and suspension

How time works for a server-side script on the Alpaxis NPC-Server: the 100 ms script frame, `timeout`, `setTimer`,
`scheduleevent`, `sleep`, `waitfor`, and what happens to a waiting script when it is replaced or its object dies. Part of the
[runtime semantics](runtime-semantics.md) set. The page [Timeouts and looping](../basics/timeouts.md) describes the **client**:
its 0.05 s minimum does not apply here (section 1).

The word **unverified** marks a rule that has not been confirmed.

## 1. The script frame

The NPC-Server loop runs a script frame every **100 ms**.
Per frame, in this order:

1. the frame time advances (previous frame time plus 100 ms, or the real clock if it drifted by more than half a frame);
2. queued scripted NPCs get their `onCreated`;
3. queued events run (only the ones queued when the dispatch began);
4. for each global script: due **scheduled events**, due NPC scheduled callbacks, then the `onTimeout` of a due timer;
5. then the players' scheduled events.

Consequences:

- **Timers and scheduled events have a 0.1 s resolution.** `timeout = 0.05` fires on the next frame, about 0.1 s later. Do not design
  server code around anything finer than 0.1 s.
- `trigger`, `callnpc` and `new` do not run the handler inline; the handler runs at step 3 of the next frame.
- A timer is compared as `(due - now) <= 0.0001` seconds.

> **Trap:** the basics page promises a 0.05 s minimum delay. That is the client. On the server use 0.1 s as the unit and `sleep`
> waits (section 4) are accurate only to about 50 ms to 100 ms.

## 2. `timeout` and `setTimer`

- `timeout = N;` and `setTimer(N);` start the timer of the script object. `N` is in **seconds**.
- A timer fires **once**. To repeat, set it again in `onTimeout`:

```gs2
function onCreated() {
  timeout = 1;
}
function onTimeout() {
  this.ticks = this.ticks + 1;
  timeout = 1;               // set again, or it never fires again
}
```

- `N` greater than `0.0001` sets the due time to frame time plus `N`. `N` equal to or below `0.0001` (including `0` and a negative
  value), a NaN or an infinite value **cancels** the timer.
- Reading `timeout` in the same run that set it gives the value set; later reads give the **remaining seconds** (`0` when no timer).
- A paused or halted script keeps its timer: it is still due when the script runs again, and fires then.
- `this.timeout` and `this.settimer(n)` are per script object. A level NPC's timer is `npc.timeout`.
- A `timeout` in a condition in a converted GS1 script means the event (`istimeout`), not a time. This applies only to converted
  GS1 code.
- Database NPCs may store a fractional timer in their FLAG lines (`TIMEOUT 49.9222`), so a database NPC keeps its timer across a
  clean restart.

## 3. `scheduleevent` and `cancelevents`

`this.scheduleevent(delay, "name", args...)` (or `scheduleevent(...)` in the NPC's script):

- Returns `false` (and schedules nothing) if the script is halted or paused, if `delay` is negative or not finite, or if the name is
  empty. `delay = 0` is allowed and fires on the next frame.
- The event name gets the prefix `on` if it is missing: `scheduleevent(2, "Spawn")` raises `onSpawn`.
- The extra arguments become the handler's parameters. An event scheduled on a receiver object (`npc.scheduleevent(...)`) calls
  `Object.onName` when that form exists.
- `cancelevents("name")` cancels the scheduled events of that name on the object. Destroying the object cancels all of them.
- Each scheduled event fires **once**.

```gs2
function onPlayerEnters() {
  scheduleevent(5, "Greet", player.account);
}
function onGreet(acct) {
  echo("hello " @ acct);
}
```

> **Trap:** do not count on `player` inside a scheduled event. A run started by a timer or a server event has no player context
> (player-needing functions give `0`); the same is expected of a scheduled event (unverified). Pass what you need as arguments, as
> with `player.account` above.

## 4. `sleep` and `waitfor`

Both **suspend only the calling run**. Everything else in the server goes on.

| Call | Behaviour |
| --- | --- |
| `sleep(t)` | `t` in **seconds**. `t <= 0` or NaN goes on at once. The wait is truncated to whole milliseconds. |
| `waitfor(obj, "event", timeout)` | waits for the event. Returns `true` when the event came, `false` on a timeout. `timeout <= 0` or no possible suspension returns `false` at once. |

Details:

- The suspended flow keeps its `player`, `temp`, `with` and call frames.
- A `sleep` in a function that **another object called** suspends the caller too (it is one chain).
- A `sleep` inside a native synchronous call (a property getter or setter, a host callback) cannot suspend: it **blocks** for its
  time and stops all scripts. Do not sleep in those.
- Suspended runs are resumed by a 50 ms check loop, so a `sleep(1)` ends between 1.0 and about 1.05 s
  late.
- Each resumed part counts as one call in `scriptcalls`.
- A script does **not** wait for sleeping scripts to finish at server start.
- Loop counts reset when the run sleeps or waits (section 3 of [errors and limits](runtime-errors-limits.md#3-loop-guard)); a loop
  with a `sleep` in it is never stopped by the loop guard.
- `waitfor` compares the event name in lower case without the `on` prefix and without an object name prefix. An invalid object or an
  empty event gives `false`.
- `waitfor` returns `true` at once for an object whose event **already happened** (for example the SQL request's `onReceiveData`).
- Without a third argument `waitfor` waits at most **60 seconds**.
- When a `waitfor` resumes because the event arrived, the awaited event's parameters replace `params`. The object's own handler
  function **also** runs first, and every waiting script resumes.

```gs2
function onActionServerSide(cmd) {
  if (cmd == "buy") {
    sleep(2);                              // this run waits; other scripts keep going
    echo("paid " @ player.account);        // player is still the same
  }
}
```

> **Trap:** on the server a `sleep` does **not** use or cancel the `timeout` timer.

### What ends a suspended run

- The script is replaced (edited, reset, `destroy`, unregistered): the sleeping run ends when it would resume. Nothing runs after it.
- The server stops: all waits are dropped.
- The player who was the run's `player` leaves: the run **continues**; `player` is still the (now offline) object.
- The NPC-Server is stopped or the server is set to sleep when nobody is on (option `sleepwhennoplayers`, off by default):
  no timers or resumes fire until it runs again. How missed sleeps are caught up is unknown.

## 5. Level NPCs that are held

With the server option `holdidlelevelnpcs` (default **on** since 2026-11-29), a GS2 **level NPC**'s `onTimeout`, scheduled events and
receiver timers **do not run** while no player is near its level (the level itself, or on a gmap the 3x3 levels around a player, kept
for 30 seconds), unless the NPC called `this.timereverywhere()`. They stay due and fire once when a player comes near.

Never held: database NPCs, weapons, classes, direct calls, `trigger`, `callnpc`, `putnpc2` creation, `onCreated` at load, and
`sleep`/`waitfor` resumptions. A level NPC converted from GS1 has a timeout that is **always** held.

> **Trap:** a clock, patrol or respawn in a **level NPC** stops when the level is empty. Put time-critical logic in a database
> NPC or a weapon, or call `timereverywhere()`.

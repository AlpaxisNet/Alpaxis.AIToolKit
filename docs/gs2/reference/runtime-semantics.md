# GS2 runtime semantics (server side)

How a server-side GS2 script **behaves while it runs** on the Alpaxis NPC-Server: values and conversions, variable scopes and what
is saved, function calls, events, timers, suspension, errors and limits. The
[compiler reference](compiler-reference.md) says what the compiler accepts; these pages say what the engine does when the
script runs.

> **Rule for all code on this server:** do not use `floor`, `ceil`, `round`, `Math.floor`, `Math.ceil` or `Math.round`. They
> return `0` with no error. Use `int()` ([values](runtime-values.md#5-int-and-random)).

## Pages

| Page | What it covers |
| --- | --- |
| [Values, conversions and arrays](runtime-values.md) | Value types, text to number and back, arithmetic edge cases, `int()` and `random()`, truthiness, equality, arrays, copy or reference, names and members. |
| [Variables, scopes and persistence](runtime-variables.md) | `temp`, parameters, `params`, `this`, `thiso`, `with`, the current player, `client.`, `clientr.`, `server.`, `serverr.`, what reaches the disk and when. |
| [Functions, calls and joined classes](runtime-calls.md) | Arguments, return values, lookup order, calling other objects, `join`, `class::function`, recursion limit, call stack. |
| [Events and the NPC lifecycle](runtime-events.md) | Start order, every server event with its arguments and receivers, `onCreated` and `onInitialized`, reload and stop behaviour. |
| [Timers, scheduled events, sleep and suspension](runtime-timers.md) | The 100 ms frame, `timeout`, `scheduleevent`, `sleep`, `waitfor`, held level NPCs. |
| [Errors, diagnostics and limits](runtime-errors-limits.md) | Silent versus printed errors with exact texts, the loop guard, size limits, how to debug. |

## One-screen cheat sheet

Values and conversion:

- Text that does not start with a number reads as `-1`, so it is **true** in a condition. `""`, `"0"`, `"false"` are false.
- `==` on two texts ignores case. Numbers compare with a `0.0001` tolerance.
- `/` and `%` by zero give `0`. `+` adds numbers even for text (`"3" + "4"` is `7`); join text with `@`.
- A number prints with at most 9 decimals and never above `2147483647`.
- `int(x)` floors, also for negatives (`int(-1.5)` is `-2`). `random(a, b)` is a float.
- Out-of-range array reads give `""` or `0` and never raise an error; writes past the end grow the array, negative writes are ignored.

Names:

- Variable and member names are **case-sensitive**; function and event names are not; class names are.

Calls:

- A missing argument is `0`; extra arguments are ignored; a function without a `return` gives `0`.
- `params` is the **run's** (the event's), not the function's.
- `temp` is private to each call. `this.` of a **weapon** or **level NPC** is lost on restart; a **database NPC's** is saved.
- A call into another object's function needs `public function`; arrays are copied across objects and linked inside one script.

Time:

- The server frame is 100 ms. A timer fires once and must be set again.
- `sleep` and `waitfor` suspend only that run. A level NPC's timer does not run while no player is near (unless `timereverywhere()`).

Errors:

- A missing function on your own object prints once; on another object it prints nothing. There is no `try`/`catch`.
- Loops stop at `maxlooplimit` (default and maximum `100000`); a loop with `sleep` is never stopped.

## Differences from the client-side script machine

| Area | Client | Server (Alpaxis NPC-Server) |
| --- | --- | --- |
| Time resolution | 0.05 s minimum delay | 0.1 s frame; a timer is set once and fires once |
| `sleep` | shares the timeout | does not use the timeout timer |
| `waitfor` | the awaited event is consumed | the object's event function runs first and every waiter resumes |
| Loop limit | not measured here (unverified) | `maxlooplimit` per object, default and maximum 100000 |
| Script lock | not measured here (unverified) | one lock for the whole NPC-Server: a slow script freezes all |
| Persistence | `client.` flags go to the account on both sides ([Variables](../basics/variables.md)) | database NPC `this.` variables are saved (FLAG lines); weapon and level NPC ones are not |
| Player | one local player | `player` is the event's player and is absent in timers and server events |
| Client-only functions (`triggerserver`, `seteffect`, `play`, `emit`, ...) | work | do nothing, return `0`, print one line |
| Level NPC timers | always run | held while no player is near (`holdidlelevelnpcs`) |
| Other behaviour to know | | arrays compare element-wise; `link()` shares; a missing member returned directly is `""`; waking events are not consumed |

## Corrections to other pages of this documentation

| Page | Claim | What the server does |
| --- | --- | --- |
| [Timeouts and looping](../basics/timeouts.md) | minimum delay 0.05 s (20 FPS) | true for the client only; the server frame is 100 ms |
| [Events reference](events-reference.md) | `onPlayerLogin(account, communityname)`, scope Client (RC) | `onPlayerLogin(pl)` with the player **object**, to database NPCs, weapons and level NPCs |
| Events reference | `onWasHit(obj)` | no parameters on the server |
| Events reference | `onPlayerDies` / `onPlayerHurt` scope Client | also raised on nearby level NPCs on the server |
| [Variables](../basics/variables.md) | prefix table | does not say that `server.`/`serverr.` fields commit at lock boundaries, that values are text, or that only database NPC `this.` variables are saved ([variables](runtime-variables.md#4-this-variables-and-what-is-saved)) |

## Related pages

- [Server globals](server-globals.md) and [Server objects](server-objects.md): the functions and objects themselves.
- [Compiler expressions](compiler-expressions.md), [statements](compiler-statements.md), [functions](compiler-functions.md).
- [GS2 good practice](../good-practice.md), [Server-side and client-side](../basics/server-client.md).

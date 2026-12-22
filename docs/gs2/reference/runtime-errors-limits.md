# Runtime semantics: errors, diagnostics and limits

Which operations raise a visible script error on the Alpaxis NPC-Server, which fail silently, the exact error text an RC sees, and
the limits that protect the server. Part of the [runtime semantics](runtime-semantics.md) set.

The word **unverified** marks a rule that has not been confirmed.

## 1. Where errors go

- The server log and the NPC-Control (the RC chat) get the script error lines. With the server option `logscripterrorstofile` they go
  to `logs/scripterrors.txt` instead.
- Lines of the engine itself start with `Script:`. The lines are also copied into the server's debug log category `scripts`
  (option `debuglog`).
- A script cannot catch an error: there is no `try`/`catch`. A failing call returns `0` and the script goes on; a thrown error ends
  the **run**, not the server.
- `this.scripterrors` holds the texts of the object's errors without the `Script: ` prefix: at most 20, unique; `null` when there are
  none.
- A run that was cancelled because its script was replaced or unloaded is **not** reported.

## 2. Which things are errors

### Silent (no message at all)

| Operation | Result |
| --- | --- |
| reading a member that does not exist | `""` in place, `0` when stored; no message is written |
| division or modulo by `0` | `0` |
| array read out of range or negative | `""` or `0`, see [values](runtime-values.md#9-arrays) |
| array write to a negative index | ignored |
| `delete` out of range | nothing |
| calling a missing function **on another object** (`obj.nosuch()`) | `0`, nothing printed today |
| `floor`, `ceil`, `round`, `Math.floor`, `Math.ceil`, `Math.round` | `0`, nothing printed (use `int()`) |
| `for (x : notAnArray)` | the loop body does not run |
| `with (null)` | the block is skipped |
| an unknown `new Type` | stores empty text, the event goes on |
| a client-only function after its first report | `0` |

### Printed

| Situation | Text |
| --- | --- |
| a function that does not exist, called on the script's own object | `Script: Function <name> not found in function <f> in script of <Type> <Name>` |
| `new` of a type that does not exist as an object creator | `Script: Object creator <name> not found in function <f> in script of <Type> <Name>` |
| a client-only function called on the server | `Script: <name> is a client-only function, called in function <f> in script of <Type> <Name>; it does nothing on the server` |
| recursion too deep | `Script: Callstack overrun in function <f> of <Type> <Name>` |
| loop guard | `Script: Loop limit exceeded in <script>.<function> in event <event> of <Type> <Name>` |
| any other exception in an event | `Script: <ExceptionType>: <message> in event <event> of <Type> <Name>` |
| a run that takes over 1 second | `Script: slow event <event> of <Type> <Name> took N.N seconds (it stops everything that waits for scripts)` |
| a script that does not compile | `Could not compile weapon script <name> as GS2: <error>`, plus `(read as GS1: ...)` lines |

How often:

- The "function not found", "client-only function" and "object creator" lines are printed **once per message per machine**, so a
  loop does not flood the chat. The "function not found" line is suppressed for one object when it sets
  `this.scriptlogmissingfunctions = false`.
- The loop-limit and exception lines are reported the first time, then at counts 10, 100, 1000 and so on, written as `(N times)`.
- Slow-event reports repeat every 10 minutes with a count.

`<Type>` is one of the script kinds (`Weapon`, `LevelNpc`, `Class`, `Player`); `<Name>` is the NPC, weapon or class name.

> **Trap:** because a missing function on another object prints nothing, a typo in `findnpc("x").onDoSomething()` is invisible.
> Spell-check names, and check `hasfunction("name")` on the target when it matters.

> **Trap:** `Script: Function X not found` after a refactor usually means the class that defined X is not joined (or has not loaded
> yet). Read the RC chat after every edit; see [Remote Control](../basics/remote-control.md).

## 3. Loop guard

Every loop instruction is counted. When a **run** executes too many loop iterations the engine stops it.

- The limit is `maxlooplimit` per script object. The server maximum is **100000**, and it is the default. A script may set its own value in the range **100 to 1000000**; reads are
  clamped to the server maximum.
- The count is per loop instruction, per stretch of a run across calls of the same function.
- The count **resets** when the run `sleep`s or `waitfor`s, so a loop with a sleep in it is never stopped.
- Exceeding it throws `Loop limit exceeded in <script>.<function>`. The run ends. A host call that fell into it returns `0`.
  The server is not stopped.
- There is **no** instruction-count or time limit other than this guard. A script that never ends without looping through a counted
  instruction (a circular jump between duplicate function definitions, for example) holds the script lock and freezes all scripts.

> **Trap:** the guard counts iterations, not time. A loop of 100000 iterations of a heavy call (string building, file reads) can
> still take seconds and print the slow-event line. Keep per-event work small and spread large jobs over several events with
> `scheduleevent` (0.1 s granularity) or `sleep`.

## 4. Memory and size limits

| Limit | Value |
| --- | --- |
| script source size | 1,048,576 characters (a longer part is refused) |
| call depth | 10000 nominal; in practice about 500 to 1200 |
| `new` of a multidimensional array | each dimension clamped to 10000 |
| array **write** growth | no cap seen in the engine (unverified); an index of a million allocates a million cells |
| database query | stops at 10 seconds, at most 100000 rows or 32 MB |
| flag value | not cut; the old option `cropflags` no longer exists |
| hosted servers: sockets / data | at most 32 sockets and 8 MB of data (see [Server objects: other](server-objects-other.md)) |

HTTP, socket and file limits are described with their functions in [Server globals: data and network](server-globals-data-network.md).

## 5. How to debug

1. Edit the script, then read the RC chat. The server prints a line such as `Weapon/GUI-script <name> added/updated by <account>`
   followed by any compile or run-time error.
2. Use `echo(text)` (goes to the NPC-Control chat and the log) for tracing; `getcallstackinfo()` gives the call chain as text (line numbers are always `0`).
3. For an event that is not firing, check the [event table](runtime-events.md#4-event-table), `this.ispaused`, and whether the
   object is a **held** level NPC ([timers](runtime-timers.md#5-level-npcs-that-are-held)).
4. For a variable that "disappears", check [persistence](runtime-variables.md#4-this-variables-and-what-is-saved).

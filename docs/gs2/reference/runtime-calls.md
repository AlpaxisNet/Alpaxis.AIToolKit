# Runtime semantics: functions, calls and joined classes

What happens when a script calls a function on the Alpaxis NPC-Server: argument passing, the order in which a name is looked up,
`this` in a called function, recursion limits and the rules for joined classes. Part of the [runtime semantics](runtime-semantics.md)
set. For how the compiler declares functions and parameters see [Functions, parameters and calls](compiler-functions.md).

The word **unverified** marks a rule that has not been confirmed.

## 1. Arguments and return values

- Arguments are bound to the parameter names in the call's own `temp` frame ([variables](runtime-variables.md#2-temp-parameters-and-params)).
- **Missing argument:** the parameter is `0` (it reads as `0` in numbers and `0` in text). No error.
- **Extra arguments:** ignored by the callee (they are not readable by name; `params` is the run's, not the call's).
- **A name that does not exist** passed as an argument arrives as `0`.
- **Return:** `return v;` gives `v`. A function that reaches its end, or `return;`, gives `0`. A host call into a function that
  fails returns `0`.
- Array and object arguments follow [copy or reference](runtime-values.md#11-copy-or-reference): a same-script call links an array,
  a call into another object's function copies it. An array element that holds an array or an object is passed by reference link;
  a text or a number element is passed by value.
- Functions are first-class values in members: `this.onDone = function() { ... }` is found without regard to case by `this.ondone()`.

```gs2
function add(a, b) {
  return a + b;
}
function onCreated() {
  echo(add(2));          // 2 : b is 0
  echo(add(2, 3, 4));    // 5 : the 4 is ignored
}
```

## 2. Lookup order

When a script calls `name(args)` the engine looks in this order (`OP_CALL`):

1. a function of the object named by an enclosing `with`;
2. a function of the **script itself** (case-insensitive);
3. `class::function(args)` when written with the double colon (see section 4);
4. a member of `this` or of the receiver (the object before the dot);
5. a function of a **joined class**;
6. a built-in global function;
7. a built-in property of the receiver;
8. otherwise the function is **missing**.

Consequences:

- A function you define **hides** a global function of the same name, in that script and in any class it joins.
- A call into **another object** (`other.f()`, `findnpc("x").f()`) needs `f` to be declared `public function`. A function that is not
  public can only be called on `this` (or on the object itself).
- Function names are matched without regard to case. Variable and member names are not ([values](runtime-values.md#12-names-members-and-dotted-variables)).
- The **missing function** result is `0`; the script goes on (see [errors](runtime-errors-limits.md)).

> **Trap:** a function named like a built-in (`strlen`, `random`, `showimg`) silently replaces the built-in inside that script and its
> joined classes. Use a distinct name.

## 3. Calling other objects

| Call | Runs on | Notes |
| --- | --- | --- |
| `f()` | the same machine | the same script's function; shares `this` |
| `this.f()` | the same machine | |
| `class::f()` | the same machine, in the code of that class | `this` is unchanged (section 4) |
| `findnpc("name").f(a)` / `Other.f(a)` | the **other object's** machine | needs `public`; arguments and an array result are copied; own `params` and `temp` |
| `findweapon("name").f()` | the weapon's machine | same |
| `obj.trigger("action", a, b)` / `callnpc(i, "event", a)` | queued event | does not return a value, see [events](runtime-events.md) |
| `with (npc) f();` | as `with`: the NPC's function if it has one | |

While a call into another object runs, `getcallstack()` links the frames; a `sleep()` in the called function suspends the **caller**
too ([timers and suspension](runtime-timers.md)).

## 4. Joined classes

`join("classname");` makes the object take on a class. The class name is matched exactly (case-sensitive). A class is a script that
has functions and may have lines outside functions ("main code").

- **Main code of a class** (lines outside any function) runs **once for each object that joins it**, after the code that joined
  ends (queued, not inline). Classes joined by that class run after it.
- **Events** look up their function in the script first, then in joined classes in order (depth first, each class once).
- **Init events** are different: for `onCreated`, `onInitialized` and the first-frame init, **every** handler runs: the script's own
  first, then each joined class's, each once, on the original receiver. A class `onCreated` does **not** need the NPC to call it.
- `class::function(args)` calls `function` in the class `classname` (class name exact, function name any case) on the **same**
  `this`. It searches only that class and the classes it joined.
- `leave("classname")` detaches the class. `isinclass("classname")` tells whether the object joined it.
- A joined class's `this.x` is the joining object's `this.x`. For a player, a class's `this.x` is the player's flag
  ([variables](runtime-variables.md#5-player-variables-client-clientr-and-playerx)).

```gs2
// class: Timers
function startClock() { this.tick = 0; timeout = 1; }
function onTimeout() { this.tick++; timeout = 1; }

// NPC
join("Timers");
function onCreated() { startClock(); }    // runs the class function on this NPC
```

> **Trap:** if both the NPC and a joined class define `onTimeout`, only the **NPC's** runs for a normal event (the script wins).
> The "every handler runs" rule is for the init events only.

> **Trap:** the class's main code runs **after** the code that joined it has ended, so do not rely in the same stretch of code on
> variables that the class's main code sets (unverified for classes joined at run time from inside a function).

## 5. Recursion and call depth

- A script has a hard call depth of 10000, and the engine also checks its own stack space. In practice a recursive script stops after **about 500 to 1200 calls**.
- At the limit the engine prints `Script: Callstack overrun in function <f> of <Type> <Name>`, the call returns `0`, and calls that
  are in progress in that chain make no further calls.
- Each call also costs a `temp` frame: deep recursion is both slow and memory hungry. Write loops as `while`, not as recursion,
  unless the depth is small.
- Loops are limited separately (`maxlooplimit`, see [errors and limits](runtime-errors-limits.md#3-loop-guard)).

## 6. Callbacks and lambdas

- `function() {...}` stored in a variable is a value; calling it by name through the member works as `obj.name()`.
- `scheduleevent`, `catchevent` and `registerTrigger` take names or function values as callbacks; see [events](runtime-events.md).
- A callback invoked by the host (an event) is a fresh run: it has its own `temp`, and `params` of that event.

## 7. Call stack information

`getcallstack()` lists the calls from the first call to the running one; `getcallstackinfo()` returns text like
`in obj.func() at line 0 by caller.onCreated() at line 0`. The line number is always `0` (scripts carry no line numbers). An event
or a host call starts a **new** chain. `this.getcallstack()` returns nothing.

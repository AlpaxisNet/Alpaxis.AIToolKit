# Compiler reference: functions, parameters and calls

Part of the [GS2 compiler reference](compiler-reference.md). For the plain introduction see [Functions](../basics/functions.md); the events an
engine calls are in the [Events reference](events-reference.md).

## 1. Function declaration

A script is a list of functions and statements. The compiler registers each function by name and skips its body when the main code runs. The engine finds functions by name.

### 1.1 Forms

```gs2
function onCreated() { ... }                // ordinary
public function setHealth(amount) { ... }   // callable from other objects
private function helper() { ... }           // accepted; same as an ordinary function
function a.b(x) { ... }                     // object-qualified name "a.b"
function f(a:number, b:string):void { ... } // types are read and dropped
function f(a, b)                             // header with no body (see below)
```

- `function name(parameters) statement`: the body is **one statement**, normally a block. `function f() return 1;` is accepted.
- `public` is a reserved word; `private` is only recognized before `function` (a word elsewhere). Neither has an effect other than the one described in
  [call resolution](#5-call-resolution-and-public).
- `function a.b()` registers the name as written, with the object prefix: the table entry is `a.b`. It is found when a call on an object named `a` asks for `b`
  (unverified).
- `a:type` after a parameter and `:type` after the parameter list are accepted and ignored. `var x`, `var x:type`, `var x = 1` declare nothing: `var x = 1;` is `x = 1;` (a bare name; use
  `temp.x`).
- A **header without a body** directly before another `function` is an empty function that does nothing: `function a() function b() { }` declares both. The compiler cannot
  tell this from a function whose `{` you forgot, and it reports nothing for it.
- **A function declared inside a block** (inside an `if`, a loop or another function) is still a function of the script. Its body is jumped over where it stands. It is not local.
- Two functions with the **same name**: only the first is in the table. The second is compiled but jumped over, and its body never runs. Do not define `onCreated` twice.
- `onServerListerConnect` is also registered as `universe.onServerListerConnect`.
- A function that does not end with a `return` gets `return 0;` appended, so every call returns a value (`0` by default).
- A function that contains any call is marked so that each call counts toward the loop/step limit (see [limits](compiler-limits.md#4-run-time-limits-that-matter)).

## 2. Parameters

Parameter list: names separated by commas, a trailing comma is accepted. Each parameter is bound in the call's `temp` frame, so inside the function both `amount` and
`temp.amount` reach it.

```gs2
function damage(target, amount) {
  with (target) hp -= amount;       // target and amount are parameters
  return temp.amount;               // same as amount
}
```

| Situation | What happens |
| --- | --- |
| Fewer arguments than parameters | The missing ones are `0` (a number). No error. |
| More arguments than parameters | The extra arguments are ignored, but all arguments stay readable as `params[0]`, `params[1]`, ... |
| `params` | The array of all arguments of the current call. `params.size()` is the count actually passed. Use it to detect missing arguments. |
| Default values: `function f(a = 5)` | The compiler accepts it (a parameter is an expression), but the compiler turns it into an **assignment run on entry**, not into a default. The caller's value is not preserved the way a real default would be. **Do not use it**; test `params.size()` or compare with `0` instead. (Not tested.) |
| Types: `a:int` | Ignored. |

Defaulting idiom that works:

```gs2
function spawn(kind, count) {
  if (params.size() < 2) count = 1;
  if (kind == 0) kind = "mob";      // a missing text argument is the number 0
}
```

A missing argument is the **number** `0`, not an empty text; to give a text default test `if (!kind)` and assign. (A parameter cannot be called `name`: [reserved](compiler-expressions.md#12-identifiers-keywords-and-case).)

## 3. By value and by reference

Rules of the engine:

- **Numbers and text** are passed by value.
- **Objects** (NPCs, players, controls, `TStaticVar`) are always references: changing a member inside the function changes the object.
- **Arrays** passed to a function **of the same object** (a normal local call) are linked: `arr.add(1)`, `arr[2] = 5` inside the function change the caller's array;
  assigning the whole parameter (`arr = 7;`) only changes the local name.
- Arrays passed to a function of **another object** (`other.f(arr)`), and arrays returned from such a function, are **copied** in and out.
- `a = b` where `b` holds an array **copies** the array; the result of a call or a literal is taken over without a copy.
- `return this.list;` returns the variable itself: the caller may then change the object's own array. Return a copy (`temp.c = this.list; return temp.c;`) if that is not wanted.

## 4. Call forms

| Form | Meaning |
| --- | --- |
| `f(a, b)` | Call by name: [resolution order](#5-call-resolution-and-public). |
| `obj.f(a)` | Call `f` on an object or object-valued variable (`this.f()`, `temp.npc.f()`, `player.f()` for built-ins). |
| `class::f(a)` | Call function `f` of the joined class `class` on this object (class-qualified). Statement-level and expression-level. |
| `obj.(expr)(a)` | Dynamic: the function name comes from `expr` (text). |
| `f(a)(b)` | Chained call: the result of the first call is called again. Unusual; unverified. |
| `(expr).f()` | Call on the result of an expression. |
| `temp.cb(a)` | Call through a variable holding a function value (a lambda's value). Behaviour on the engine is unverified for names that are not functions of the script. |

- **Arguments are evaluated from the last to the first**, and passed to the function in order. `f(g(), h())` runs `h()` before `g()`. Do not rely on a side-effect order
  between arguments. The same holds for array literals.
- Builtin calls the compiler specializes (`sin`, `int`, `random`, `min`, ...) evaluate their arguments in written order ([builtins](compiler-builtins.md#2-builtin-calls-the-compiler-compiles-itself)).
- A call used as a statement drops its return value.
- Names accept `::` segments: `utility_math::clamp(5, 0, 3)` is one name, handled by the engine.

## 5. Call resolution and `public`

At run time a call `f(args)` is resolved in this order (first hit wins), case-insensitively for the function name:

1. A function of the **running script** (including functions the script added).
2. A class-qualified name `class::f` of a joined class.
3. A member function of the object in a surrounding `with`, or of `this`.
4. A function of a **joined class** of this object (`join("class")`), searched through the classes that class joined.
5. A **builtin engine function** (the [functions reference](functions-reference.md)).
6. A property or function of the receiver (for `obj.f()` forms).

If nothing is found, the engine logs `Function X not found in function Y` and the call returns `0`. A function that only exists on the client, called in a server script,
logs one line and returns `0`.

`public` matters for calls **from outside**: when the receiver is an object other than `this` (`other.setHealth(5)`, `npcs[0].f()`), only functions declared `public function` are
found. Calls on `this` (including joined classes) do not need `public`. Events the engine fires do not need it either.

```gs2
// NPC "Shop"
public function sell(item) { ... }   // other scripts can call Shop.sell(...)
function onCreated() { ... }
```

## 6. Case sensitivity

| Thing | Case |
| --- | --- |
| Function names, event names | Not case-sensitive (looked up lowercase). `onCreated`, `oncreated` and `ONCREATED` are the same function. A duplicate differing only in case is a duplicate. |
| Properties of built-in objects (`player.hearts`) | Not case-sensitive. |
| Variables, members, parameters, `temp.` names | **Case-sensitive**. |
| Global objects (`server`, `client`) and class names in `join("Class")` | Case-sensitive. |
| Object creators (`new GuiWindowCtrl`) | Case-sensitive. |
| Strings compared with `==` | Not case-sensitive ([comparison](compiler-expressions.md#43-comparison-and-equality)). |

## 7. Lambdas and callbacks

- `function(args) body` in an expression compiles to a function named `function_100_N` in the script's table (N counts the lambdas) and evaluates to a reference to it.
- The body may use the enclosing function's variables only through `this.` or object members: it is a separate function with its own `temp.` frame.
- Passing a function **name as text** is the usual callback form and what the timing functions expect (`scheduleevent(1, "onTick", ...)`, see
  [Advanced GS2 features](advanced-features.md) and [Timeouts](../basics/timeouts.md)).
- A lambda called on the spot, `function(x) { ... }(3)`, is an Alpaxis extension. Other servers reject it; assign it to a variable first.
- `sleep(seconds)` pauses only the calling script; other scripts keep running. `waitfor(obj, event[, timeout])` waits for an event ([builtins](compiler-builtins.md#2-builtin-calls-the-compiler-compiles-itself)).

## 8. Events and registration

- The compiler does **not** register events. A function named `onSomething` is an ordinary entry in the function table; the engine looks it up by name when it fires `Something`.
  There is no flag to set and no declaration beyond writing the function with the right name (see [Events reference](events-reference.md) for names and parameters).
- GS2 scripts have no GS1 event flags. They exist only for scripts read as GS1, where `if (playerenters)` blocks set them.
- The engine also accepts a few older spellings of GS1 events when it routes them: `playertouchesme` for `playertouchsme`, `playertouchesother` for
  `playertouchsother`, `playerhurted` for `playerhurt`, `wasshooted` for `wasshot`. Prefer the names in the events reference.
- Event names are matched with or without the leading `on`, ignoring case.
- An event function receives the engine's arguments in order; missing ones are `0`, extra ones are ignored ([parameters](#2-parameters)).
- Calling an event function yourself (`onCreated();`) is an ordinary call.

## 9. Examples

```gs2
// class "util_math"
function clamp(v, lo, hi) {
  if (v < lo) return lo;
  if (v > hi) return hi;
  return v;
}

// weapon
function onCreated() {
  join("util_math");                       // literal: the server lists the class
  temp.x = clamp(15, 0, 10);              // 10
  temp.y = util_math::clamp(-3, 0, 10);   // 0, class-qualified
}

public function addScore(points) {         // callable as obj.addScore(5)
  this.score += points;
  return this.score;
}
```

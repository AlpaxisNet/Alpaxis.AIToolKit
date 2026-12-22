# Compiler reference: statements and scoping

Part of the [GS2 compiler reference](compiler-reference.md). Expressions are on [Lexical rules and expressions](compiler-expressions.md);
function declarations are on [Functions, parameters and calls](compiler-functions.md).

## 1. Statement basics

- A statement ends with `;`. A **missing semicolon is an error** (`malformed input at line N`), except directly before a `}` after `return`, `break`
  and `continue` (`if (x) { return }` is accepted, a local extension).
- A lone `;` is an empty statement and is allowed anywhere a statement is allowed (`if (x);` has an empty body).
- A block `{ ... }` is a statement. Blocks do not create a variable scope: `temp.` names live for the whole function call.
- A script is a list of statements and functions at its top. Statements outside functions run once when the script runs, in order; functions are jumped over
  ([pipeline](compiler-reference.md#13-what-a-compilation-returns)). Function declarations are also allowed inside blocks (see [functions](compiler-functions.md#1-function-declaration)).

### 1.1 Expression statements

An expression followed by `;` is a statement: an assignment, a call, `x++`. Several can be written with commas before the `;`, and each is its own statement, in order:

```gs2
this.x = 10, this.y = 20;     // same as two statements
```

Each part must *do* something (an assignment, a call, `++` or `--`); a part that is only a value (`this.x = 1, 2;`) is a syntax error in the strict reading.

A name or value alone (`temp.a;`, `hide;`, `3;`) generates no useful code. Only these bare words are real calls (they are old commands that GS2 keeps as calls):
`destroy`, `hide`, `show` and `enableweapons`; see [builtins](compiler-builtins.md#6-old-commands-and-bare-words).
Write them with parentheses (`destroy();`) in new code.

## 2. Old-style commands without parentheses

The compiler accepts an old GS1 command written as a statement with its arguments up to the `;`:

```gs2
setshape 1, 32, 32;
play hit.wav;
```

They are read by the GS1 reader and rewritten into a call. They are listed in [builtins](compiler-builtins.md#6-old-commands-and-bare-words). The arguments are old-style
text: a bare word is a string, `#a`-style codes work. Prefer the parenthesised GS2 functions of the [functions reference](functions-reference.md).

## 3. Control flow

### 3.1 `if`, `elseif`, `else`

```gs2
if (temp.a > 1) {
  ...
} elseif (temp.a == 1) {
  ...
} else {
  ...
}
```

- `else if` is accepted as well as `elseif` (an `else` followed by an `if` statement).
- The body is one statement: a block or a single statement. Without braces, `else` attaches to the nearest `if`.
- The condition is true when its number value is non-zero ([values](compiler-expressions.md#2-values-and-conversions)).
- **A lone `=` in the condition is compiled as `==`**: `if (temp.a = 5)` compares `temp.a` with `5`, it does not assign. This applies to `if`, `elseif`, `while` and
  `do ... while` conditions (the outermost assignment of the condition expression), not to `for`, `switch`, the ternary operator or arguments after another assignment.
  Still write `==`: other compilers and readers will not forgive it.

### 3.2 `for`

```gs2
for (temp.i = 0; temp.i < 10; temp.i++) { ... }
for (;;) { if (done) break; }          // empty condition is true
```

- `for (init; condition; step)`: each part may be empty. An empty condition is always true.
- A semicolon after the step is accepted: `for (a; b; c;)` (a local extension).
- `init` and `step` are single expressions: the comma is not an operator, so `for (a = 0, b = 1; ...; a++, b++)` is a syntax error. Put the second statement before the
  loop or at the end of the body.
- `continue` jumps to the step.

### 3.3 `for (x : list)` (foreach)

```gs2
for (temp.item : temp.items) { echo(temp.item); }
```

- The left side is a variable that receives each element. The right side is evaluated once and read as an array (a comma text works as an array).
- For a number or text element the loop variable gets a **copy**. For an element that is an array or an object it refers to the **same** array or object, so
  changing it changes the original (unverified for every nested case).
- The loop walks the list by index. Adding or removing elements of the list inside the loop has unverified effects: do not.
- `break` and `continue` work. The loop counts as a loop for the [loop limit](compiler-limits.md#4-run-time-limits-that-matter).

### 3.4 `while` and `do ... while`

```gs2
while (temp.i < 10) { temp.i++; }
do { temp.i++; } while (temp.i < 10);
```

- `do statement while (condition);` needs the `;` at the end. `continue` in a `do` loop jumps to the condition test.
- A `do` loop behaves as a normal do-while.
- Every iteration counts toward the loop limit (`Loop limit exceeded in <script>.<function>`, see [limits](compiler-limits.md#4-run-time-limits-that-matter)).
  `sleep` or `waitfor` resets the count.

### 3.5 `switch`

```gs2
switch (temp.cmd) {
  case "go":
  case "run":
    echo("move");
    break;
  case 5:
    echo("five");
    break;
  default:
    echo("unknown");
}
```

- Cases are tested in the order written with the same rules as `==` (text compares ignoring case, numbers with the `0.0001` tolerance). The first match wins.
- A case body **falls through** into the next one unless it ends with `break` (as in C). Stacked labels (`case "go": case "run":`) share one body.
- `default` is an unconditional jump at the place it is written: put it **last**. A `case` written after `default` can never be reached.
- A `case` label may be any expression, not only a constant; it is evaluated when tested.
- Statements between `{` and the first `case` are accepted and **never run**.
- `break` leaves the switch. `continue` inside a `switch` continues the **enclosing loop** in GS2.
- A label before `switch` (`here: switch (...) { ... break here; }`) lets `break here;` leave it; `continue here;` is an error (`continue to undefined loop label`).
- No `case` matches and no `default`: the switch is skipped.

### 3.6 `with`

```gs2
with (temp.window) {
  width = 300;          // sets temp.window.width
  visible = true;
}
```

- `with (expr) statement` makes the object the first place in the lookup of bare names (reads, writes and function calls).
- If `expr` is a member that was never set or is empty (`with (this.settings)`), the object is made and the body runs.
- If `expr` is `null`, `0` or a value that is not an object, the **whole body is skipped** (no error). Test it first if the body has side effects you need.
- `with (player)` makes the player the current player for the body; `this` does not change for a player target.
- `return`, `break`, `continue` and `goto` that leave a `with` end it correctly. A `with` nested inside a function that returns is not a problem.
- Bare names inside the block are looked up in `obj` first (the full order is in [section 5](#5-variable-scope)). To be sure which variable you touch, write `obj.x = 1;`.

### 3.7 `break`, `continue`, labels, `goto`, `return`

- `break;` leaves the innermost loop or switch; `continue;` goes to the next iteration (loops) or to the enclosing loop (inside a switch).
  Outside a loop or switch they compile to nothing (**no error**).
- A loop may carry a label: `outer: for (...) { for (...) { if (x) break outer; } }`. `break label;` and `continue label;` name a label of an enclosing loop
  (or `switch` for `break`). Errors: `break to undefined loop label 'x'`, `continue to undefined loop label 'x'`, `duplicate loop label 'x'`.
- `goto name;` and `name:` are an **Alpaxis extension**: other servers reject them. Labels are per function (a label of one function cannot be jumped to
  from another); a label after the last statement is allowed. `goto` to a missing label is `goto to undefined label(s) in function 'f': a, b`.
  A `goto` out of a `with` block closes the `with`. Do not use `goto` in scripts that must also compile on other servers.
- `return;` returns `0`. `return expr;` returns the value; `return this.x = value;` assigns and returns the assigned value. A function with no `return` at the end returns `0`. The `;` may be left out only right before `}`.
- `return` of an array or object returns the variable itself (for arrays on the same object: by reference; to another object: a copy, see
  [functions](compiler-functions.md#3-by-value-and-by-reference)).

### 3.8 `new` as a statement

```gs2
new GuiWindowCtrl("MyWindow") {
  profile = GuiBlueWindowProfile;
  width = 200;
}
new TStaticVar();
```

- `new Type(args) { block }` and `new Type(args);` are statements. The object is created, the block is a `with` block for it, and then it is added to the enclosing
  control (the compiler calls `addcontrol` on the parent; GUI nesting depends on this).
- The first argument is the object's name. With no argument the name is `unknown_object`.
- `new (expr)(args) { ... }` takes the type from a text expression.
- The block form is a statement **only**: `temp.w = new GuiWindowCtrl("W") { ... };` is a syntax error, because an expression `new` has no block. Create it with a name and use the name:
  `new GuiWindowCtrl("W") { ... }` and then `W.visible = true;` ([good practice](../good-practice.md)). See also [GUI controls](gui-controls.md).
- Inside the block, property assignments are written `property = value;`. A nested `new` inside the block is a child.

## 4. Declarations

### 4.1 `const`

```gs2
const MAX_HP = 100;
const SPEED = 1.5 * 2;
```

- `const NAME = expression;` (the `;` may be omitted before another declaration).
- A constant is **substituted where it is used**: its expression is compiled again at each use. `const R = random(1, 10);` gives a new number at each use.
- A name used **before** its `const` line in the text is an ordinary variable at that place (the compiler does not know the constant yet).
- A constant may be declared inside a function body. It runs nothing and is a constant for the whole script from that point.
- A constant that mentions itself (`const A = A + 1;`) reads the name as a plain variable inside its own value (no loop).
- Constants are not variables: `NAME = 3;` is not an assignment to the constant (its behaviour is unverified; do not write it).

### 4.2 `enum`

```gs2
enum Color { Red, Green = 5, Blue }       // Red 0, Green 5, Blue 6
enum { A, B }                              // unnamed: A and B become constants
enum Mode { Idle = "idle", Busy }          // text member; the count restarts: Busy is 1
```

- Members without `= value` are one more than the member before (the first is `0`). After a member whose value is not a number (text), the count restarts, so
  the next one is `1`. Decimal and negative numbers keep their value.
- A named enum is read as `Color.Red` or `Color::Red`. `Color.(expr)` looks a member up by a name held in a variable at run time (it builds a name table).
- A trailing comma after the last member is accepted (other servers reject it).
- An unnamed enum defines each member as a script constant (same as `const`).
- An enum may appear inside a function body; it runs nothing.
- The value of a member is a number, a text, or `0` for any other expression.

### 4.3 `import`

```gs2
import utility_math;
temp.m = new Math();
temp.v = temp.m.clamp(5, 0, 3);
```

- A line `import name;` (also `import dir/name;`, `import a.b.c;`) is removed from the code before it is read and remembered. It never causes a compile error by itself and
  has no effect at run time.
- The type name is the part after the last `.` or `/`, with a leading `class_` removed, compared ignoring case.
- For `new Type(args)` where `Type` was imported, the compiler writes (in a hoisted temporary):
  `temp.__objN = new TStaticVar(); temp.__objN.join("class"); temp.__objN.Type(args);`
  and the value of the `new` expression is **what the function named `Type` of that class returns**. So the class must have a function named like the type that
  `return this;`, otherwise the variable gets `0`:

```gs2
// class: utility_math
function Math() {
  return this;
}
function clamp(v, lo, hi) {
  return max(lo, min(hi, v));
}
```

- Imported classes are **not** listed in the list of joined classes unless the script also calls `join("literal")`.
- Documentation of the intended use of `import` is in [Advanced GS2 features](advanced-features.md). Treat the official behaviour of `import` as unverified; the rewrite above is this
  compiler's.

### 4.4 `join`

- `join("class_name");` (and `this.join("name")`, `temp.obj.join("name")`) joins a class at run time: the class's functions become callable on the object,
  and its main-code lines run for the joining object once.
- Only a call with a **string literal** is recorded as a joined class (what the server tells clients to download). `join(temp.cls)` runs but is not recorded.
- Class names are case-sensitive.
- A call `join` is an ordinary call: it can sit in a function or at the top of the script.

## 5. Variable scope

Prefixes name the storage ([Variables](../basics/variables.md) explains how to use them):

| Prefix | Meaning |
| --- | --- |
| `temp.x` | Local to the running call of the function; gone when it returns. Per function call, not per block. |
| `this.x` | Member of the object (NPC, weapon, class script) the script is on. |
| `thiso.x` | The original object when a function is called from another object's scope (advanced; see [Variables](../basics/variables.md)). |
| `player` | The player object of the event (current player). `playero` is the original player of the chain. |
| `level` | The current level object (for an NPC). |
| `params` | The array of all arguments of the current call, including extra ones. |
| `client.`, `server.`, `serverr.`, `clientr.`, etc. | Predeclared global objects; the names are exact-case. |

A **bare name** (`count = 1;`, `x`) is looked up at run time in this order: the objects of enclosing `with` blocks, the parameters and `temp` of the current call, the members of
`this`, then global variables. Writing a bare name for a new variable creates a global
([good practice](../good-practice.md) says not to). Always write the prefix.

A function's parameter `a` is stored in the call's temp frame, so both `a` and `temp.a` reach it. `temp.` variables are never visible to a function you call.

The words `playerx`, `playery`, `playerz`, `playerdir` and `playerreading` are read as `player.x`, `player.y`, ...

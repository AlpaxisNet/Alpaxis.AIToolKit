# GS2 compiler reference

What the GS2 compiler of the Alpaxis server accepts, rejects and rewrites. This is the exact language definition behind
every other page of this documentation: read it when you need to know *why* a script does not compile, what a construct
really means, or which spelling is safe.

The word **unverified** marks a behaviour that has not been confirmed.

## Pages

| Page | What it covers |
| --- | --- |
| This page | The pipeline, the `//#CLIENTSIDE` marker, GS1 against GS2 detection, the response of a compilation, a cheat sheet of the rules that bite, corrections to other pages. |
| [Lexical rules and expressions](compiler-expressions.md) | Comments, identifiers, case, keywords, numbers, strings, escapes, message codes, values and conversions, every operator with precedence, short-circuit, assignment, `in`, ternary, member access, indexing, array literals, `new`, lambdas. |
| [Statements and scoping](compiler-statements.md) | `if`, `for`, `for (x : list)`, `while`, `do`, `switch`, `break`, `continue`, labels, `goto`, `return`, `with`, `new` statements, `const`, `enum`, `import`, `join`, variable scope and the implicit `this.`. |
| [Functions, parameters and calls](compiler-functions.md) | Function declaration forms, parameter handling, too few and too many arguments, by-value and by-reference, call forms, lookup order, lambdas and callbacks, events and their registration. |
| [Builtins and rewrites](compiler-builtins.md) | Every call the compiler handles itself, every method name it takes over, the old functions it rewrites, GS1 commands and message codes read inside GS2. |
| [Errors, limits and portability](compiler-limits.md) | Each compiler error message, the compile limits, and what the compiler accepts that other servers may reject. |

## 1. The pipeline

A script goes through these stages. Each one is where a particular rule of this reference comes from.

1. **The game server splits the source** at the **first line comment that begins with `//#CLIENTSIDE`**. Everything before it is the server part, everything after it is the
   client part. The two parts are compiled separately and are separate scripts at run time. See [section 1.1](#11-the-clientside-marker).
2. **Size check.** A part longer than 1,048,576 characters is refused (`script too long`). The text is read **one character per byte as Latin-1**: a
   character above U+00FF is compiled as `?`.
3. **Language choice.** The part is read as GS1 or GS2. The compiler looks at the code and tries one language first and the other if that fails.
   See [section 1.2](#12-gs1-or-gs2).
4. **Compiling.** `import name;` lines are handled, constants and enums are substituted, number and string constants are folded, old functions and
   GS1 message codes are rewritten, and `a = 1, b = 2;` becomes two statements. The first syntax error is reported as `malformed input at line N: <that line>`.

The compiler never throws: every failure is a result with a message. Errors are listed in [Errors, limits and portability](compiler-limits.md).

What the compiler does **not** check: that a called function exists (a missing function is a run-time `Function ... not found` and
the call gives `0`), that a variable was assigned before use (an unset variable reads as `0` or empty), argument counts, types,
or that a `case` label is constant. A script that compiles can still be wrong at run time.

### 1.1 The `//#CLIENTSIDE` marker

The rule the game server applies:

- The marker is a **line comment whose text starts with `//#CLIENTSIDE`** (case-sensitive, nothing between `//` and `#`).
  Spaces or tabs before the `//` do not matter.
- It is found by reading the source the way the compiler reads it: a marker inside a `"..."` or `'...'` string, inside a `/* ... */`
  comment, or later in another line comment (`//----> //#CLIENTSIDE`, `// old //#CLIENTSIDE`) **does not count**.
- The first marker wins. A second `//#CLIENTSIDE` inside the client part is just a comment.
- A string ends at its closing quote or at the end of its line (an unclosed string cannot hide the marker on a later line).
- Without a marker the whole script is server-side and there is no client part.
- The text after the marker (with the line breaks right after it removed) is the client part, and the text before it (with the line breaks right before it removed) is the server part. The word `//#CLIENTSIDE` itself is in neither.
- Classes are split the same way: the part before the marker runs on the server and the part after it is what clients get.

```gs2
function onCreated() {          // server part
  this.hp = 100;
}

//#CLIENTSIDE
function onCreated() {          // client part: a separate script with its own onCreated
  echo("client");
}
```

Each part is a complete script on its own. A `join("class")`, a `const`, an `import` or a label written above the marker does not
exist below it. Line numbers in compile errors count from the first line **of the part**, not of the whole file (the client part
starts again at line 1: unverified for the exact offset the game server reports, the compiler itself only sees the part).

See [Server-side and client-side](../basics/server-client.md) for the programming model.

### 1.2 GS1 or GS2

The server compiles every part with the language `Auto`:

1. The compiler picks the language to try first with these signs, in this order:
   - the code **outside functions** tests a GS1 event word as a word of its own (`if (playerenters)`, `if (created)`, `timeout = 0.05;`,
     any `action...` word, and the other GS1 event names): **GS1 first**;
   - or the code has old syntax (a `#` followed by a letter or digit outside strings and comments, a line that starts with one of the
     old commands `setplayerprop setcharprop setcharani setchargender setani setstring say say2 echo setplayerdir setlevel setlevel2
     triggeraction showcharacter` followed by an old-style argument, an old command alone as a statement outside functions, or an old command
     with an old-style argument starting a statement outside functions) **and there is no event function** (`function on...`): **GS1 first**;
   - anything else: **GS2 first**.
2. If the first language fails, the other is tried. GS2 as a second try is read with two GS1 meanings in its code outside
   functions (`timeout` in a condition means the timeout event, an old command written alone is its call).
3. If both fail, a third try reads the script as GS2 with GS1 statements allowed (old commands to the end of the statement, the NPC-Server
   command names, `a = 1, 2;`).
4. If all fail, the error text is the first language's error followed by one line for each other try:
   `(read as GS2: ...)` and `(read as GS2 with GS1 statements: ...)`. The first error is not always the real one: a GS2 script's mistake
   is often reported by the GS1 reader first. Read all the lines.

What this means when you write GS2:

- A script that contains `function onCreated()` (or any `function on...`) is read as GS2 first, even with old commands inside.
- A `#` followed by a letter or digit in code (not inside a string or comment) is a GS1 message code. In a script **with no event function**
  it makes GS1 the first language. Always give a GS2 script at least one `function on...`, or put the `#` inside a string.
- Code outside functions (`join("class");`, `this.x = 1;`) is **not** a sign of GS1 by itself.
- Which language a part was read as decides what it means: the same text can mean different things in GS1 and GS2 (about 5 % of
  real scripts compile both ways with different results).
- The old tags `//#GS1` and `//#GS2` still pick the language, but they are to be removed. When a weapon, class or database NPC with one is
  saved or its file changes, every RC with NPC-Control reads `warning: line 3: remove the //#GS2 tag, the script language is detected
  automatically`. The script is still compiled and saved.

### 1.3 What a compilation returns

A compilation either succeeds or fails with one message ([errors](compiler-limits.md#1-error-messages)). It also records the classes named by `join("literal")`, as a function call `join("x")` or a method call `obj.join("x")` (the unique, sorted names). A `join` whose argument is not a string literal is not recorded.

Consequences:

- Only `join("name")` with a **literal** string is listed as a class of the script. `join(temp.cls)` runs and joins the class at run time, but the
  server does not know of it when it makes the script (and the clients are told only the listed classes).
- Statements written outside any function are compiled in place, in order, and run when the script first runs; function bodies are jumped over.
  A GS2 script keeps this code for its first run only; events run the functions.

## 2. Cheat sheet: the rules that bite

Each line is explained, with the evidence, in the page named at its end.

1. **`==` on two strings ignores case.** `"Hello" == "hello"` is true. For a case-sensitive test use `strequals(a, b)` or compare `a.lower()`
   deliberately. ([expressions](compiler-expressions.md#43-comparison-and-equality))
2. **`+` is always numeric.** `"5" + "3"` is `8`, `"a" + "b"` is `-2`. Join text with `@` (or `SPC`, `NL`, `TAB`). ([expressions](compiler-expressions.md#41-arithmetic))
3. **Precedence is not C's.** `^` binds tighter than `%`, `%` tighter than `*` and `/`; `@` binds looser than `+` and tighter than `<`; `& | xor << >>` bind
   **looser than `==`** and tighter than `&&`. `a & 1 == 1` is `a & (1 == 1)`. ([expressions](compiler-expressions.md#3-operator-precedence))
4. **Division and modulo by zero give `0`**, no error. `%` takes the sign of the divisor. ([expressions](compiler-expressions.md#41-arithmetic))
5. **A text that is not a number is `-1`**, so it is **true** in a condition; the empty text and `"0"` are false. ([expressions](compiler-expressions.md#2-values-and-conversions))
6. **An array or object is false in `if (x)`.** Test `x != null`, `x.size() > 0`, `isobject(x)`. ([expressions](compiler-expressions.md#2-values-and-conversions))
7. **In an `if`, `elseif`, `while` or `do while` condition a lone `=` is read as `==`.** `if (temp.a = 5)` compares. Not in `for`, `switch` or a ternary condition. ([statements](compiler-statements.md#31-if-elseif-else))
8. **Call arguments and array-literal elements are evaluated from the last to the first.** ([functions](compiler-functions.md#4-call-forms))
9. **Missing arguments are `0`, extra arguments are ignored** (but kept in `params`). There are no default parameter values. ([functions](compiler-functions.md#2-parameters))
10. **Method names `add delete insert remove replace clear size type indices link index length substring pos charat starts ends trim tokenize positions subarray lower upper`
    are taken over by the compiler on any receiver.** A method of your own class with one of those names is never called. ([builtins](compiler-builtins.md#3-methods-the-compiler-takes-over))
11. **Write `default:` last in a `switch`.** The compiler tests the labels in the order written and a `default` is an unconditional jump, so a `case` written after it is never reached. `case` tests use `==` (case-insensitive strings, `0.0001` tolerance). Cases fall through. ([statements](compiler-statements.md#35-switch))
12. **`new Type(args) { ... }` with a block is a statement only.** Writing `temp.c = new GuiTabCtrl(...) { ... };` is a syntax error. ([statements](compiler-statements.md#38-new-as-a-statement))
13. **`with (x)` skips its whole body when `x` is null, `0` or not an object.** ([statements](compiler-statements.md#36-with))
14. **A number within `0.0001` of an integer is compiled as that integer.** `0.00001` becomes `0`. ([expressions](compiler-expressions.md#13-numbers))
15. **`int(x)` is `floor(x + 0.0001)` on the server engine**, which rounds negative values down, not toward zero (see the correction below). ([builtins](compiler-builtins.md#22-numeric-builtins))
16. **Only `join("literal")` is registered as a class of the script.** ([this page](#13-what-a-compilation-returns))
17. **Function and event names are case-insensitive, variable and member names are case-sensitive.** ([functions](compiler-functions.md#6-case-sensitivity))
18. **Two functions with the same name: only the first exists.** The second is compiled but jumped over. ([functions](compiler-functions.md#1-function-declaration))
19. **Of the old bare commands only `destroy`, `hide`, `show` and `enableweapons` written alone are calls**; any other bare word as a statement (`dontblock;`, `x;`) does nothing in GS2. ([builtins](compiler-builtins.md#6-old-commands-and-bare-words))
20. **`const` is substituted at every use**, so `const R = random(1, 10);` draws a new number at each use. A name used above its `const` line is a plain variable. ([statements](compiler-statements.md#41-const))
21. **Type annotations are accepted and ignored**: a type after a parameter or after the parameter list (`function f(a:number):void`) and the word `var` in `var x = 1` change nothing. ([functions](compiler-functions.md#11-forms))
22. **`sarraylen("name")` takes the NAME of a variable as text** (`sarraylen("this.list")`), not the array; for a value use `arraylen(x)` or `x.size()`. ([builtins](compiler-builtins.md#23-array-and-text-builtins))
23. **`floor`, `ceil`, `round` are not compiler builtins** and on Alpaxis return `0` (project rule: do not use them, use `int()`). ([builtins](compiler-builtins.md#22-numeric-builtins))
24. **A `function` header with no body before another `function` is an empty function** (`function a() function b() {}` declares two functions). A forgotten `{` is not reported there. ([functions](compiler-functions.md#1-function-declaration))
25. **Unknown escape `\x` is `x`.** `"\d"` is `d`, there is no `\0`, `\x41` or `A`. ([expressions](compiler-expressions.md#14-strings-and-escapes))

## 3. Corrections to other pages of this documentation

These claims in older pages disagree with how the compiler or engine behaves. Treat the right-hand column as the better one until it is re-tested live.

| Page | Claim | What actually happens |
| --- | --- | --- |
| [Strings](../basics/strings.md), "Case-Insensitive Comparison" | `player.chat == "hello"` is "case-sensitive (won't match "Hello" or "HELLO")". | The engine compares two strings with `==`, `!=`, `<`, `>`, `<=`, `>=` ignoring case. `"Hello" == "hello"` is true. Use `strequals` or compare bytes with another method when case matters. `starts()` and `ends()` also ignore case; `pos()` and `index()` on text are case-sensitive. |
| [Math](../basics/math.md) and [Strings](../basics/strings.md) | `int(x)` "truncates"; `int(3.7)` is `3`. | `int` is `floor(x + 0.0001)` in the server engine: `int(3.7)` is `3` but `int(-3.7)` is `-4`, and `int(2.99995)` is `3`. Re-test on a negative value before relying on truncation. |
| [Math](../basics/math.md) | Order of operations: parentheses, exponents, `*` `/`, `+` `-`. | `%` is a separate level between `^` and `*`/`/` (`16 * 4 % 3` is `16`), `-2 ^ 2` is `4`, and `@`, comparison, `==`, bitwise, `&&`, `||`, `?:` and assignment all rank below `+`. See [precedence](compiler-expressions.md#3-operator-precedence). |
| [Math](../basics/math.md) | `10 / 3` prints `3.33333`. | The engine writes a number as text with up to nine decimals, trailing zeros dropped (`3.333333333`), `"0"` for a magnitude below `0.0001`, and caps the magnitude at `2147483647`. |
| [Variables](../basics/variables.md), "Empty Arrays" | `return {};` and `{{}, {7, 8}}` do not compile. | Both compile on Alpaxis. Keep the workaround if the script must also run on other servers. |
| [Advanced GS2 features](advanced-features.md), "Method Name Collisions" | Only `insert`, `delete` and `remove` are taken over as array methods. | Twenty-three method names are taken over; see [the list](compiler-builtins.md#3-methods-the-compiler-takes-over). |
| [Advanced GS2 features](advanced-features.md), `import` | "`import` exposes a script as a named type". | `import` is rewritten at compile time: `new Type(args)` becomes a fresh `TStaticVar`, a `join("class")` on it, and a call of the class's function named `Type` with the arguments. The value of the `new` expression is **what that function returns**, so a constructor must `return this;`. See [import](compiler-statements.md#43-import). |
| [Advanced GS2 features](advanced-features.md), `join()` | `join("class")` "imports a class into the current script". | Only a literal-string argument is recorded as a joined class of the script. |
| [Good practice](../good-practice.md), "Refer to New GUI Controls by Name" | A server refused `temp.tabs = new GuiTabCtrl(...) { ... };`, cause not isolated. | That form is a syntax error: a `new` with a `{ ... }` block exists only as a statement ([new as a statement](compiler-statements.md#38-new-as-a-statement)). |
| [Logic](../basics/logic.md) | `if (a = b)` is not mentioned. | `=` inside an `if`, `elseif`, `while` or `do while` condition is compiled as `==` ([if](compiler-statements.md#31-if-elseif-else)). |

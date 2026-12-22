# Compiler reference: errors, limits and portability

Part of the [GS2 compiler reference](compiler-reference.md). This page lists every message the compiler can return, the limits of a script, the run-time limits that a
compiled script meets, and what this compiler accepts that other servers' compilers may reject.

## 1. Error messages

A failed compile returns one message (several lines when the language was chosen automatically). All lines end with a line break.

| Message | When | What to do |
| --- | --- | --- |
| `script too long: N characters, the most is 1048576` | One part (server side or client side) is more than 1,048,576 characters. | Split the script into classes and `join` them ([good practice](../good-practice.md)). The limit is on each part, counted in characters. |
| `malformed input at line N: <text of that line>` | The compiler found a token it cannot accept. The line is the first line of the first error, and its text is shown (up to 300 characters, then `...`). Lines count from the first line of the part. | Look at that line **and the line before it**: a missing `;` or `)` or an unclosed `"` is reported where the compiler gives up, which is often the next line. See the checklist below. |
| `nested too deeply` | A limit of [section 2](#2-compile-limits) was passed. | Flatten the code: split the function, use `elseif` instead of `else if` chains, avoid generated deep nesting. |
| `nested too deeply at line N: <text>` | Same, with the line. | Same. |
| `statement too long to read` (also `the script takes too long to read`) | A statement is too long or too deeply built to be read (a very long nested list, thousands of message codes in one text). | Split the statement. |
| `break to undefined loop label 'x'` | `break x;` where `x` is not the label of an enclosing loop or switch. | Put the label right before the loop: `x: for (...) { ... break x; }`. |
| `continue to undefined loop label 'x'` | `continue x;` where `x` is not a loop label (a `switch` label is not accepted for `continue`). | Same. |
| `duplicate loop label 'x'` | Two enclosing loops carry the same label. | Rename one. |
| `goto to undefined label(s) in function 'f': a, b` | `goto a;` where `a:` is not in the same function. | Labels are per function. Do not use `goto` for portability. |
| `internal compiler error: <Type>: <message>` | A bug of the compiler. | Simplify the script until it compiles and report the smaller script. |
| `the compiler did not run` | The compiler thread did not finish (never seen in normal use). | Retry. |

Several lines: when the language was chosen automatically and every reading failed, the message is the first reading's error followed by one line for each other try, for example

```
malformed input at line 12: if (a) {
(read as GS2: malformed input at line 12: if (a) {)
(read as GS2 with GS1 statements: malformed input at line 12: if (a) {)
```

The first reading is not always the real one: compare the lines, and when they differ look at the line named by the reading that matches how you wrote the script.

Checklist for `malformed input`:

1. A missing `;` at the end of a statement, or a missing `)`, `]` or `}`. Count the braces of the whole function.
2. A `"` or `'` that is not closed: the string runs on (raw line breaks are allowed in strings), and the error appears many lines later.
3. `temp.x = new Type("n") { ... };` (the block form of `new` is a statement only, [statements](compiler-statements.md#38-new-as-a-statement)).
4. A comma in a `for` header (`for (a = 0, b = 1; ...)`), or a `for` with fewer than two `;`.
5. A stray `#` followed by something that is not a message code, or an old-style command that is not in the command table ([builtins](compiler-builtins.md#6-old-commands-and-bare-words)).
6. A reserved word used as a variable name (`temp.in = 1` is fine, `in = 1` is not; `case`, `default`, `new`, `with`, `int`, `float`, `in`, `xor`, `true`, `false`, `null`).
7. `do { ... } while (...)` without the final `;`.
8. An `elseif` or `else` without a matching `if`, or an `elseif` whose parentheses are missing.
9. A `case` label outside a `switch`, a `default` with something other than `:`.
10. Characters outside Latin-1 in code (outside strings and comments they have no meaning; inside strings they become `?`).
11. A declaration-like syntax GS2 does not have (`let`, `const x : int`, `function f(): int = ...`).
12. Two words in a row that are not a known old command (`Hello there;`).

A script that compiles can still fail at run time. Run-time messages appear in the RC Chat or the NPC log, not in the compile result (see [section 4](#4-run-time-limits-that-matter)).

## 2. Compile limits

These are limits of this compiler.

| What | Limit | Result |
| --- | --- | --- |
| Source length, per part | 1,048,576 characters (1 MiB), counted before the Latin-1 read. | `script too long` |
| Nesting of brackets, blocks, calls, array literals and chained operators in GS2 | Hundreds to thousands of levels, depending on the construct (parentheses about 1,100, lambdas about 780, `elseif` chains about 8,000). | `nested too deeply` |
| Brackets open at once in GS1, and `?` in a row | 256 | `nested too deeply` |
| Name parts in one GS1 name (`a.b.c...`) | 256 | `statement too long to read` |

A real script is nowhere near these.

- A script part is compiled by itself: its own limits, labels, constants and imports.
- The GS1 reading has its own, lower limits (256).

## 3. Portability: what this compiler accepts that other servers may reject

The Alpaxis compiler accepts more than the compilers of other servers in places. A script that must also work on other servers should avoid the following.

| Construct | Status |
| --- | --- |
| `goto label;` and `label:` | Alpaxis extension. Other servers reject it. |
| Immediate lambda call `function(x) {...}(3)` | Alpaxis extension. Other servers reject it. |
| A trailing comma in an `enum` (`enum E { A, B, }`) | Accepted here. Other servers reject it. |
| `const` and `enum` declared inside a function body | Accepted here; other servers may not accept it. |
| Unnamed enums, string enum members, decimal and negative enum members | Accepted here; other servers may not accept them. |
| `|=` and `&=` compound assignments | Accepted; may not work elsewhere. |
| A semicolon after the step in a `for` header (`for (a;b;c;)`) | Alpaxis extension. |
| `return` or `break` or `continue` with no `;` right before `}` | Alpaxis extension. |
| Old commands without parentheses (`setshape 1,32,32;`) inside GS2 code | Accepted, read as GS1. |
| Unary `+` | Accepted and ignored. |
| Reserved words as member names (`temp.int`, `this.default`) | Accepted. |
| Functions declared inside blocks | Accepted; they are script-level functions. |
| Statements before the first `case` of a `switch` | Accepted and never run. |
| A label on a `switch` and `break label;` out of it | Accepted. |
| Message codes (`#a`, `#s(x)`) inside GS2 expressions | Accepted. |
| `var x = 1;`, `a:type`, `function f():type` | Accepted and ignored (GS3 spelling). |
| `class::function(...)` | Accepted. |
| `a = x, y;` and comma statements | Accepted in the lenient reading. |
| Mixed range brackets (`\|a,b>`, `<a,b\|`) | Accepted; may not work elsewhere. |
| `private function` | Accepted; it is an ordinary function. |
| `import` | Rewritten by the compiler as described in [statements](compiler-statements.md#43-import); not an official feature elsewhere. |
| A default parameter value `function f(a = 5)` | Accepted and **not** a default value (see [functions](compiler-functions.md#2-parameters)). |

To stay portable: no `goto`, no immediate lambdas, no trailing enum comma, no GS3-style types, parenthesised calls only, and always `;`.

## 4. Run-time limits that matter

These come from the engine, not the compiler, but every script meets them.

- **Loop limit.** Each iteration of a loop (`for`, `while`, `do`, `for (x : list)`) counts. When one loop instruction has run more than the limit **in one stretch of a run** the script stops with
  `Loop limit exceeded in <script>.<function>` in the log. The count is per loop in the script, over the whole stretch: an inner loop counts the iterations of every round of the outer loop, and a loop in a function
  counts over all calls of that function. The count restarts after every `sleep` or `waitfor`. The default is **100,000** (the server's maximum); a script may set a lower `maxlooplimit` (kept between 100 and
  1,000,000, read as at most 100,000). A loop that waits (`sleep(0.05)`) is the way to run long jobs.
- **Array size** for `setarray` and `new[n]`: 0 to 10,000 elements per dimension.
- **Function not found.** The call returns `0` and the log gets `Script: Function f not found in function g in script of ...`. The same form exists for `Script: Property o.p not found ...` and
  `Script: Object creator X not found ...`.
- **Division by zero, modulo by zero, a missing array element, a missing argument**: `0`, no error, no log.
- **`with` on a missing object**: the body is skipped, no error.
- **Client-only functions in a server script** (and the reverse) log one line and return `0`. See [Server-side and client-side](../basics/server-client.md).
- A compiled script is also limited by what the server accepts for a weapon, class or NPC script (the RC upload size). That limit belongs to the server, not the compiler.

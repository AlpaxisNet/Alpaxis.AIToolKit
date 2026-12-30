# Compiler reference: lexical rules and expressions

Part of the [GS2 compiler reference](compiler-reference.md). This page lists how the compiler reads characters, values and
operators, and what the engine does with them at run time. Sources are listed at the end.

## 1. Lexical rules

### 1.1 Comments and white space

- `// ...` runs to the end of the line. `/* ... */` may span lines; an unclosed `/*` runs to the end of the script with no error.
- Space, tab, carriage return and line feed are white space. Line breaks mean nothing; a statement ends at its `;`.
- Comments are removed before parsing, but the client/server marker (`//#CLIENTSIDE`, the only script header) is
  read from the raw text first ([pipeline](compiler-reference.md#1-the-pipeline)).

### 1.2 Identifiers, keywords and case

- An identifier is `[A-Za-z_$][A-Za-z0-9_$]*`. It may continue with `::` segments (`utility_math::clamp`), which count as one identifier.
- Reserved words (lowercase only, always): `const enum public function if elseif else for while do switch case default with new return
  break continue goto int float _ in true false null xor`. `NULL` is also accepted. `TRUE`, `FALSE` and `In` are ordinary names.
- `private` and `var` are **not** reserved: they are words that mean something only before `function` or at the start of a declaration (see
  [functions](compiler-functions.md#11-forms)).
- `NL`, `SPC` and `TAB` are operators (text `"\n"`, `" "`, `"\t"`), not names, and are always uppercase. A variable named `Tab` is fine; `TAB` is not.
- After a `.` the reserved words are allowed as member names (`temp.int`, `this.default`, `obj.new`). A variable that is only a reserved word is not.
- `name` is reserved too, as a **variable name**: no variable called `name` can be created, whatever the prefix (`temp.name`, `this.name`,
  `params.name`, a parameter `name`, a loop variable `for (temp.name : ...)`). `name` exists only as the **read-only member** of objects
  (`this.name`, `temp.npc.name`, `level.name`); reading it is fine, writing it is not. Use another word (`temp.title`, `temp.playerName`).
  See [Variables](../basics/variables.md#the-reserved-name-name).
- A bare `pi` is the constant 3.14159...; do not use `pi` as the name of your own variable.
- The words `playerx`, `playery`, `playerz`, `playerdir` and `playerreading` are read as `player.x`, `player.y`, `player.z`, `player.dir`, `player.reading`.
  The virtual key names `VK_*` are replaced by their numeric key codes.
- **Case.** The compiler itself does not fold case: `temp.Count` and `temp.count` are two different names. At run time function and event names
  and properties are looked up ignoring case, while variables, members, parameters, class names (`join`) and object creators (`new GuiWindowCtrl`) are case-sensitive.
  See [functions: case sensitivity](compiler-functions.md#6-case-sensitivity).
- A member named by a number is read as one name: `this.falltiles.632` is the member `632` of `this.falltiles` (a dot and digits right behind a value).

### 1.3 Numbers

| Form | Value |
| --- | --- |
| `12`, `1.5`, `.5`, `5.` | Decimal. `5.` and `.5` are accepted. |
| `1e3`, `2.5E-2` | Exponent form, converted exactly at compile time (`1e3` is `1000`). |
| `0x1F`, `0XFF` | Hexadecimal. Up to 8 digits are a 32-bit signed value (`0xFFFFFFFF` is `-1`); longer ones are a larger number (unverified for exact precision). |

Rules for numbers:

- Every number is a double at run time. There is no integer type.
- A number within `0.0001` of an integer is compiled as that integer: `0.00001` is `0`, `2.99995` is `3`. This matches the comparison
  tolerance of the engine, and matters in code such as `if (temp.x == 0.00001)` (always true for `0`).
- A number with no sign is always non-negative: `-5` is the unary minus applied to `5` (folded at compile time when the operand is a literal).
- Magnitudes beyond `2147483647` keep their digits, but the engine caps the text of a number at `2147483647` (see [conversions](#2-values-and-conversions)).

### 1.4 Strings and escapes

- Both `"text"` and `'text'` are strings of the same type. Neither does anything the other does not; pick the one that avoids escaping.
- A string may contain raw line breaks.
- Escapes are exactly: `\n` (line feed), `\t` (tab), `\r` (carriage return), `\"`, `\'` and `\\`. For **any other** character after a backslash,
  the backslash is dropped and the character is kept: `"\d"` is `d`, `"\0"` is `0`, `"\x41"` is `x41`, `"\u0041"` is `u0041`, `"C:\temp"` is `C:` + tab + `emp`.
  There is no way to write a NUL or a numeric escape; use `char(n)`.
- The source is read as Latin-1: characters above `U+00FF` (emoji, most non-Latin letters) are replaced by `?` before the bytes are made, so they cannot be
  written directly in a script. Build them with `char()` only up to 255 (unverified for larger values).
- A string literal is folded when it is joined by `@` with another literal: `"a" @ "b"` becomes `"ab"` at compile time. `.length()` of a literal is folded
  to the number of Latin-1 bytes.

### 1.5 Message codes

A `#` followed by one of the code letters, outside strings and comments, is a **GS1 message code**, even in GS2: `#a` (account), `#n` (nick), `#c`,
`#g`, `#m`, `#1`, `#2`, `#3`, `#5` to `#8`, `#f`, `#D`, `#N`, `#L`, `#F`, `#w`, `#W`, `#s(x)`, `#K(c)`, `#v(x)`, `#p(i)`, `#t(i)`, `#I(v,i)`,
`#e(a,b,text)`, `#T`, `#P(n,i)`, `#P1` to `#P30`, `#C0` to `#C7`. A few more letters are also accepted (`S E b k G i Q R U U2`); which of them the
compiler turns into an expression is listed in [builtins](compiler-builtins.md#7-message-codes). Practical consequences for GS2 code:

- A `#` **inside a string or a comment** is plain text. The detector that sends a script to GS1 first also ignores strings and comments
  ([pipeline](compiler-reference.md#12-gs1-or-gs2)).
- A `#` outside strings and comments followed by a letter or digit that is a code letter is read as a code, even in GS2 code. Followed by anything else
  (`# x`, `#region`) it is a stray `#` token, which is a syntax error inside an expression. Write hash signs only in strings or comments.

### 1.6 Operators and punctuation

`+ - * / % ^ @ SPC NL TAB < > <= >= =< => == != <> = := += -= *= /= ^= %= @= |= &= <<= >>= ++ -- ! ~ & | xor << >> && || ? :` and `in`.

- `=<` is the same as `<=`, `=>` the same as `>=`, `<>` the same as `!=`, `:=` the same as `=`.
- `^` is exponentiation, not xor; xor is the word `xor`. `~` is bitwise not.
- `@` joins text. `@=` appends in place.
- There is no `===`, no `**`, no `&&=`, no `??`, no `?.`.
- Brackets: `( ) [ ] { }`. `{ }` is an array literal in expressions and a block in statements.

## 2. Values and conversions

A value is a number (double), a string (text), an array, an object, or `null`. `true` is `1`, `false` is `0`, `null` and `NULL` are the null value (false in a condition,
`0` in arithmetic). There is no separate boolean: comparison results are `1` and `0` as numbers and print as `1` and `0`, never `true`/`false`.

Conversions applied by the engine:

| From | To number | To text |
| --- | --- | --- |
| number | itself | `0` if below `0.0001` in magnitude, up to 9 decimals with trailing zeros removed, magnitude capped at `2147483647` (so `10 / 3` is `3.333333333`; unverified live) |
| text starting with a number | that number: `"12abc"` is `12`, `"0x10"` is `16`, `" 5"` is `5` (unverified for leading space) | itself |
| empty text | `0` | itself |
| text not starting with a number | **`-1`** (so `"abc" == -1` is true, and `if ("abc")` is true) | itself |
| `"true"` / `"false"` | `1` / `0` | itself |
| array | `0` (unverified) | comma-separated elements |
| object | `0` (unverified) | its name or id (unverified) |
| `null` | `0` | empty text |

Truthiness: a condition is true when its numeric value is non-zero. So `0`, `0.00001`, `""`, `"0"`, `"false"`, `null` and `false` are false; `"abc"`, `-1` and `0.5` are true.
An **array or object in `if (x)` is false** (unverified for every engine version, but see the HTTP page for an observed case, [HTTP requests](../basics/http-requests.md)):
write `x != null`, `x.size() > 0` or `isobject(x)` instead.

Some texts that hold a comma-separated list act as arrays (indexing and `.size()` work on them); the exact rules are in the engine's list notes and are not
repeated here. Prefer a real array.

Out-of-range array reads give `0` (or `""` if the array holds text). `a[i]` reads the index through the number conversion above, so `a["1"]` is `a[1]`.

## 3. Operator precedence

From **tightest** (1) to loosest. Operators on one row have the same precedence; the associativity is given.

| # | Operators | Associativity | Notes |
| --- | --- | --- | --- |
| 1 | `f(args)`, `.member`, `.(expr)`, `[index]`, postfix `++` `--` | left | Chained as far as they go: `a.b(1)[2].c`. |
| 2 | prefix `++ -- ! - + @ ~` | right | `+x` does nothing. `@x` is a cast to text. |
| 3 | `^` | left | Binds tighter than `%`, `*`, `/`. The operands are prefix expressions, so the prefix operator binds tighter than `^`: `-2 ^ 2` is `(-2) ^ 2 = 4`. Chains fold left: `2 ^ 3 ^ 2` is `(2 ^ 3) ^ 2 = 64`. |
| 4 | `%` | left | Tighter than `*` and `/`: `16 * 4 % 3` is `16 * (4 % 3) = 16`. |
| 5 | `*` `/` | left | |
| 6 | `+` `-` | left | |
| 7 | `@` `SPC` `NL` `TAB` | left | Looser than `+`: `"a" @ 1 + 2` is `"a3"`. |
| 8 | `<` `<=` `=<` `>` `>=` `=>` | left | |
| 9 | `==` `!=` `<>` `in` | left | `a == b == c` is `(a == b) == c`. |
| 10 | `&` `\|` `xor` `<<` `>>` | left | **Looser than `==`**, tighter than `&&`: `a & 1 == 1` is `a & (1 == 1)`. Parenthesize every bit test: `(a & 1) == 1`. |
| 11 | `&&` | left | Short-circuit. |
| 12 | `\|\|` | left | Short-circuit. |
| 13 | `? :` | right | `a ? b : c ? d : e` is `a ? b : (c ? d : e)`. The middle part is a full expression. |
| 14 | `= := += -= *= /= ^= %= @= \|= &= <<= >>=` | right | The left side is an assignable thing: variable, member, index. |

Comma: an expression statement may be several expressions separated by commas, each its own statement (see [statements](compiler-statements.md#11-expression-statements)).
A comma is not an operator inside an expression.

Examples that differ from C:

```gs2
temp.a = 2 + 3 @ 4 * 2;     // "58": @ is looser than +, so (2+3) @ (4*2) = "5" @ "8" = "58"
temp.b = 7 % 4 * 2;         // 7 % 4 = 3, then 3 * 2 = 6, same as C here
temp.c = 16 * 4 % 3;        // 16: % first, then 16 * 1
temp.d = 6 & 3 == 3;        // 6 & (3 == 3) = 6 & 1 = 0: a precedence trap
temp.e = (6 & 3) == 3;      // 0: 6 & 3 is 2
temp.f = 2 ^ 3 ^ 2;         // 64
temp.g = -2 ^ 2;            // 4
```

## 4. Operators in detail

### 4.1 Arithmetic

- `+ - * / % ^` **always** convert both sides to numbers. `"5" + "3"` is `8`; `"a" + "b"` is `-2` (both `-1`). To join text use `@`.
- `/` by zero is `0`, not an error and not infinity. `%` by zero is `0`. `%` is a **floor** modulo: the result has the sign of the divisor
  (`-7 % 3` is `2`, `7 % -3` is `-2`).
- `^` is `pow`; a result that is not a number (negative base with fractional exponent) is `0`.
- Unary `-` negates the number value; `+` is ignored; `!x` is `1` when `x` is zero, else `0`.
- `++` and `--` change a variable by `1`; the prefix form gives the new value, the postfix form the old one. They work on array elements and members. On built-in properties of an object, such as `body3d().x++`, they work from client 7.045 and the GameServer that belongs to it; before that write `x += 1`.
- Compound assignments `+= -= *= /= ^= %= @= |= &= <<= >>=` are `a = a op b` with the left side read once; `|=` and `&=` are bitwise.
- At compile time the compiler folds `+ - * / % ^ & | xor << >>` between number literals (and `pi`), except `/` and `%` with a zero right side. `2 + 3` becomes `5`.
- **Rounding.** There is no compiler builtin for `floor`, `ceil` or `round`; on Alpaxis the names return `0` with no error. Use `int()`; see
  [builtins](compiler-builtins.md#22-numeric-builtins) and [Math](../basics/math.md#rounding-and-absolute-value).

### 4.2 Text operators

| Operator | Result |
| --- | --- |
| `a @ b` | `a` then `b` as text. Numbers use the format of [section 2](#2-values-and-conversions): `1 @ 2` is `"12"`, `0.5 @ ""` is `"0.5"`. |
| `a SPC b` | `a`, a space, `b`. |
| `a NL b` | `a`, a line feed, `b`. |
| `a TAB b` | `a`, a tab, `b`. |
| `@x` (prefix) | `x` as text. Use it to force text: `@temp.n == "5"`. |
| `"" @ x` | The usual idiom to turn a value into text. |

`a @ b @ c` folds left. `@` is looser than `+` and `-`, tighter than comparisons, so `"Total: " @ 1 + 2` is `"Total: 3"` and `"x" @ a == "xb"` compares `("x" @ a)` to `"xb"`.

### 4.3 Comparison and equality

- `< <= > >= == !=` (and `=< => <>`) compare **numerically** when both sides are numbers, or one is a number and the other a text (the text is converted, see
  [section 2](#2-values-and-conversions)).
- Two **texts** are compared as text **ignoring case** (ordinal): `"Hello" == "hello"` is `1`, `"a" < "B"` is `1`. This differs from
  what the older [Strings](../basics/strings.md) page says. For a case-sensitive test, `strequals(a, b)` exists as a GS1 function (its case behaviour on
  Alpaxis is unverified); `pos` and `index` on text are case-sensitive, so `a.pos(b) == 0` tests a case-sensitive prefix.
- Numeric comparison has a tolerance of `0.0001`: `0.00001 == 0` is true, `1.00005 == 1` is true.
- A text that is not a number counts as `-1`: `if (temp.text == 5)` with `temp.text = "bob"` is false, `"bob" == -1` is true.
- Results are `1` or `0`.
- Comparing arrays or objects with `==` is not a content comparison; compare their elements yourself.

### 4.4 Logic and bit operators

- `&&` and `||` stop early: `a && b` does not evaluate `b` when `a` is false; `a || b` does not evaluate `b` when `a` is true. Treat the result as `1` or `0`,
  not as one of the operands (unverified for the value left behind), so for a default use `a ? a : "default"`, not `a || "default"`.
- `!` gives `1` or `0`. `!true` is folded to `false` at compile time; `x || true` and `x && false` fold the same way.
- `& | xor << >> ~` convert both sides to a 32-bit integer first, then act. Shift counts use only the low five bits (`1 << 33` is `1 << 1`).
- These bit operators are **below** `==` in precedence (see the table). `if (a & 4)` is fine, `if (a & 4 == 4)` is not.

### 4.5 `in`

`value in range` is the range and list test. Forms:

| Form | Meaning |
| --- | --- |
| `x in \|lo,hi\|` | `lo <= x <= hi` (both ends included). `\|lo\|` with one number tests only `x == lo` (unverified). |
| `x in <lo,hi>` | `lo < x < hi` (both excluded). |
| `x in \|lo,hi>` | `lo <= x < hi`. |
| `x in <lo,hi\|` | `lo < x <= hi`. |
| `x in {a, b, c}` | `x` equals one of the values (list membership; compared like `==`, so text ignores case). |
| `x in temp.list` | membership in a variable that holds an array (also in a comma text). |

```gs2
if (player.level in |10,20|) { }          // 10 <= level <= 20
if (temp.dir in {0, 2}) { }               // vertical
if (temp.n in <0,10>) { }                 // 0 < n < 10
if (!(temp.rank in {"admin", "mod"})) { } // not in the list
```

`in` binds with `==`. `a in b == c` is `(a in b) == c`; write the parentheses. Do not use `not in`: it does not exist.

### 4.6 Ternary

`cond ? a : b` evaluates only the chosen branch and gives its value. A lone `=` as the middle part is an assignment, not a comparison. The condition is read by
number value (`""`, `0` false). Nest to the right.

### 4.7 Assignment

- `=` stores a value. Assigning an **array** copies it (`temp.b = temp.a` gives `b` its own copy) except when the right side is a temporary (a literal or call
  result), which is taken over without copying. Assigning an **object** stores a reference to the same object.
- An assignment is an expression with a value: `temp.a = temp.b = 0;` works (right-associative). In a condition, a lone `=` is read as `==`
  ([if](compiler-statements.md#31-if-elseif-else)).
- `f().x = 1;` is accepted by the compiler; its behaviour is unverified.
- `:=` is `=`. A comma after an assignment (`a = x, y;`) is **not** a list assignment in GS2: the statement is split into `a = x;` and `y;`, and every part must do something
  (an assignment, a call, `++` or `--`), so this exact text fails in the strict reading. Only the third, lenient reading accepts it as a GS1-style list assignment
  (unverified result). Write one statement per assignment.

## 5. Member access, indexing and calls

- `obj.member` reads a member; `obj.(expr)` takes the name from an expression: `this.("slot" @ temp.i)`. The `this.(@name)` spelling used in
  [Advanced GS2 features](advanced-features.md) is the same form, with `@` as the text cast.
- `a[i]` indexes an array or a comma text. A second index `a[i][j]` reads an array inside an array. `a[i, j]` (two arguments) is accepted by the compiler
  (unverified meaning; do not use).
- `obj.func(args)` calls a function of `obj` (see [functions: call forms](compiler-functions.md#4-call-forms)); the method names the compiler takes over are in
  [builtins](compiler-builtins.md#3-methods-the-compiler-takes-over).
- `a::b(args)` and `a::b` are one identifier with a scope segment (class-scoped name).
- Prefix scopes (`this.`, `temp.`, `thiso.`, `player.`, `playero.`, `level.`, `params`) are treated as named objects. A bare name is looked up in the order described in
  [statements: variable scope](compiler-statements.md#5-variable-scope).

## 6. Array and object literals

- `{a, b, c}` builds an array. The elements are evaluated **from the last to the first**, so `{f(), g()}` calls `g` before `f`. A trailing comma is allowed:
  `{1, 2, }`.
- `{}` is the empty array. The compiler accepts it everywhere an expression is allowed; some servers reject `return {};`. When in doubt assign it to a variable first, or use `setarray(temp.a, 0)`.
- Nested literals are arrays of arrays: `{{1, 2}, {3, 4}}`.
- `new[n]` (no type name) builds an array of `n` elements; `new[n][m]` a two-dimensional one. Each size is limited to 0 to 10000 at run time (also for `setarray`).
- There is no object literal such as `{a: 1}`. Create an object with `new TStaticVar()` and set members.

```gs2
temp.grid = new[3][3];         // array of 3 arrays of 3
temp.grid[1][2] = 9;
temp.names = {"Ann", "Bob", };
```

## 7. `new` as an expression

`new TStaticVar()`, `new GuiTextCtrl("Name")`, `new (temp.type)("Name")`:

- Exactly **one** argument: the object is created and the argument is its name.
- No argument, or two or more: the arguments are dropped and the object gets the name `unknown_object` (in expression form).
- The class is the identifier after `new`, or the text of the expression in parentheses `new (expr)(...)`.
- A type that was named in an `import` line is rewritten into `join` plus a call of the type's constructor function ([import](compiler-statements.md#43-import)).
- The `new T(...) { ... }` form with a block is a **statement** only ([statements](compiler-statements.md#38-new-as-a-statement)).

## 8. Function expressions (lambdas)

`function(args) body` as an expression gives a function object; `body` is a statement (usually a block):

```gs2
temp.add = function(a, b) { return a + b; };
temp.r = temp.add(2, 3);      // calling through a variable: unverified live; see functions page
```

- Each lambda is compiled as a function named `function_100_N` of the script and evaluates to a reference to it.
- A lambda called on the spot, `(function(x) { return x; })(5)`, is an Alpaxis extension; other servers reject it. Split it into two statements.
- Registers (cached variables) are not used inside lambdas in GS2.

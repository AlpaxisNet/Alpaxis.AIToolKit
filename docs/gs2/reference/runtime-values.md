# Runtime semantics: values, conversions and arrays

How the Alpaxis NPC-Server (the server-side GS2 engine) stores and converts values while a script runs. This page is the exact
behaviour behind `==`, `if (x)`, `@`, `int()`, array indexing and copy-versus-reference. It is part of the
[runtime semantics](runtime-semantics.md) set.

The word **unverified** marks a rule that has not been confirmed.

Contents: [1. Value types](#1-value-types) | [2. Text to number](#2-text-to-number) | [3. Number to text](#3-number-to-text) |
[4. Arithmetic](#4-arithmetic) | [5. int() and random()](#5-int-and-random) | [6. Truthiness](#6-truthiness) |
[7. Equality and comparison](#7-equality-and-comparison) | [8. Strings](#8-string-operations) | [9. Arrays](#9-arrays) |
[10. Comma-list text](#10-text-that-reads-as-a-list) | [11. Copy or reference](#11-copy-or-reference) |
[12. Names and members](#12-names-members-and-dotted-variables)

## 1. Value types

A running script handles six kinds of value.

| Kind | Held as | Notes |
| --- | --- | --- |
| number | 64-bit float | There is no separate integer type. `true` compiles to `1` and `false` to `0`. |
| text | bytes, Windows-1252 | One byte per character. A character above U+00FF in the source is compiled as `?`. |
| array | ordered list of values | Elements may be numbers, texts, arrays or objects. |
| object | a variable with members | NPCs, players, levels, `TStaticVar`, a plain `new` object, a sub-variable such as `this.a`. |
| null | an explicit null entry | `null` equals `0`, `""` and another null. |
| not found | a name that does not exist | Reads as `0` in numbers and `""` in text. |

There is no boolean type at run time: a comparison gives `1` or `0`.

> **Trap:** a stored `0` and a stored `""` are both "empty" to `clearemptyvars()` (it removes them), while an empty array stays.
> A name that was never set reads as `0` in a number and `""` in text.

## 2. Text to number

Every arithmetic or numeric comparison converts text to a number with the client's rule:

| Text | Number |
| --- | --- |
| `""` (empty) | `0` |
| `"true"` | `1` |
| `"false"` | `0` |
| `"0x1F"`, `"0X1f"` | hexadecimal, read as an unsigned 32-bit value (`31`). Too long a value gives `4294967295`. |
| `"12"`, `"-3.5"`, `"1e3"` | the decimal value. Leading white space is skipped. |
| `"5a"`, `"12 apples"` | `5`, `12`: the longest leading number is read and the rest is ignored. |
| `"abc"`, `"a5"` | `-1` (the text does not start with a number) |
| a name that does not exist | `0` |

> **Trap:** text that does not start with a number is `-1`, not `0`. In a condition `-1` is true, so `if ("abc")` is **true** and
> `if (this.name)` is true for any non-numeric name. Test emptiness with `this.name != ""` or `this.name.length() > 0`, never with
> a bare `if (this.name)`.

`"true"` and `"false"` are matched exactly (lower case, the whole text).

## 3. Number to text

When a number becomes text (`@`, `echo`, string functions, a variable written to a file or flag, `tostring`-like casts) the engine
uses the client's number format:

- At most 9 decimals, trailing zeros removed. `0.5` prints `0.5`, `3` prints `3`, `1.25` prints `1.25`.
- The magnitude is capped at `2147483647`: a larger value, and infinity, print `2147483647`.
- A value of nine decimals that ends in `999` is rounded up (`0.999999999` prints `1`).
- A value below `0.0001` in magnitude prints `0`. A literal below `0.0001` written in the source already arrives as `0`.
- `-0` prints `0`. A NaN prints `0.-000000000` (it should not occur; arithmetic turns NaN into `0`, see below).
- A bare number in a variable file or flag uses the same text, so a stored `0.00001` is `0`.

> **Trap:** a number is never printed in exponent form, and never beyond 9 decimals. `1000000 * 5000` prints `2147483647`, not
> `5000000000`. If a counter can pass two billion, keep it as two numbers or as text you build yourself.

Booleans written to a file or a flag become `1` and `0`. An array becomes the quoted comma text described in
[section 10](#10-text-that-reads-as-a-list). An object becomes its name.

## 4. Arithmetic

- `/` by `0` gives `0`, not an error and not infinity. `%` by `0` gives `0`.
- `%` is a **floored** modulo: the result takes the sign of the divisor. `-1 % 3` is `2`.
- Any NaN result becomes `0`. Infinity is capped as in section 3 when printed.
- `^` is the power operator. `x ^ 2` is the square, `x ^ 0.5` the square root, `x ^ 0` is `1`, `0 ^ y` is `0` (also `0 ^ 0`), a
  negative exponent gives `1 / x ^ (-y)`. A negative base works only for a whole exponent; otherwise the result is `0`.
- Bitwise `&`, `|`, `xor` and the shifts `<<`, `>>` first convert both operands to an integer; the shift count is masked with
  `& 31`.
- `+` on two texts is not concatenation. It converts both to numbers and adds them. Use `@` to join text.
- `@` joins text. A number is converted as in section 3. For the operator precedence table see the
  [compiler expressions page](compiler-expressions.md).
- `a @ " " @ b` is the normal way to join with a space. `SPC`, `NL` and `TAB` are the compiler constants for a space, a line feed
  and a tab ([compiler reference](compiler-reference.md)).

> **Trap:** `"3" + "4"` is `7`, not `"34"`.

## 5. int() and random()

`int(x)` is the one sanctioned way to round on Alpaxis. **Do not use `floor`, `ceil`, `round`, `Math.floor`, `Math.ceil` or
`Math.round`:** on Alpaxis they return `0` and no script error is printed.

`int(x)`:

1. adds `0.0001` to `x`;
2. truncates toward zero;
3. if the adjusted value was negative and not whole, subtracts `1`.

So it floors negative values and forgives tiny float error:

| Expression | Result |
| --- | --- |
| `int(3.7)` | `3` |
| `int(2.99995)` | `3` (the nudge) |
| `int(-0.5)` | `-1` |
| `int(-1.5)` | `-2` |
| `int("7.9")` | `7` (text is converted first) |

To round to the nearest whole number use `int(x + 0.5)` (for values that are never negative). To round up use `int(x + 0.9999)`
for non-negative `x`; when `x` can be negative, shift first, as `basics/math.md` shows: `int(x + 1000) - 1000`.

`random(a, b)` returns a **float**, not an integer:

- equal bounds give `a`; reversed bounds are swapped;
- a whole upper bound loses `0.0001`, so `int(random(0, 10))` is `0` to `9` and never `10`;
- every value from `start` up to, but not including, `end` is equally likely.

For a die use `1 + int(random(0, 6))`. `random(1, 6)` is a float between 1 and just under 6.

## 6. Truthiness

A condition (`if`, `while`, `for`, `?:`, `&&`, `||`, `!`) is true when the value converted to a number (section 2) is not `0`.

| Value | In a condition |
| --- | --- |
| `0`, `""`, `"0"`, `"false"`, `null`, a name never set | false |
| `1`, `-4`, `0.5`, `"true"`, `"1"` | true |
| `"abc"`, `"hello"` (any text that does not start with a number) | **true** (it reads as `-1`) |
| `"5a"` | true (`5`) |
| `"0abc"` | false (`0`) |
| an empty array | its text is empty: false (unverified for every operator) |
| an object | converts as `0` unless it carries a number: false (unverified in a condition) |

> **Trap:** testing an object with `if (obj)` is not a reliable "is it set" (unverified in the engine). Test a member you know the
> object has, or compare `objecttype()` or the object's name.

`&&` and `||` short-circuit and give `1` or `0` (not one of the operands).

## 7. Equality and comparison

- Text against text compares **without case**: `"Abc" == "abc"` is true. (Ordering `<`, `>` on text uses the same
  case-insensitive ordinal comparison.)
- Number against number, or text against number, compares numerically with a tolerance of `0.0001`: `0.00005 == 0` is true, and
  `"abc" == -1` is true (text that is not a number reads as `-1`), `"abc" == 0` is false, `"" == 0` is true.
- `null` equals `null`, `""`, `0` and also the texts `"0"` and `"0.0"`: with `x = "0"`, `x == NULL` and `x == 0` are true, `x == ""` is false,
  and `!x` is true. To tell a stored `"0"` from a value never set, compare with `""`.
- Two arrays compare element by element (numeric tolerance; text elements compare case-sensitively).
- A comma-list text (section 10) compares as its text.
- Comparing two values that cannot be ordered (object against array) gives "not smaller, not larger".
- `in` uses the same `0.0001` tolerance; `in range` modes use plus or minus `0.0001`.

> **Trap:** `if (this.mode == "Edit")` is also true for `"edit"` and `"EDIT"`. Equality is case-insensitive, but member names
> and variable names are **not** (section 12).

## 8. String operations

| Operation | Behaviour on the server |
| --- | --- |
| `a @ b` | plain concatenation. |
| `strpos(text, sub)` | ordinal (exact-case) search; `-1` when not found. |
| `starts` / `ends` | case-insensitive, current culture. |
| `substring(s, start, length)` | `start < 0` becomes `0`; a negative or too long `length` means "to the end". Never errors. |
| `charat(s, i)` | out of range gives `""`. |
| `trim(s)` | removes white space at both ends. |
| `char(n)` | the character with code `int(n)`. |
| `tokenize(s, delimiters)` | splits like the client's string lists: quoted items may hold delimiters, items are trimmed, repeated delimiters give no empty items (except after a line feed, colon or comma). |
| `_(text)` | returns its text (no translation on the server). |

The full list of text functions is in [Server globals: math, strings, arrays](server-globals-math-strings.md).

## 9. Arrays

An array is an ordered list. A value that holds an array also keeps its elements apart from its members (`temp.t.entity = "wolf"`
works on an array variable; a fresh array literal assigned to it drops those members).

### Reading

| Read | Result |
| --- | --- |
| `a[i]` in range | the element |
| `a[i]` out of range, or negative | `""` if the array holds at least one text element (found scanning in order, before a nested array), else `0`. No error. |
| `a[0]` on a non-array | the value itself; any other index gives `0` |
| `a.size()` | the length; `0` for a non-array |
| `for (e : a)` over a non-array, a number or an empty value | the loop does nothing; no array is created |

### Writing

- A write to a negative index is **ignored**.
- A write past the end **grows** the array and fills the gap with `0`. No upper cap is known on
  such a write, so `a[1000000] = 1` allocates a million cells (cap unverified).
- `a[x][y] = v` and `a[x,y] = v` create both levels as needed.
- Storing into an element that holds an object member keeps the member (`temp.a[0].sortvalue = 5`; used by `sortbyvalue`).

### Methods

| Call | Behaviour |
| --- | --- |
| `a.add(v)` | append. On a variable that holds one text or number it makes an array of just the new element (a comma-list keeps its items). |
| `a.addarray(b)`, `a.insertarray(i, b)` | append or insert all elements of `b`. A variable that was never set, or is empty, becomes an array; one that holds another value is left as it is. |
| `a.insert(i, v)` | insert; an index out of range appends. |
| `a.delete(i)` | remove position `i`; out of range does nothing. |
| `a.remove(v)` | remove the first element equal to `v`. |
| `a.replace(i, v)` | replace; an index out of range appends. |
| `a.clear()` | empty it. |
| `a.subarray(start, length)` | clamps both; a length below `0` means "to the end". |
| `a.size()` | length. |

`add`, `insert`, `delete`, `remove`, `replace` and `clear` return nothing useful: do not use their result.

More array helpers (`sort`, `sortbyvalue`, `reverse`, `index`, `join`, `tokenize`) are listed in
[Server globals: math, strings, arrays](server-globals-math-strings.md).

```gs2
function onCreated() {
  temp.a = {};
  temp.a[2] = "x";          // grows to 3 cells: 0, 0, "x"
  echo(temp.a.size());      // 3
  echo(temp.a[9]);          // "" (the array holds a text, so an out of range read gives "")
  temp.a[-1] = "no";        // ignored
}
```

## 10. Text that reads as a list

A text that is a **quoted comma list** becomes an array the first time it is used as an array. `this.x = "a,b,c"`
followed by `this.x[2]` gives `"c"`. A text such as `"hello, world"` (unquoted, with a space) is not a list.

Going the other way, an array turned into text (`@`, written to a flag or file) is its items joined by commas, each quoted where it
needs it, with one extra comma after a single item (`"a",`). A plain `{"a b"} @ ""` in a script joins the item texts with commas without
quotes. Keep arrays in flags in mind: they are saved as quoted comma text and read back as arrays when they look like lists.

## 11. Copy or reference

The engine copies on store and links on pass, which differs from many languages.

| Operation | Result |
| --- | --- |
| `temp.b = temp.a` (array) | **copy**, with the elements' members. |
| `x.add(arr)`, `x.insert(i, arr)`, `x.replace(i, arr)` | the array is **copied** in. |
| array literal `{...}`, `subarray`, `tokenize`, a function's fresh result | taken over without a copy (they are temporaries). |
| object (`this.o = other`, an NPC, a player, a `TStaticVar`) | always a **reference**. |
| `f(temp.a)` to a function **in the same script** (or a joined class) | the array is linked: `x.add()` and `x[0] = ..` inside change the caller's array; `x = 7` inside does not. |
| `other.f(temp.a)` to **another object's** function | array arguments and the array result are **copied**. |
| `return this.arr` | returns the variable itself (a link). |
| `for (temp.e : a)` over text/number elements | a copy. Over array/object elements: a reference link. |

> **Trap:** a function that sorts or clears an array argument changes the caller's array when it lives in the same script, but not
> when you call it through another NPC or weapon. Return the array and assign it back when you cross objects.

Behaviour to know: arrays compare element-wise; the text of an
array of arrays; `link()` shares; a missing member returned straight from a function is `""`.

## 12. Names, members and dotted variables

- **Variable, member, `temp` and global-object names are case-sensitive.** `this.staffAccount` and `this.staffaccount` are two
  different variables. **Function names, event names, built-in properties and `getarraymember` are case-insensitive.** Class names (for
  `join`) and object creators (`new TStaticVar`) are exact.
- Reserved head names are exact: `this`, `thiso`, `temp`, `params`, `player`, `playero`, `level`, `client`, `clientr`, `server`,
  `serverr`, `join`, `leave`.
- A member chain creates the missing middle: `this.a.b.c = 1` makes `this.a` and `this.a.b` as objects. `x.(@name) = v` does
  the same as `x.name = v`.
- A variable that holds a text or a number can **also** have members: after `this.node = true; this.node.x = 5;` both `this.node` and
  `this.node.x` read back. The same goes for flags (`clientr.node` and `clientr.node.x`).
- Reading a member that does not exist is silent and gives `""` when read in place, `0` when stored. No message is
  written, so check the spelling when a value seems to be missing.
- `name` is reserved: it is the **read-only member** of objects (`this.name`, `npc.name`, `level.name`), never a variable you can create
  (`temp.name = ...`, `this.name = ...`, a parameter `name`). See [Variables](../basics/variables.md#the-reserved-name-name).
- A dynamic member name is `this.(name)` or `this.("score_" @ id)`. A JSON key called `name` becomes the member `xmlname`.
- A name may carry numeric segments (`this.slot.632`).
- `getvarnames()` returns names sorted without case; `getstringkeys(prefix)` matches an exact prefix.

```gs2
function onCreated() {
  this.Score = 5;
  echo(this.score);           // "" : case differs, a different variable
  this.stats.hp = 10;         // this.stats is created as an object
  this.("slot" @ 3) = "x";    // this.slot3
}
```

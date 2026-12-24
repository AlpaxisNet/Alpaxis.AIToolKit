# Compiler reference: builtins and rewrites

Part of the [GS2 compiler reference](compiler-reference.md). This page lists every call the compiler handles itself, every method name it takes over, and
the old functions, commands and message codes it rewrites. Calls that are not listed here are ordinary calls resolved at run time; for those see the
[Functions reference](functions-reference.md).

## 1. How a builtin is recognized

- Names are matched **case-sensitively** at compile time (`min` is a builtin, `Min` is not).
- A function **declared in the same script** with the same name wins: the call is an ordinary call. (This applies to the compiler's specialized builtins and to the old-function
  rewrites of [section 4](#4-old-functions-rewritten-in-gs2).)
- A builtin is recognized only when written as a call with parentheses, and for `int`, `float` and `_` only directly before `(`.
- The compiler never checks argument counts for these: too few arguments leave the stack short (the engine then uses `0` or empty text), too many leave stray values. Pass exactly what is listed.
- Numeric builtins convert every non-literal argument to a number first, so `abs("5")` is `5` and `abs("x")` is `1` (the text value `-1`).

## 2. Builtin calls the compiler compiles itself

### 2.1 Casts

| Written | Compiled to | Result |
| --- | --- | --- |
| `int(x)` | number conversion, then the integer part | See [`int`](#22-numeric-builtins). |
| `float(x)` | number conversion only | The number value of `x` (`float("3.5")` is `3.5`). |
| `_("text")` | text conversion, then translation | The translated text for the player's language (the text itself when there is no translation). On the server always the text itself. See [translations](translations.md). |
| `@x` (prefix) | text conversion | `x` as text. |

### 2.2 Numeric builtins

Arguments are written in order and converted to numbers. All return a number unless noted.

| Call | Meaning and quirks |
| --- | --- |
| `int(x)` | Integer part computed as **`floor(x + 0.0001)`**: `int(3.7)` is `3`, `int(3.99995)` is `4`, and `int(-3.7)` is **`-4`** (it floors negatives). To truncate toward zero: `x < 0 ? -int(-x) : int(x)`. This is the project's replacement for `floor`, `ceil` and `round`, which return `0` on Alpaxis. |
| `abs(x)` | Absolute value. |
| `min(a, b)`, `max(a, b)` | The smaller or larger by the `==` ordering (a text argument is allowed and compared like text); on a tie the **first** argument is returned. The returned value keeps its type. |
| `random(a, b)` | A **float** between `a` and `b` (not an integer). If both are equal, that value. When the larger bound is a whole number it is **never reached** (`random(1, 10)` is in `[1, 10)`); the bounds may be given in either order. For a whole number use `int(random(1, 11))` for 1 to 10 (a result of `random(1, 11)` is below 11, so `int` gives 1 to 10). |
| `sin(x)`, `cos(x)` | Radians. A result smaller than `0.000001` in magnitude is `0`. |
| `arctan(x)` | Radians (single argument). Same rounding to `0`. |
| `exp(x)` | `e` to the power `x`. |
| `log(base, value)` | **First argument is the base**: `log(10, 1000)` is `3`. Base `10` uses log10; base `> 0` uses `ln(value) / ln(base)`; base `<= 0` gives `0`. A result that is not a number is `0`. `log(x)` with one argument is not valid. |
| `pow(a, b)` | **Not a compiler builtin in GS2**: it is a plain runtime function call. Use `a ^ b`. (In a script read as GS1, `pow` exists.) |
| `getangle(dx, dy)` | Angle in radians from the origin to the point, in `[0, 2*pi)`, with **y pointing down** (`getangle(1, 0)` is `0`, `getangle(0, -1)` is `pi/2`, `getangle(0, 1)` is `3*pi/2`). |
| `getdir(dx, dy)` | Direction `0` up, `1` left, `2` down, `3` right, taken from the larger component (`abs(dx) > abs(dy)` chooses left or right; a tie chooses up or down). |
| `vecx(dir)`, `vecy(dir)` | Unit vector of a direction (`dir % 4`): `vecx` is `-1` for 1 (left), `1` for 3 (right), else `0`; `vecy` is `-1` for 0 (up), `1` for 2 (down), else `0`. |
| `char(n)` | One character with code `int(n)`, as text. Codes above 255 are unverified; text is Latin-1. |

There is **no** compiler builtin for `floor`, `ceil`, `round` or `Math.*`. On Alpaxis `floor`, `ceil`, `round` and `Math.floor`, `Math.ceil`, `Math.round` return `0` silently:
do not use them ([Math](../basics/math.md#rounding-and-absolute-value)).

```gs2
temp.n   = int(random(1, 7));          // 1 to 6
temp.h   = int(temp.hp / 10);          // whole tens (positive values)
temp.d   = int(-3.7);                  // -4, not -3
temp.lg  = log(10, 1000);              // 3
temp.dir = getdir(player.x - this.x, player.y - this.y);
```

### 2.3 Array and text builtins

| Call | Meaning |
| --- | --- |
| `arraylen(x)` | Number of elements of the array (or comma text) `x`. Same as `x.size()`. |
| `sarraylen("name")` | In GS2 the argument is a **text** that **names a variable**: `sarraylen("this.list")` is the size of `this.list`. For a value use `arraylen(x)`. (In old GS1 text the name is written bare.) |
| `setarray(x, n)` | Resizes the array `x` to `n` elements: cuts the end or pads with empty elements. `n` is limited to 0 to 10000. **No return value.** Does nothing for a non-array. |
| `makevar("name")` | A reference to the variable whose name is the text (`makevar("this.hp")`). Several arguments are joined into one name (each converted to text, last pushed first). Use `this.("hp")` or `(@ "this.hp")` forms when that is clearer. |
| `format(fmt, a, b, ...)` | `printf`-style text. The first argument is the format; the others fill the placeholders. Placeholders: `%d %i %u %o %x %X %c %s %f %e %E %g %G %%` with the usual flags (`-`, `+`, space, `0`, `#`, `'`), width, `.precision` and an optional position `%2$s`. Result is text. |
| `waitfor(obj, event[, timeout])` | Suspends this script until `obj` signals `event`, or the timeout (seconds) passes. Without a timeout **60 seconds** is used. The first two arguments are converted to text. Returns `1` when the event came and `0` on timeout. If the event already happened (for example an SQL request that finished) it returns at once. The event name is compared ignoring case and ignoring a leading `on`. |
| `sleep(seconds)` | Suspends **only the calling script** for the time. A time that is `0`, negative or not a number does not wait. **No return value.** Resets the loop counters. |

`sleep` and `waitfor` can only be used in scripts and functions the engine may suspend (event functions and timeouts). A suspended script does not block others.

## 3. Methods the compiler takes over

A call `receiver.name(args)` with one of these names is handled **by the compiler itself**, whatever `receiver` is. If your own class defines a function with one of these names
and you call it as `obj.name()`, the built-in runs instead and your function is never called. Name your functions differently (`addItem`, not `add`).

| Method | Meaning |
| --- | --- |
| `x.size()` | Element count of an array (or of a text that holds a comma list). Use `.length()` for the length of a text. |
| `x.type()` | The type of `x` (the exact values it returns are unverified). |
| `x.indices()`, `x.indices(v)` | Index list of `x`; with an argument, the indices where `v` occurs (the exact results are unverified). |
| `x.link()` | Links an array to a variable name; advanced. |
| `x.index(v)` | Index of value `v` in the array, or the position of text `v` in text (`-1` if missing). |
| `s.length()` | Length of text `s`. A string literal is folded at compile time to its Latin-1 byte count. |
| `s.substring(start)`, `s.substring(start, len)` | Part of the text; one argument runs to the end. `start` and `len` are clamped: a negative start is `0`, a start beyond the end gives `""`, a length that is too long or negative gives the rest. |
| `s.pos(t)` | Position of `t` in `s`, **case-sensitive**, `-1` if absent. |
| `s.charat(i)` | The character at `i`, or `""` when out of range. |
| `s.starts(t)`, `s.ends(t)` | Whether `s` starts or ends with `t`; **ignores case**. Returns `1` or `0`. |
| `s.trim()` | Text without leading and trailing white space. |
| `s.tokenize()`, `s.tokenize(delims)` | Array of the pieces of `s` split at any character of `delims` (default `" ,"`, a space and a comma). |
| `s.positions(t)` | Array of the positions of `t` in `s`. |
| `a.subarray(start)`, `a.subarray(start, len)` | A new array from part of `a`. |
| `a.add(v)` | Appends `v`. **No return value.** |
| `a.insert(index, v)` | Inserts `v` before `index`. **No return value.** |
| `a.delete(index)` | Removes the element at `index`; an index out of range is ignored. **No return value.** |
| `a.remove(v)` | Removes the first element equal to `v`. **No return value.** |
| `a.replace(index, v)` | Sets the element at `index`; an index beyond the end **appends**. **No return value.** |
| `a.clear()` | Empties the array. **No return value.** |
| `s.lower()`, `s.upper()` | Compiled as a call of `lowercase` / `uppercase` on `s`; text in lower or upper case. |

Notes:

- Elements added to an array are stored the way an assignment stores them (arrays and objects are copied or referenced as described in [by value and by reference](compiler-functions.md#3-by-value-and-by-reference)).
- `a.add(1, 2)` or other wrong argument counts are not checked.
- Reading `a[i]` beyond the end gives `0` (or `""` if the array holds text); writing `a[i] = v` beyond the end grows the array.
- The [Advanced GS2 features](advanced-features.md) page names `insert`, `delete` and `remove` as the clashing names; the real list is the one above.

```gs2
temp.list = {"a", "b", "c"};
temp.list.add("d");                       // a, b, c, d
temp.list.delete(0);                      // b, c, d
temp.parts = "x=1;y=2".tokenize(";=");    // x, 1, y, 2
echo(temp.list.size() @ " " @ "Hello".substring(1, 3));   // 3 ell
```

## 4. Old functions rewritten in GS2

When GS2 code calls one of these old function names (and the script has no function of that name), the compiler replaces the call. The **arguments of the old function are read as old-style
text** (a bare word is a string; message codes work), and the argument count must be right or the call is left as an ordinary call.

| Old call | Becomes |
| --- | --- |
| `imgwidth(file)`, `imgheight(file)` | `getimgwidth("file")`, `getimgheight("file")` (the argument text is taken from the source as written) |
| `keycode(name)` | `getkeycode("name")` |
| `strtofloat(text)` | `float(text)` |
| `lindexof(text, list)` | `list.index(text)` |
| `strlen(text)` | `text.length()` |
| `startswith(start, text)` | `text.starts(start)` |
| `indexof(part, text)` | `text.pos(part)` |
| `onmapx(x)`, `onmapy(y)` | `getmapx(...)`, `getmapy(...)` |
| `strcontains(text, part)` | `contains(...)` |
| `ascii(char)` | `getascii("char")` |

`hasweapon` is **not** rewritten. The full table of old functions known to GS1 reading (their arguments are old-style text there) is: `abs aindexof arctan arraylen ascii base64decode base64encode
cos exp findnearestplayer findnearestplayers getangle getareanpcs getdir getflagkeys getnearestplayer getnearestplayers getnpc getplayer getz hasright hasweapon imgheight imgwidth indexof int keycode keydown
keydown2 lindexof log max min onmapx onmapy onwall onwall2 onwater onwater2 passwordmatches playersays playersays2 random sarraylen screenx screeny sin startswith strcontains strequals
strlen strtofloat testbomb testcompu testexplo testhorse testitem testnpc testplayer testsign textheight textwidth tiletype vecx vecy worldx worldy`.
Their old prototype letters (`S` text, `R` number, `P` expression) decide how GS1 reads the arguments; GS2 code writes ordinary expressions.

## 5. GS1 commands the compiler rewrites

Only relevant when a script is read as GS1, or in the lenient third reading of a GS2 part ([pipeline](compiler-reference.md#12-gs1-or-gs2)). The compiler turns them into GS2-style
code first:

- `set flag;` and `unset flag;` become assignments of the flag variable.
- `setstring name,text;` stores text in a string variable; `addstring`, `deletestring`, `replacestring`, `insertstring`, `removestring` become `.add()`, `.delete()`, `.replace()`, `.insert()`,
  `.remove()` on a variable made with `makevar`; `tokenize text;` and `tokenize2 text, sep;` become `.tokenize()` into `tokens`.
- `setplayerprop #c,text;` and `setcharprop #c,text;` set the property named by the message code (for example `#c` is `player.chat`, `#n` is `player.nick`; `#7` becomes `setbow`).
- `setgif` and `setgifpart` become `setimg` and `setimgpart`.
- `if (playerenters)`-style tests of GS1 events at the top level mark the script as listening to that GS1 event, so the engine fires it for the script (events reference: [Events reference](events-reference.md)).

## 6. Old commands and bare words

The old language has about 280 commands that are written without parentheses (`setshape 1,32,32;`, `play hit.wav;`, `message text;`). GS2 code may use them as statements and the
compiler reads them with the old rules (a word is text, `#a` codes work, arguments are separated by commas). **Use the parenthesised functions in new code** ([Functions reference](functions-reference.md)).

What GS2 does with a bare word as a whole statement:

- `destroy;`, `hide;`, `show;`, `enableweapons;` are calls (the only four). Everything else written as a bare word (`x;`, `dontblock;`, `showcharacter;`) is **not** a call in the strict GS2 reading
  and does nothing.
- NPC-Server style commands (`kingdom...`, `mud...`) written bare are calls (only in the lenient reading).
- A name followed by arguments that is a known old command is a command call; a name followed by something else is parsed as an expression.

Old commands known to GS1 reading (name, then the argument letters: `S` text, `R` number, `V` variable, `L` list, `C` color, `D` direction, `I` index, `M` multi-word text, `K` key,
`X` property target, `B` block, `P` effect position, `Z` mixed; empty means no arguments):

```
addguildmember SSS; addstring VS; addtiledef SSR; addtiledef2 SSRR; addweapon S; attachplayertoobj RR; blockagain; blockagainlocal; callnpc RS;
callweapon RSS; canbecarried; canbepulled; canbepushed; cannotbecarried; cannotbepulled; cannotbepushed; cannotwarp; canwarp; canwarp2; carryobject L;
changeimgcolors RRRRR; changeimgmode RR; changeimgpart RRRRR; changeimgvis RR; changeimgzoom RR; copylevel SS; copystrings SS; deletelevel S; deletestring VR;
destroy; detachplayer; disabledefmovement; disablemap; disablepause; disableselectweapons; disableweapons; dontblock; dontblocklocal; drawaslight;
drawoverplayer; drawovertrees; drawunderplayer; enabledefmovement; enablefeatures R; enablemap; enablepause; enableselectweapons; enableweapons; explodebomb R;
followplayer; freezeplayer R; freezeplayer2; hide; hideimg R; hideimgs RR; hidelocal; hideplayer R; hidesword R; hitcompu RRRR; hitnpc RRRR; hitobjects RRR;
hitplayer RRRR; hurt R; insertstring VRS; join S; lay I; lay2 IRR; loadmap S; message S; move RRRR; noplayerkilling; noplayeronwall; openurl M; openurl2 MRR;
play S; play2 SRRR; playlooped S; putbomb RRR; putcomp BRR; putexplosion RRR; putexplosion2 RRRR; puthorse SRR; putleaps RRR; putnewcomp BRRMR; putnpc SSRR;
putnpc2 RRZ; putobject SRR; reducebombs R; reducedarts R; reducerupees R; reflectarrow R; removearrow R; removebomb R; removecompus; removeexplo R; removeguild S;
removeguildmember SSS; removehorse R; removeitem R; removestring VS; removetiledefs S; removeweapon S; replaceani MM; replacestring VRS; resetfocus; saveinfo SS;
savelog S; savelog2 MS; say R; say2 S; sendpm S; sendrpgmessage S; sendtonc S; sendtorc S; serverwarp S; set V; setani SS; setarray VR; setbackpal S; setbacktile R;
setbacktile2 RRRRR; setbeltcolor C; setbody S; setbow S; setcharani SS; setchargender S; setcharprop XS; setcoatcolor C; setcoloreffect RRRR; setcursor R;
setcursor2 S; seteffect RRP; seteffectmode R; setfocus RR; setgender S; setgif S; setgifpart SRRRR; sethead S; setimg S; setimgpart SRRRR; setletters S; setlevel S;
setlevel2 SRR; setmap SSRR; setminimap SSRR; setmusicvolume RR; setplayerdir D; setplayerprop XS; setplayerx R; setplayery R; setpm S; setshape RRR; setshape2 RRR;
setshield SR; setshoecolor C; setshootparams K; setskincolor C; setsleevecolor C; setspritesimage S; setstatusimage S; setstring VS; setsword SR; seturllevel M;
setx R; sety R; setz RRRRRRRR; setzoomeffect R; shoot RRRRRRSS; shootarrow D; shootball; shootfireball D; shootfireblast D; shootnuke D; show; showani RRRDS;
showani2 RRRRDS; showcharacter; showfile S; showimg RSRR; showimg2 RSRRR; showlocal; showpoly RR; showpoly2 RR; showstats R; showtext RRRSSS; showtext2 RRRRSSS;
sleep R; spyfire RR; stopmidi; stopsound S; take I; take2 R; takehorse R; takeplayercarry; takeplayerhorse; throwcarry; timereverywhere; timershow; toinventory S;
tokenize S; tokenize2 SS; toweapons M; triggeraction RRSK; unfreezeplayer; unset V; updateboard RRRR; updateboard2 RRRR; updateterrain; warpto SRR; wraptext RSS;
wraptext2 RRSS
```

Notes on that list:

- It is the table of known old commands. A command in it is accepted written bare as a GS2 statement; a made-up one (`dostuff 1;`) is a syntax error.
- `sleep`, `setarray`, `join`, `say2`, `play` and several others also exist as ordinary functions (the compiler handles `sleep(1)` and `setarray(...)` itself: [section 2.3](#23-array-and-text-builtins)).

## 7. Message codes

A `#` code is replaced by an expression (GS1-style text; also read inside GS2 code, see [lexical rules](compiler-expressions.md#15-message-codes)).

| Code | Becomes |
| --- | --- |
| `#a` | `player.account` |
| `#n` | `player.nick` |
| `#c` | `player.chat` |
| `#g` | `player.guild` |
| `#m` | `player.ani` |
| `#1`, `#2`, `#3` | `player.swordimg`, `player.shieldimg`, `player.headimg` |
| `#5`, `#6`, `#7`, `#8` | `player.horseimg`, `player.carrynpc`, `player.bowimg`, `player.bodyimg` |
| `#f` | `image` (this NPC's image) |
| `#D` | `downloadfile` |
| `#N` | `name`, or `npcs[i].name` when written with an index |
| `#F`, `#L` | `level.name` |
| `#w`, `#W` | the weapon's name / its image |
| `#s(x)` | `makevar(x)`: the variable named by the text `x` |
| `#K(c)` | `char(c)` |
| `#v(x)` | `float(x)` |
| `#p(i)` | `params[i]` |
| `#t(i)` | `tokens[i]` |
| `#I(var, i)` | element `i` of the variable named `var` |
| `#e(a, b, text)` | `substring` of `text` |
| `#T` | `trim` of the following text |
| `#P(n, i)`, `#P1` to `#P30` | NPC attribute `n` (of NPC `i`) |
| `#C0` to `#C4` | the NPC's colors |
| `#R`, `#U`, `#M` | NPC-Server codes, only in the lenient reading |

An index of `-1` in a code that takes an NPC means the NPC's own character. These codes exist to read old scripts; in new GS2 code write the properties directly.

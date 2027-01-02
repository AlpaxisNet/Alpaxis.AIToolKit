# Server globals: math, strings, arrays, encoding and crypto

Part of the [server globals reference](server-globals.md). This page covers the numeric built-ins (most of them handled by the compiler itself), the 3D vector, rotation, matrix and box helpers, text functions, list and array helpers, and the encoding and crypto functions. Read the legend and the argument conversion rules in [server-globals.md](server-globals.md#how-to-read-this-reference) first.

Where an older help text or another page of this documentation disagrees with how the server behaves, the behaviour wins and the difference is written in the row.

## Numbers

### Compiled math built-ins

These names are not looked up as functions at run time. The compiler handles the call itself. Because of that, a script function of the same name does not replace them inside the script that calls them.

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `sin(radians)` | number | Sine. Argument in radians. A result whose magnitude is below 1e-6 is returned as `0`. |
| `cos(radians)` | number | Cosine. Same rules as `sin`. |
| `arctan(x)` | number | Arc tangent of one number, in radians. Same 1e-6 clean-up. For an angle from two numbers use `getangle`. |
| `abs(x)` | number | Absolute value. |
| `int(x)` | number | Whole number. The engine computes the floor of `x + 0.0001`. So `int(3.7)` is `3`, `int(2.99999)` is `3` (the 0.0001 nudge), and a negative value with a fraction goes down: `int(-1.5)` is `-2`, not `-1`. This is the function to use where other languages use `floor`. |
| `exp(x)` | number | e to the power x. |
| `log(base, value)` | number | Logarithm. **The base is the first argument.** Base `10` gives log10. Any other base above 0 gives `ln(value) / ln(base)`. Base 0 or below gives `0`. A result that is NaN is returned as `0`. |
| `random(a, b)` | number | Random decimal in the range from `a` up to just below `b`. If `a` equals `b` it returns `a`. If `a > b` the two are swapped. The upper end is shaved by 0.0001, so `int(random(0, 10))` gives whole numbers 0 to 9 and never 10. |
| `min(a, b)` | value | The smaller one, compared with the engine's script comparison (works on numbers and on other values). |
| `max(a, b)` | value | The larger one. |
| `char(n)` | text | The character with code `int(n)`. |
| `getangle(x, y)` | number | Angle in radians of the vector `(x, y)`, normalised to 0 up to 2 pi. Computed with `atan(-y / x)`. When `x` is 0: `y > 0` gives `4.712389` (3 pi / 2), otherwise `pi / 2`. Adds pi when `x < 0`. So `getangle(1, 0)` is `0`, and a positive `y` (down on screen) gives an angle in the 3 pi / 2 direction. |
| `getdir(x, y)` | number | One of the four facing directions: `0` up, `1` left, `2` down, `3` right. If `abs(x) > abs(y)` it is `3` for `x >= 0` and `1` otherwise; else it is `2` for `y >= 0` and `0` otherwise. A tie therefore picks up or down. |
| `vecx(dir)` | number | X step of a direction: `dir % 4` of `1` gives `-1`, of `3` gives `1`, anything else `0`. |
| `vecy(dir)` | number | Y step: `0` gives `-1`, `2` gives `1`, anything else `0`. |
| `float(x)`, `_()` and cast forms | value | Casts handled by the compiler: `int(x)` and `float(x)` convert to a number; `_(text)` is the translation cast (see `_` below). |

### Engine math globals

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `tan(radians)` | number | Tangent (no 1e-6 clean-up). |
| `arcsin(x)` | number | Arc sine in radians. A value outside -1 to 1 gives `0`. |
| `arccos(x)` | number | Arc cosine in radians. A value outside -1 to 1 gives `0`. |
| `degtorad(deg)` | number | Degrees times pi / 180. Implemented as a member of the base variable type: a bare call is a call on `this`. |
| `radtodeg(rad)` | number | Radians times 180 / pi. Same note. |

### Operators and constants that do math

- `pi` is a compile-time constant (3.14159...). The compiler folds `pi` in constant expressions.
- `^` is the power operator: `x ^ 2` is `x * x`, `x ^ 0.5` is the square root, exponent `0` gives `1`, a negative exponent is `1 / (x ^ -e)`, base `0` gives `0`, a negative base works only for a whole exponent, and a NaN result is `0`.
- `%` is a floored modulo. A modulo by `0` gives `0` (no error).
- There is no `sqrt` function. Use `x ^ 0.5`.
- `pow(x, y)` exists in GS1 only. In GS2 it is not compiled and not registered; use `^`.
- There is no `floor`, `ceil` or `round` global. If you write one, the call returns `0` without any script error on Alpaxis, so do not use them (nor `Math.floor`, `Math.ceil`, `Math.round`). Use `int()` (see the `int` row above for its negative-number behaviour).

```gs2
// whole number from 0 to 9
temp.n = int(random(0, 10));
// square root
temp.r = temp.value ^ 0.5;
// log base 2 of 8 (base first!)
temp.l = log(2, 8);
```

## 3D math helpers

All of them take and return **text**, not arrays.

- A vector is the text `"x,y,z"`.
- A rotation is the text `"x,y,z,degrees"` (an axis and an angle in degrees).
- A matrix is the text `"x,y,z,axisX,axisY,axisZ,degrees"` (a position plus a rotation).
- A box is the text `"minx,miny,minz,maxx,maxy,maxz"`.
- Numbers in the input are split on spaces and commas. A part that does not read as a number counts as `-1`.
- In a result, a coordinate whose magnitude is below 0.0001 is written `0`. Floating point rounding applies.

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `vectoradd(a, b)` | vector text | Component sum. |
| `vectorsub(a, b)` | vector text | `a - b`. |
| `vectorscale(v, factor)` | vector text | Every component times the number `factor`. |
| `vectornormalize(v)` | vector text | Unit vector. Behaviour for a zero vector is not verified. |
| `vectordot(a, b)` | number | Dot product. |
| `vectorcross(a, b)` | vector text | Cross product. |
| `vectordist(a, b)` | number | Distance between two points. |
| `vectorlen(v)` | number | Length. |
| `vectororthobasis(quaternion)` | 9 numbers | The three axes of the quaternion text `"x,y,z,w"`. |
| `rotationadd(a, b)` | rotation text | The rotation `b` followed by `a`. |
| `rotationsub(a, b)` | rotation text | The rotation `a` followed by the opposite of `b`. |
| `rotationaddeuler(rotation, angles)` | rotation text | The rotation followed by the rotation of the Euler angles `"x,y,z"` (one text, radians). |
| `rotationtoeuler(rotation)` | vector text | Euler angles in radians. |
| `rotationfromeuler(angles)` | rotation text | Rotation (axis and degrees) of the Euler angles text `"x,y,z"`. |
| `matrixcreate(position, rotation)` | matrix text | Matrix of a position `"x,y,z"` and a rotation `"x,y,z,degrees"`. |
| `matrixcreatefromeuler(angles)` | matrix text | Matrix of the rotation of the Euler angles, with no position. |
| `matrixmultiply(a, b)` | matrix text | Multiply two matrices. |
| `matrixmulvector(m, v)` | vector text | Transform a direction (rotation only). |
| `matrixmulpoint(m, p)` | vector text | Transform a point (rotation and position). |
| `getboxcenter(box)` | vector text | Centre of the box. |
| `boxscale(box, scale)` | box text | Both corners multiplied by the scale **vector** `"x,y,z"`. |
| `boxcontainsvector(box, v)` | bool | Whether the point is inside. |
| `boxcontains(a, b)` | bool | Whether box `a` contains box `b`. |
| `boxoverlaps(a, b)` | bool | Whether the boxes overlap or touch. |
| `boxintersect(a, b)` | box text | Despite the name, the code returns the **union** (the box that holds both). |

## Text

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `strcmp(a, b)` | number | Compares two texts ignoring ASCII case. Returns the difference of the first differing characters (0 when equal). |
| `strequals(a, b)` | bool | Equal ignoring ASCII case, after trimming space characters at both ends of both texts. |
| `contains(source, word)` | bool | Whole-word search, ignoring case. A word is delimited by the engine's delimiter set. An empty `word` gives false. |
| `strpos(text, sub)` | number | Index of the first `sub`, or `-1`. An empty `sub` gives `0`. |
| `lowercase(text)` | text | Lower case (invariant culture). |
| `uppercase(text)` | text | Upper case (invariant culture). |
| `getascii(text)` | number | Code of the first byte, `0` for an empty text. |
| `isstringutf8(text)` | bool | True only if the text has at least one multi-byte sequence and none is malformed. Plain ASCII gives false. |
| `convertlatintoutf8(text)` | text | Converts Latin-1 bytes to UTF-8. |
| `convertutf8tolatin(text)` | text | Converts UTF-8 to Latin-1. Typographic quotes are mapped to plain ones; a zero byte ends the text. |
| `randomstring(list)` | text | **Picks one random entry** from a comma-separated list or an array. Only the first argument is read; the split respects quotes. It does **not** build a random string of a given length (older pages in this documentation say so; they are wrong for Alpaxis). |
| `n_(text)` / `N_(text)` | text | Identity: returns the text unchanged (marker for translation tools). |
| `_(text)` | text | Translation cast. The server has no translations, so it returns the text. The client translates: [translations](translations.md). |
| `format(fmt, ...)` | text | printf-style formatting, see below. |
| `format2(fmt, array)` | text | Like `format`, but the values come from one array. A list-text (comma list, for example the value inside a trigger parameter) is accepted instead of a real array. |
| `printf(fmt, ...)` | none | Same as `echo(format(fmt, ...))`. |

`format` understands `%[n$][flags][width][.precision][h|l]type`. Flags: `#`, `-`, `+`, space. Types: `d i o x X u c s f e E g G p n` and `%%`. The default precision is 6 except for `s`, `c`, `x` and `o`. A missing parameter formats as null (empty).

### Regular expressions

`regextest`, `regexpos`, `regexmatch`, `regexmatchall`, `regexreplace`, `regexsplit` and `regexescape` work the same on the server and, from client 7.026, on the client. Table, flags and examples: [strings](../basics/strings.md#regular-expressions).

### Escaping and file-name helpers

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `escapestring(text)` | text | Prepares text to sit inside double quotes in script source. Puts a backslash before `"` and `\`. A single quote `'` is **doubled** to `''` (older help text says a backslash; the code doubles it). Bytes below 0x1E are dropped. It is not an SQL-safe escape for `"` strings; for SQL use `escapestring2`. |
| `escapestringkeepnewline(text)` | text | Same as `escapestring` but keeps new lines. |
| `escapestring2(text)` | text | For an SQLite query (the SQL one): `'` becomes `''`, bytes below 0x1E are dropped, `"` and `\` are kept as they are. |
| `string.escape()` | text | The member form of the escape (on a text value). |
| `escapefilename(text)` | text | Keeps `_` and letters and digits; any other character becomes `%` followed by its 3-digit decimal code. |
| `removeescapesfromfilename(text)` | text | Reverses `escapefilename`. |
| `urlencode(text)` | text | Space becomes `+`; letters, digits, `.`, `-`, `*`, `_` stay; everything else becomes `%XX` in upper-case hex. |
| `urldecode(text)` | text | `+` becomes space and `%XX` is decoded. A `%` near the end of the text is copied as it is; a non-hex pair counts as 0. |
| `extractfilename(path)` | text | Part after the last `/` or `\`, trimmed of spaces and 0xA0. |
| `extractfilepath(path)` | text | Part up to and including the last slash. |
| `extractfilebase(path)` | text | The file name **without its last extension** (not the folder). A name such as `.htaccess` gives an empty text. |
| `extractfileext(path)` / `getextension(path)` | text | Lower-case extension from the last dot, with the dot. `%046` (an escaped dot) counts as a dot. |
| `checksum(text)` | number | CRC32 of the text; `0` for an empty text. |

```gs2
// safe SQL text from a player's chat
temp.safe = escapestring2(player.chat);
requestsql("select * from t where name = '" @ temp.safe @ "'", true);
```

## Lists and arrays

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `arraylen(array)` | number | Number of elements (compiled). |
| `sarraylen(array)` | number | Number of elements, for the string-array form (compiled). |
| `setarray(array, n)` | none | Resize the array to `n` entries. `n` is clamped to the range 0 to 10000 (compiled). |
| `makevar(name)` | variable | The variable with that name, built at run time (compiled). |
| `aindexof(number, array)` | number | Index of the first element within 0.0001 of the number, `-1` if none. Not an array: `0`. An object: `-1`. |
| `getstringkeys("this.prefix_")` | array | Names of the variables under an object whose name starts with the prefix, sorted, **without** the prefix. Skips variables that are `0`, empty text or empty, and game objects. With no dot in the argument it reads the **player's** variables. |
| `unset(name)` | none | Empties the variable of that name (no dot means the player's variable). A variable that does not exist is not created. |
| `parsejson(var, text)` | none | Deprecated. Parses JSON text into the object variable. Objects only. |
| `findpathinarray(grid, allowed, blocked, goalAllowed, goalBlocked, startX, startY, maxNodes)` | array or null | Breadth-first search over a grid, four neighbours in the order up, left, down, right, `grid[x][y]`. `maxNodes` is capped at 10000. Returns an array of `{x, y}` pairs from the start to the nearest goal cell, or `null` when nothing was searched or no goal was reached. The start cell is not tested. A null or empty list means no restriction. Numbers are cut with a floor of `value + 0.0001`. |

`findpathinarray` is implemented.

## Variables by path

| Function | What it does |
| --- | --- |
| `getflagkeys(path)` | The names of the variables that start with a path, without the path and sorted; those that are numbers come as numbers: `getflagkeys(this.quest_)`. |
| `copystrings(from, to)` | Copies every variable whose name starts with the first path to the second path, with the rest of its name: after `copystrings(this.room_, thiso.room_)` the value of `this.room_1` is in `thiso.room_1` too. |

## Encoding, hashes and crypto

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `base64encode(text)` | text | Standard Base64. |
| `base64decode(text)` | text | Standard Base64. Stops at the first invalid character or padding. |
| `md5(text)` | text | Lower-case hex (32 characters). |
| `sha1(text)` | text | Lower-case hex (40 characters). |
| `sha256(text)` | text | **Raw 32 bytes**, not hex. Convert with `bintohex`. |
| `hash_hmac(algo, data, key)` | text | HMAC as **raw bytes**. `algo` is `md5`, `sha1`, `sha256`, `sha384` or `sha512`; an unknown algorithm gives an empty text. Note the order: data before key. |
| `bintohex(bytes)` | text | Lower-case hex text of the bytes (twice as long). |
| `hextobin(hex)` | text | Bytes of the hex text (half as long). |
| `rc4_cipher(key, data)` | text | RC4 (the same call encrypts and decrypts). |
| `des_encrypt(key, data)` / `des_decrypt(key, data)` | text | DES, ECB mode. The key needs at least 8 bytes and its bytes are bit-reversed before use. A last block shorter than 8 bytes is left unchanged. |
| `aes_encrypt(key, iv, data)` / `aes_decrypt(key, iv, data)` | text | AES in CBC mode with a 16-byte IV; short data is zero-filled. A key of a bad length leaves the data unchanged. |
| `rsa_encrypt(publicKey, data)` | text | RSA with a DER public key, PKCS#1 type 2 padding. Keys up to 8192 bits. |
| `rsa_decrypt(privateKey, data)` | text | Decrypts a block with a PKCS#1 DER private key and removes the type 2 padding. |
| `rsa_sign(privateKey, data)` | text | Signs with a private key, PKCS#1 type 1 padding. `data` is normally the result of `rsa_encodesignature`. |
| `rsa_verify(publicKey, data, signature)` | bool | Checks that the signature, opened with the public key, holds the data. Quirk: with a key that cannot be read it "verifies" an empty data text as true. |
| `rsa_encodesignature(hash)` | text | Wraps a SHA-1 digest (raw bytes) in the DER DigestInfo that `rsa_sign` signs. |

All crypto functions work on byte texts: each character of a script text stands for one byte (Latin-1 style), so keep binary results in variables and convert with `bintohex` or `base64encode` before showing or storing them as text.

There is no `base64urlencode` or `base64urldecode` on Alpaxis. See the not-implemented table in [server-globals.md](server-globals.md#not-implemented-on-alpaxis).

## See also

- [Strings](../basics/strings.md) for the language-level text operators and members.
- [Math](../basics/math.md) for the language-level operators.
- [Server globals: time, files and system](server-globals-time-files.md) for `formattimestring` and file name rules.

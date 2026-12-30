# Shader files (.apshader)

A shader file is a text file on the server with the extension `.apshader`. It says for each pixel of an image, a GUI control, a particle, the view or a part of a 3D map what color it gets, and the graphics card runs it. The code in it is GLSL, the language of graphics cards; this page explains it from the start and lists everything there is. How scripts use a shader, and how to write one as a GS2 function instead, is in [Shaders.md](../reference/client-shaders.md).

Since client 7.045.

## Contents

- [The first shader](#the-first-shader)
- [How a shader works](#how-a-shader-works)
- [The file line by line](#the-file-line-by-line)
- [The language](#the-language): [differences from GS2](#differences-from-gs2), [types](#types), [parts of vectors](#parts-of-vectors), [operators](#operators), [control flow](#control-flow), [functions](#functions), [arrays, structs and constants](#arrays-structs-and-constants), [lines with #](#lines-with-)
- [Whole numbers and fractions](#whole-numbers-and-fractions)
- [Functions of the language](#functions-of-the-language)
- [Our own words and functions](#our-own-words-and-functions)
- [What does not exist](#what-does-not-exist)
- [Limits](#limits), [costs](#costs), [mistakes](#mistakes)
- [Code from elsewhere](#code-from-elsewhere)
- [Examples](#examples): [tint](#tint), [wobble](#wobble), [dissolve](#dissolve), [outline](#outline), [recolor](#recolor), [grass](#grass), [ember](#ember), [glow](#glow), [lamps](#lamps), [pond](#pond), [shield](#shield), [scan](#scan)

---

## The first shader

Put this on the server as `tint.apshader`, where pictures go:

```
APXSHADER 1
usage image gui particles
vec3 tint = 1,0.6,0.3 kind=color label="Color"
float strength = 0.5 range=0,1 label="Strength"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec4 pixel = texel(uv) * color;
	return vec4(mix(pixel.rgb, pixel.rgb * tint, strength), pixel.a);
}
```

And draw an image with it:

```gs2
//#CLIENTSIDE
function onCreated() {
  this.tint = new Shader("tint.apshader");
  showimg(200, "block.png", 40, 40);
  changeimgvis(200, 4);
  findimg(200).shader = this.tint;
}
```

The image is now orange. `this.tint.strength = 1;` makes it stronger, `this.tint.tint = {0.3, 0.6, 1};` makes it blue, both at once in the next frame.

## How a shader works

`shade` is called once for every pixel, many at the same time. A call knows only its own pixel: it cannot store anything for the next pixel or the next frame, and it does not matter which one is first. It gets

| Parameter | What it is |
|---|---|
| `color` | The color the thing is tinted with: red, green, blue and alpha, each 0 to 1. On a part of a 3D map the finished surface with its light |
| `uv` | The place in the picture, 0 to 1: `uv.x` from left to right, `uv.y` from top to bottom. On a part the place in the picture of its material, which can go beyond 1 where the picture repeats |
| `screen` | The pixel in the window: `screen.x` from the left, `screen.y` from the **bottom** |

and returns the color of the pixel with its alpha: 0 is see-through, 1 is solid. The picture is not in `color`: `texel(uv)` reads it. So `return texel(uv) * color;` draws an image as without a shader, and on a part `return color;` does.

Most shaders are one of three ideas:

- **Change the color** that is there: `texel(uv)` times or plus something ([tint](#tint)).
- **Read somewhere else**: `texel(uv + something)` moves the picture ([wobble](#wobble)).
- **Work out a shape** from `uv` or a place, without a picture ([ember](#ember)).

## The file line by line

```
APXSHADER 1
usage image gui part
blend normal
float strength = 0.03 range=0,0.2 label="How far it sways"
vec3 tint = 0.6,0.9,1 kind=color label="Color"
vec3 palette[4] = 0,0,0;1,0.5,0
picture pattern = noise.png mode=hard,repeat label="Pattern"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	return vec4(color.rgb * tint + palette(1) * pattern(uv).r * strength, color.a);
}
```

The first line is always `APXSHADER 1`: the kind of the file and the number of its format. Then come declarations, one on a line and in any order, up to a line with the word `code`. All behind that is GLSL up to the end of the file.

| Line | Meaning |
|---|---|
| `usage image gui particles screen part` | What the shader is made for, one or more of these words; `screen` is a scene pass. An editor picks its preview by it, and words that do not exist there are reported. Without the line nothing is reported before the shader is used in a wrong place |
| `blend normal` | How its colors go on what is there: `normal`, `add`, `multiply` or `screen`, as [`blend`](../reference/client-shaders.md#blend) of the shader. Without the line, as the thing does without a shader. Parts do not use it |
| `float name = 0.5` | A number |
| `vec2 name = 1,2` | Two numbers; `vec3` and `vec4` have three and four |
| `vec3 name[16] = 0,0,0;1,0.5,0` | A list of 1 to 64 entries, with `;` between them; those left out are 0. `float`, `vec2` and `vec4` work as well |
| `picture name = file.png` | A picture of the server, without a folder; `""` for none |

Behind the value can stand, with a space before each:

| Option | For | Meaning |
|---|---|---|
| `label="How strong"` | all | The name an editor shows |
| `range=0,1` | numbers | The limits of the slider in an editor, the smaller one first. Scripts can go beyond them |
| `kind=color` | `vec3`, `vec4` | An editor shows a color picker |
| `mode=hard,repeat` | pictures | `smooth` mixes the pixels, `hard` keeps them as squares; `repeat` begins again beyond 0 and 1, `clamp` goes on with the edge. One word of each pair or only one of them |

- A name is written in small letters, once in the file, and is no word of the language or of this page. It does not begin with `image`, and is not `x`, `rgb` or another part of a vector, nor `shade`, `bend`, `log`, `pass`, `order`, `lit`, `blend` or `name`.
- There are no spaces around the commas: `1,0.5,0`.
- A line that is empty or begins with `//` does not count. Behind a declaration there is no comment.
- The code reads a number or vector by its name, a list as `name(i)` with a whole number `i` (before the first and after the last entry it gives that entry), and a picture as `name(uv)`. It can change none of them.
- Scripts read and write all of them on the shader: [Values of a shader file](../reference/client-shaders.md#values-of-a-shader-file).

The code has one or two functions the client calls:

| Function | What it does |
|---|---|
| `vec4 shade(vec4 color, vec2 uv, vec2 screen)` | Gives the color of a pixel. Every file has it |
| `vec2 bend(vec2 place, vec2 uv)` | Moves the points of images, controls and tiles: `place` in pixels of the window from the bottom left, and the result as well. See [Moving the points of a picture](../reference/client-shaders.md#moving-the-points-of-a-picture) |
| `vec3 bend(vec3 place, vec3 normal)` | Moves the points of a part of a 3D map: `place` in meters, `normal` the way the surface looks. See [Parts of 3D maps](../reference/client-shaders.md#parts-of-3d-maps) |

A file for both kinds of things has both `bend` functions. The names of the parameters are free, their types and their order are not.

## The language

### Differences from GS2

| GS2 | Here |
|---|---|
| `temp.a = 1;` | `float a = 1.0;` once with its type, later `a = 2.0;` |
| `{1, 0.5, 0}` | `vec3(1.0, 0.5, 0.0)` |
| `this.strength` | `strength`, declared before `code` |
| `function wave(at) {` | `float wave(vec2 at) {`: the types of the result and of each parameter |
| functions in any order | a function stands above the one that calls it |
| `arctan(x)` | `atan(x)` |
| `timevar2` | `time` |
| `a % b` | `mod(a, b)` |
| `a ^ b` | `pow(a, b)` |
| `int(x)` | `floor(x)` for a `float` that is not below 0, `int(x)` for an `int` |

A variable exists from its line to the end of the `{ }` it is in. It has no value until it gets one, so always begin with one. Large and small letters differ.

### Types

| Type | What it holds |
|---|---|
| `float` | A number: `0.5`, `1.0`, `.5`, `2.5e-3` |
| `int` | A whole number: `3` |
| `bool` | `true` or `false` |
| `vec2`, `vec3`, `vec4` | Two, three or four `float`: places, directions, colors |
| `ivec2`, `ivec3`, `ivec4` | The same of `int` |
| `bvec2`, `bvec3`, `bvec4` | The same of `bool`, as the comparisons of vectors give them |
| `mat2`, `mat3`, `mat4` | A square of 2 by 2 to 4 by 4 `float`, to turn and stretch. `mat2x3`, `mat2x4`, `mat3x2`, `mat3x4`, `mat4x2` and `mat4x3` have as many columns and rows as they say; `mat2x2`, `mat3x3` and `mat4x4` are other names of the first three |
| `void` | For a function without a result |

A value is made with the name of its type: `vec3(1.0, 0.5, 0.0)`, `vec3(0.5)` with the same number three times, `vec4(rgb, 1.0)` from a `vec3` and a number, `float(i)` from an `int`, `int(x)` from a `float` without what is behind the point.

### Parts of vectors

`.x .y .z .w` and `.r .g .b .a` are the parts, by either name: `color.r` is `color.x`. Several at once make a shorter or longer vector, in any order: `color.rgb`, `at.yx`, `color.rrr`. Letters of the two kinds are not mixed. `at[1]` is the second part. Parts can be set: `color.a = 0.5;`, `at.xy += 0.1;`.

### Operators

| Operator | Meaning |
|---|---|
| `+ - * /` | Part by part for vectors: `vec2(1.0, 2.0) * vec2(3.0, 4.0)` is `vec2(3.0, 8.0)`. A `float` goes with every part. Two vectors have the same number of parts |
| `m * v` | A matrix times a vector turns it: `mat2(cos(a), sin(a), -sin(a), cos(a)) * at` |
| `+= -= *= /= ++ --` | As in GS2 |
| `< <= > >=` | For two numbers |
| `== !=` | For anything; two vectors are the same when all parts are |
| `&& \|\| ^^ !` | And, or, either, not; for `bool` only |
| `a ? b : c` | `b` when `a` is true, else `c`; both have the same type |

A condition is a `bool`: `if (count > 0)`, not `if (count)`.

### Control flow

```
for (int i = 0; i < 8; i++) {
	if (i == 3) {
		continue;
	}
	sum += texel(uv + float(i) * step_size).rgb;
}
```

`if`, `else`, `for`, `while`, `do`, `break`, `continue` and `return` are as in GS2. The variable of a `for` is made in it, with `int`. Nothing ends a loop that never stops, and it can stop the graphics card: let every loop count to a fixed number. There is no `switch`.

To leave out a pixel, `return vec4(0.0);`.

### Functions

```
float ring(vec2 at, float radius) {
	return 1.0 - smoothstep(0.0, 0.05, abs(length(at) - radius));
}
```

- A function stands above the one that calls it, and cannot call itself, not through another one either.
- Two functions can have the same name with other parameters: `float ring(vec2 at)` beside the one above.
- Parameters are copies. With `out` or `inout` before the type the function changes the variable of the caller: `void turn(inout vec2 at, float angle)`.

### Arrays, structs and constants

```
const float WEIGHTS[3] = float[3](0.25, 0.5, 0.25);

struct Wave {
	vec2 direction;
	float size;
};

float height(Wave wave, vec2 at) {
	return sin(dot(at, wave.direction) / wave.size);
}
```

- An array has a fixed number of entries, from 0 on; `WEIGHTS.length()` gives it. Outside of it anything can happen, unlike with a list declared before `code`.
- `Wave wave = Wave(vec2(1.0, 0.0), 0.5);` makes one.
- A `const` never changes and is worked out from numbers alone: it cannot use `time` or a declared value. The same is true for the first value of any variable outside of a function.

### Lines with #

`#define`, `#undef`, `#if`, `#ifdef`, `#ifndef`, `#elif`, `#else` and `#endif` work, for example `#define PI 3.14159265`. Other lines with `#` do not exist.

A file for parts and for everything else asks where it runs:

```
#ifdef ON_PART
vec4 pixel = color;
#else
vec4 pixel = texel(uv) * color;
#endif
```

`ON_PART` is there on parts of 3D maps, `ON_PICTURE` on images, controls, tiles, particles and passes.

## Whole numbers and fractions

`1` is an `int` and `1.0` a `float`, and they do not mix. Many computers forgive it, browsers and phones do not: there the shader is refused.

| Wrong | Right |
|---|---|
| `float a = 1;` | `float a = 1.0;` |
| `uv * 2` | `uv * 2.0` |
| `max(x, 0)` | `max(x, 0.0)` |
| `i * 0.5` with an `int` | `float(i) * 0.5` |
| `palette(x)` with a `float` | `palette(int(x))` |

The check before the graphics card finds only the first of these. Give every number with a fraction a point, and look at the shader once in the browser client.

- Two `int` divide without a rest: `3 / 2` is `1`, `3.0 / 2.0` is `1.5`.
- A `float` has about seven digits. `time` counts up as long as the client runs; for something that repeats use `fract(time * speed)` or `mod(time, 10.0)`.
- Two results that should be the same can differ in the last digit: compare with `abs(a - b) < 0.001`, not with `==`.
- Colors of pictures have 256 steps from 0 to 1.
- `highp`, `mediump` and `lowp` before a type change nothing that counts; leave them out.
- These have no result: a division by 0, `sqrt` and `log` of a number below 0, `pow` of one, `normalize` of a vector of length 0, `asin` and `acos` beyond -1 to 1. Keep away from them with `max(x, 0.0001)` or `clamp`. They look right on one graphics card and are black spots on another.

## Functions of the language

In the table `x`, `a` and `b` can be a `float` or a vector, and vectors are worked out part by part. `v` is a vector.

| Function | What it gives |
|---|---|
| `radians(x)` | Degrees as radians |
| `degrees(x)` | Radians as degrees |
| `sin(x)` | The sine of an angle in radians, -1 to 1 |
| `cos(x)` | The cosine |
| `tan(x)` | The tangent |
| `asin(x)` | The angle with this sine |
| `acos(x)` | The angle with this cosine |
| `atan(x)`, `atan(y, x)` | The angle with this tangent; with two values the angle of the direction `x, y`, -3.14 to 3.14 |
| `pow(a, b)` | `a` to the power of `b`; `a` is not below 0 |
| `exp(x)` | 2.718 to the power of `x`; `exp(-x)` fades from 1 toward 0 |
| `log(x)` | The natural logarithm |
| `exp2(x)` | 2 to the power of `x` |
| `log2(x)` | The logarithm to the base 2 |
| `sqrt(x)` | The square root |
| `inversesqrt(x)` | 1 divided by the square root |
| `abs(x)` | Without the sign |
| `sign(x)` | -1, 0 or 1 |
| `floor(x)` | The next whole number below |
| `ceil(x)` | The next whole number above |
| `fract(x)` | What is behind the point, from 0 up to 1: repeats a pattern |
| `mod(a, b)` | What is left of `a` after whole `b`; `b` can be one `float` for all parts |
| `min(a, b)` | The smaller one |
| `max(a, b)` | The larger one |
| `clamp(x, low, high)` | `x`, but not outside of `low` to `high` |
| `mix(a, b, share)` | From `a` at 0 to `b` at 1 |
| `step(edge, x)` | 0 below the edge, else 1 |
| `smoothstep(low, high, x)` | From 0 at `low` to 1 at `high` with soft ends; `low` is smaller than `high` |
| `length(v)` | How long a vector is |
| `distance(a, b)` | How far two places are apart |
| `dot(a, b)` | The products of the parts added up: 1 for two directions of length 1 that are the same, 0 for a right angle, -1 for opposite ones |
| `cross(a, b)` | The direction at a right angle to two `vec3` |
| `normalize(v)` | The same direction with length 1 |
| `reflect(v, normal)` | The direction `v` thrown back by a surface |
| `refract(v, normal, ratio)` | The direction `v` bent by a surface such as water; `ratio` is a `float`, 0.75 from air into water |
| `faceforward(normal, v, side)` | `normal`, or `-normal` when `dot(side, v)` is not below 0 |
| `matrixCompMult(m, n)` | Two matrices multiplied part by part; `m * n` is the real product |
| `transpose(m)` | A matrix with rows and columns exchanged |
| `outerProduct(a, b)` | The matrix of a column `a` times a row `b` |
| `lessThan(a, b)` | Compares the parts of two vectors and gives a `bvec` |
| `lessThanEqual(a, b)` | The same with `<=` |
| `greaterThan(a, b)` | The same with `>` |
| `greaterThanEqual(a, b)` | The same with `>=` |
| `equal(a, b)` | The same with `==` |
| `notEqual(a, b)` | The same with `!=` |
| `any(b)` | Whether a part of a `bvec` is true |
| `all(b)` | Whether all parts are |
| `not(b)` | Each part turned around |
| `dFdx(x)` | How much `x` changes to the next pixel on the right; 0 in `bend` |
| `dFdy(x)` | How much it changes to the next pixel above; 0 in `bend` |
| `fwidth(x)` | Both without their sign added up: the width of one pixel, for sharp edges without steps; 0 in `bend` |

## Our own words and functions

The words without `( )` are read like variables. `i` is an `int`, from 0. "Not on parts" is images, GUI controls, tiles, particles and passes.

| Word | Gives | Where | What it is |
|---|---|---|---|
| `time` | `float` | everywhere | Seconds, counting up: `timevar2` |
| `screensize` | `vec2` | everywhere | Width and height of the window in pixels |
| `texel(vec2 uv)` | `vec4` | everywhere | The [picture](../reference/client-shaders.md#texel) that is drawn; white without one. On a part that of its material |
| `imagetexel(vec2 uv)` | `vec4` | everywhere | The first picture of the shader, the same as its name declared in the file; white without one |
| `imagetexel2(vec2 uv)` | `vec4` | everywhere | The second one |
| `imagetexel3(vec2 uv)` | `vec4` | everywhere | The third one |
| `imagetexel4(vec2 uv)` | `vec4` | everywhere | The fourth one |
| `noise(vec2 place)` | `float` | everywhere | Smooth [noise](../reference/client-shaders.md#noise-and-fbm), 0 to 1; on parts also with a `vec3` |
| `fbm(vec2 place)` | `float` | everywhere | Noise in several layers, 0 to 1, for clouds and water; on parts also with a `vec3` |
| `random(float low, float high)` | `float` | everywhere | Another number for each pixel and frame. Every call in one pixel gives the same share of the way from `low` to `high` |
| `scene(vec2 screen)` | `vec4` | everywhere | What is [drawn so far](../reference/client-shaders.md#scene) at a pixel of the window; on a part [what is behind it](../reference/client-shaders.md#what-is-behind-a-part) |
| `depth(vec2 screen)` | `float` | passes and parts | On 3D maps, how many meters the camera is from what is drawn so far at a pixel of the window: [on parts](../reference/client-shaders.md#what-is-behind-a-part), [in passes](../reference/client-shaders.md#scene-passes-on-3d-maps) |
| `placeat(vec2 screen)` | `vec3` | passes and parts | The place in the map of what is there |
| `bloom(vec2 screen)`, `bloom(vec2 screen, float threshold)` | `vec4` | not on parts | The [glow](../reference/client-shaders.md#bloom) of what is brighter than 0.6, or than the threshold; the alpha is 0 |
| `previous(vec2 screen)` | `vec4` | passes | What the window showed after this pass [one frame ago](../reference/client-shaders.md#previous) |
| `worldpos(vec2 screen)` | `vec2` | not on parts | The [place in the level](../reference/client-shaders.md#world-position) of a pixel of the window, in tiles |
| `screenpos(vec2 place)` | `vec2` | not on parts | The pixel of the window of a place in the level |
| `drawstep` | `float` | not on parts | The number of the step in a [picture a shader draws](../reference/client-shaders.md#pictures-a-shader-draws), from 0; 0 everywhere else |
| `particleage` | `float` | particles | 0 at the birth of the [particle](../reference/client-shaders.md#particle-values), 1 at its end |
| `particleseed` | `float` | particles | A random number of the particle's own, 0 to 1 |
| `lit(vec3 normal, vec2 place)` | `vec3` | not on parts | The [light](../reference/client-shaders.md#lit) on a place of the level; `normal` is the color of a normal map |
| `lightcount()` | `int` | not on parts | How many [lights](../reference/client-shaders.md#lights-and-shadows-in-a-shader) there are |
| `lightpos(int i)` | `vec2` | not on parts | The place of a light, in tiles |
| `lightradius(int i)` | `float` | not on parts | Its `radius` |
| `lightintensity(int i)` | `float` | not on parts | Its `intensity` |
| `lightvalue(int i)` | `float` | not on parts | Its `value` |
| `lightcolor(int i)` | `vec3` | not on parts | Its color |
| `lightcone(int i)` | `vec2` | not on parts | Its direction and half angle; the angle is 0 without a cone |
| `lightimage(vec2 place, int i)` | `float` | not on parts | How much its [picture](../reference/client-shaders.md#the-shape-of-a-light) lets reach a place |
| `spot(vec2 place, int i)` | `float` | not on parts | How much a place is in its cone; 1 without a cone |
| `shadow(vec2 place, int i)` | `float` | not on parts | How much of it reaches a place behind the casters and walls, its picture included |
| `shadowfrom(vec2 place, vec2 from)` | `float` | not on parts | The same for light from any point |
| `castercount()` | `int` | not on parts | How many things throw a shadow |
| `casterpos(int i)` | `vec2` | not on parts | The place of one, in tiles |
| `casterradius(int i)` | `float` | not on parts | Its radius, in tiles |
| `blocked(vec2 tile)` | `float` | not on parts | 1 for a wall, else 0 |
| `surfacepos()` | `vec3` | parts | The place of the point in meters |
| `surfacenormal()` | `vec3` | parts | The way the surface looks, of length 1 |
| `viewdir()` | `vec3` | parts | The direction from the point to the camera, of length 1 |
| `camerapos()` | `vec3` | passes and parts | The place of the camera in a 3D map |
| `playerpos()` | `vec3` | parts | The place of the feet of the own character |
| `barecolor()` | `vec4` | parts | The color of the material without light |

In `bend`, `time`, `screensize`, `noise`, `fbm` and the declared values work, on parts also `surfacepos()`, `surfacenormal()`, `viewdir()`, `camerapos()` and `playerpos()`, and in the one for pictures also `worldpos`, `screenpos`, the lights, `imagetexel` and the pictures of the shader. All others can stand in the file, but give nothing useful there.

## What does not exist

These words are reported with the line they are in. They belong to the client, or a platform lacks them.

| Word | Instead |
|---|---|
| `main` | `vec4 shade(vec4 color, vec2 uv, vec2 screen)` |
| `discard` | `return vec4(0.0);` |
| `uniform`, `sampler2D`, `samplerCube` | A value or `picture` declared before `code` |
| `texture`, `texture2D` | `texel(uv)`, or a picture by its name |
| `textureLod`, `textureGrad`, `texelFetch` | A picture with `mode=hard`, read at `(vec2(column, row) + 0.5) / size` |
| `textureSize` | A `vec2` declared in the file that the script sets |
| `switch`, `case`, `default` | `if` and `else` |
| `round`, `roundEven` | `floor(x + 0.5)` |
| `trunc` | `sign(x) * floor(abs(x))` |
| `modf` | `floor(x)` and `fract(x)` |
| `sinh`, `cosh`, `tanh` | `(exp(x) - exp(-x)) * 0.5`, `(exp(x) + exp(-x)) * 0.5`, the first divided by the second |
| `asinh`, `acosh`, `atanh` | `log(x + sqrt(x * x + 1.0))`, `log(x + sqrt(x * x - 1.0))`, `0.5 * log((1.0 + x) / (1.0 - x))` |
| `isnan`, `isinf` | Keep the value away from what [has no result](#whole-numbers-and-fractions) |
| `inverse`, `determinant` | Work it out; a matrix that only turns is undone by `transpose(m)` |
| `uint`, `uvec2`, `uvec3`, `uvec4` | `int`, `ivec2` and so on |
| `floatBitsToInt`, `floatBitsToUint`, `intBitsToFloat`, `uintBitsToFloat` | Nothing |
| `half`, `fixed`, `double` | `float` |
| `layout`, `varying`, `attribute`, `precision`, `invariant`, `centroid`, `noperspective` | Nothing: the client writes these lines |

- The operators `%`, `~`, `<<`, `>>`, `&`, `|` and `^` do not exist either. `mod(a, b)` is the rest for `float`, `a - (a / b) * b` for `int`.
- These cannot be names, because a platform keeps them for itself: `flat`, `smooth`, `input`, `output`, `filter`, `common`, `sample`, `active`, `class`, `this`, `enum`, `union`, `static`, `patch`, `resource`, `partition`, `subroutine`, `superp`, `coherent`, `volatile`, `restrict`, `readonly`, `writeonly`, `long`, `short`, `unsigned`, `public`, `extern`, `external`, `inline`, `noinline`, `interface`, `template`, `typedef`, `namespace`, `using`, `goto`, `asm`, `sizeof`, `cast`.
- Names that begin with `gl_`, `fx_`, `gs_`, `us_` or `u_`, or have two `_` in a row, belong to the client. The words of [our own](#our-own-words-and-functions) cannot be names of functions or variables.
- Outside of comments there are only plain letters, no `ä` or `é`.

## Limits

| What | Most |
|---|---|
| Characters in a file | 65536 |
| Values and pictures together, lists not counted | 16 |
| Pictures | 4 |
| Entries of one list | 64 |
| Entries of all lists the code reads | 128; 64 on parts |

A shader with a list cannot use the light functions. A shader file reads no other files.

## Costs

The code runs for every pixel the thing covers: a scene pass on a large screen is 2 to 8 million calls in every frame, an icon a thousand. What counts, the dearest first:

- `lit` and `shadow` follow light through walls and casters, for every light. Return early for lights that do not reach the place, as [lamps](#lamps) does.
- `bloom` reads the view 24 times, `fbm` works out `noise` five times, with a `vec3` eight times. Work out a value once and keep it in a variable.
- Each `texel`, `scene` or picture in a loop counts. 8 to 16 are fine for a blur.
- `scene`, `bloom` and `previous` need a copy of the window; it is made only while something that reads it is drawn. See [scene](../reference/client-shaders.md#scene) for how many. On parts there is one copy in a picture for `scene` and one for `depth` and `placeat`, however many parts read them; on Android and in the browser the solid parts are drawn once more for the second.
- `+`, `*`, `mix`, `dot`, `clamp` cost next to nothing, `sin`, `pow` and `exp` a little.

What does not change from pixel to pixel is better worked out in the script and handed over as a value.

## Mistakes

While a file has a mistake, things are drawn as without the shader, and `shader.log` says why, with the line of the file:

```
water.apshader: line 9: the operator % does not exist on every platform: use mod(a, b)
```

The same text is in the F2 window. The first check needs no graphics card: the server makes it for the shaders of a map and tells the staff who edit scripts. Then the graphics card reads the code, and finds what the check does not know, such as a missing `;` or two types that do not fit. More about it: [log](../reference/client-shaders.md#log).

| Message of a graphics card | Usual reason |
|---|---|
| `undeclared identifier`, `undefined variable` | A name is misspelled, or a function stands below the one that calls it |
| `cannot convert`, `no matching overloaded function` | `1` in place of `1.0`, or vectors with different numbers of parts |
| `syntax error` | A `;` or bracket is missing, often in the line before |
| `wrong operand types` | An `int` and a `float` in one calculation |

To see a value, return it as a color: `return vec4(vec3(value), 1.0);`.

## Code from elsewhere

Shader code written for a full screen has other names. This is what they become:

| There | Here |
|---|---|
| `void mainImage(out vec4 fragColor, in vec2 fragCoord)` | `vec4 shade(vec4 color, vec2 uv, vec2 screen)` |
| `fragColor = c;`, `gl_FragColor = c;` | `return c;` |
| `fragCoord`, `gl_FragCoord.xy` | `screen`; `uv * size` on an image |
| `iTime`, `u_time` | `time` |
| `iResolution.xy`, `u_resolution` | `screensize` |
| `fragCoord / iResolution.xy` | `screen / screensize` over the view, `uv` on an image |
| `iMouse.xy` | a `vec2` declared in the file that a script sets |
| `iFrame` | `time`, or a `float` that a script counts up |
| `texture(iChannel0, uv)`, `texture2D(tex, uv)` | `name(uv)` of a `picture`, or `texel(uv)` for the picture that is drawn |
| the picture of the frame before | `previous(screen)` in a pass |
| a buffer that is drawn first | a [picture a shader draws](../reference/client-shaders.md#pictures-a-shader-draws) |
| `uniform float power;` | `float power = 1` before the line `code` |
| the point of a surface, its normal, the camera | `surfacepos()`, `surfacenormal()`, `camerapos()` on a part |

1. Leave out the lines `#version`, `precision`, `uniform`, `in` and `out`.
2. Put helper functions as they are behind `code`, and the inside of `main` or `mainImage` into `shade`.
3. Replace the names above, and what [does not exist](#what-does-not-exist).
4. `uv.y` counts down from the top of a picture here. Where the code expects it to count up, begin with `uv.y = 1.0 - uv.y;`.
5. Look at `log`, and ask whether the author allows the use.

## Examples

Each is a whole file. A script draws with them as in [the first shader](#the-first-shader); what differs is said below each.

### Tint

The [first shader](#the-first-shader) of this page. `mix` goes from the picture to the tinted one, and the alpha stays.

### Wobble

The picture is read a little to the left or right, by row. What comes from beyond the picture is left out.

```
APXSHADER 1
usage image gui
float strength = 0.03 range=0,0.2 label="How far"
float speed = 4 range=0,20 label="How fast"
float waves = 3 range=1,20 label="Waves from top to bottom"
code
const float TURN = 6.2831853;

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec2 at = uv;
	at.x += sin(uv.y * waves * TURN + time * speed) * strength;
	if (at.x < 0.0 || at.x > 1.0) {
		return vec4(0.0);
	}
	return texel(at) * color;
}
```

### Dissolve

A picture of noise says which pixel goes first. Raise `amount` from 0 to 1 and the image burns away.

```
APXSHADER 1
usage image gui
float amount = 0 range=0,1 label="How much is gone"
float rim = 0.06 range=0.01,0.3 label="Width of the glowing edge"
vec3 fire = 1,0.5,0.1 kind=color label="Color of the edge"
picture pattern = noise.png mode=smooth,repeat label="Pattern"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec4 pixel = texel(uv) * color;
	float left = pattern(uv).r - amount * (1.0 + rim);
	if (left < -rim) {
		return vec4(0.0);
	}
	float glow = 1.0 - smoothstep(-rim, 0.0, left);
	return vec4(mix(pixel.rgb, fire, glow), pixel.a);
}
```

```gs2
function onTimeout() {
  this.burn.amount = min(this.burn.amount + 0.02, 1);
  if (this.burn.amount < 1) setTimer(0.05);
}
```

### Outline

Looks at the four pixels around: where one is solid and this one is not, there is the line. The picture needs an empty border of one pixel.

```
APXSHADER 1
usage image
vec2 pixels = 32,32 label="Size of the picture in pixels"
vec4 edge = 1,0.8,0,1 kind=color label="Color of the line"
code
float solid(vec2 at) {
	if (at.x < 0.0 || at.y < 0.0 || at.x > 1.0 || at.y > 1.0) {
		return 0.0;
	}
	return texel(at).a;
}

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec4 pixel = texel(uv) * color;
	vec2 one = 1.0 / pixels;
	float around = 0.0;
	for (int i = 0; i < 4; i++) {
		float side = i < 2 ? 1.0 : -1.0;
		vec2 to = i == 0 || i == 2 ? vec2(side, 0.0) : vec2(0.0, side);
		around = max(around, solid(uv + to * one));
	}
	return mix(edge * around, pixel, pixel.a);
}
```

`this.line.pixels = {width, height};` gives it the size of the picture.

### Recolor

A list of colors, the first for dark pixels and the last for bright ones.

```
APXSHADER 1
usage image gui
vec3 palette[4] = 0.05,0.05,0.2;0.2,0.3,0.5;0.5,0.7,0.6;0.9,0.95,0.7 kind=color label="Colors from dark to bright"
code
float brightness(vec3 rgb) {
	return dot(rgb, vec3(0.299, 0.587, 0.114));
}

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec4 pixel = texel(uv) * color;
	int entry = int(brightness(pixel.rgb) * 3.99);
	return vec4(palette(entry), pixel.a);
}
```

`this.old.palette = {{0, 0, 0}, {0.4, 0.1, 0.1}, {0.9, 0.5, 0.2}, {1, 1, 0.8}};` changes all of them.

### Grass

`bend` moves the picture itself, so it can go beyond its old edges. The root stays, and `worldpos` gives each tuft its own moment.

```
APXSHADER 1
usage image
float power = 6 range=0,30 label="Pixels the tips move"
float speed = 2 range=0,10 label="How fast"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	return texel(uv) * color;
}

vec2 bend(vec2 place, vec2 uv) {
	float height = 1.0 - uv.y;
	float wind = sin(time * speed + worldpos(place).x * 0.8) + 0.4 * sin(time * speed * 2.3);
	return place + vec2(wind * power * height * height, 0.0);
}
```

### Ember

A shape without a picture: a soft disk that changes its color with the age of the particle. `blend add` makes it shine.

```
APXSHADER 1
usage particles
blend add
vec3 young = 1,0.9,0.5 kind=color label="Color at birth"
vec3 old = 0.9,0.15,0.05 kind=color label="Color at the end"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	float away = length(uv - 0.5) * 2.0;
	float round_shape = 1.0 - smoothstep(0.2, 1.0, away);
	float flicker = 0.75 + 0.25 * sin(time * 20.0 + particleseed * 40.0);
	vec3 glow = mix(young, old, particleage);
	return vec4(glow, round_shape * flicker * (1.0 - particleage) * color.a);
}
```

```gs2
this.fire = new ParticleSystem();
this.fire.image = "flame_puff.png";
this.fire.x = 30; this.fire.y = 30;
this.fire.shader = new Shader("ember.apshader");
```

The picture gives the size only; without one the system draws nothing.

### Glow

A pass over the whole view: what is drawn so far, the glow of its bright parts, and darker corners.

```
APXSHADER 1
usage screen
float strength = 1.5 range=0,4 label="Glow"
float threshold = 0.5 range=0,1 label="How bright a pixel must be"
float corners = 0.4 range=0,1 label="Darker corners"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec3 picture_now = scene(screen).rgb;
	vec3 glow = bloom(screen, threshold).rgb;
	vec2 middle = screen / screensize - 0.5;
	float dark = 1.0 - corners * dot(middle, middle) * 2.0;
	return vec4((picture_now + glow * strength) * dark, 1.0);
}
```

```gs2
this.glow = new Shader("glow.apshader");
this.glow.pass = "world";
```

### Lamps

Light from every [`Light`](../reference/client-shaders.md#light-object) of the level, in a pass. The picture is multiplied by the light that reaches the place.

```
APXSHADER 1
usage screen
vec3 ambient = 0.1,0.12,0.26 kind=color label="Light where no lamp reaches"
code
vec3 lamp(int i, vec2 place) {
	float away = distance(place, lightpos(i)) / lightradius(i);
	float near = max(1.0 - away, 0.0);
	if (near <= 0.0) {
		return vec3(0.0);
	}
	return lightcolor(i) * lightintensity(i) * near * near * spot(place, i) * shadow(place, i);
}

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec2 place = worldpos(screen);
	vec3 light = ambient;
	for (int i = 0; i < lightcount(); i++) {
		light += lamp(i, place);
	}
	return vec4(scene(screen).rgb * light, 1.0);
}
```

```gs2
this.lamps = new Shader("lamps.apshader");
this.lamps.pass = "world";
this.lamp = new Light();
this.lamp.x = 30; this.lamp.y = 25; this.lamp.radius = 9;
this.lamp.castshadows = true;
```

### Pond

Water on a part of a 3D map. The height of the waves is noise that drifts two ways; two more places beside it give the slope, and the slope the direction the surface looks. Seen from the side it is brighter and less see-through.

```
APXSHADER 1
usage part
vec3 deep = 0.02,0.16,0.24 kind=color label="Color from above"
vec3 sky = 0.6,0.8,0.95 kind=color label="Color from the side"
float ripples = 1.5 range=0.1,8 label="Ripples in a meter"
float height = 0.05 range=0,0.5 label="Height of the waves in meters"
code
float level(vec2 at) {
	vec2 drift = vec2(time * 0.3, time * 0.2);
	return fbm(at * ripples + drift) + fbm(at * ripples * 1.7 - drift);
}

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec2 at = surfacepos().xy;
	float here = level(at);
	vec2 slope = vec2(level(at + vec2(0.05, 0.0)) - here, level(at + vec2(0.0, 0.05)) - here);
	vec3 normal = normalize(surfacenormal() + vec3(slope * -2.0, 0.0));
	float side = pow(1.0 - clamp(dot(normal, viewdir()), 0.0, 1.0), 3.0);
	float foam = smoothstep(1.25, 1.5, here);
	return vec4(mix(deep, sky, side) + foam * 0.5, 0.75 + side * 0.25);
}

vec3 bend(vec3 place, vec3 normal) {
	return place + normal * (level(place.xy) - 1.0) * height;
}
```

In the map:

```
shader pond file=pond.apshader ripples=2
box water at=0,0,0 size=10,10,0.5 shader=pond
```

`bend` moves the corners of the box only; a model with many points shows the waves.

### Shield

A force field on a part: it bends what is behind it, shines at its rim, and draws a bright line where it meets the ground or a wall. `depth(screen)` is how far that is, and `distance(at, camerapos())` how far the shield itself is, so `gap` is the way between them in meters.

```
APXSHADER 1
usage part
vec3 tint = 0.3,0.7,1 kind=color label="Color"
float edge = 0.4 range=0.05,3 label="Width of the line where it meets things, in meters"
float bending = 12 range=0,60 label="How far it bends the view, in pixels"
code
vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec3 at = surfacepos();
	float side = 1.0 - abs(dot(surfacenormal(), viewdir()));
	float gap = depth(screen) - distance(at, camerapos());
	float touch = 1.0 - smoothstep(0.0, edge, gap);
	vec2 bent = vec2(noise(at * 3.0 + time), noise(at * 3.0 - time)) - 0.5;
	vec3 behind = scene(screen + bent * bending).rgb;
	float glow = clamp(side * side * side + touch * 0.8, 0.0, 1.0);
	return vec4(mix(behind, tint, glow), 1.0);
}
```

A ball around a character: `ball shield at=0,0,1 size=3,3,3 solid=no shader=shield`.

### Scan

A pass on a 3D map: a ring that grows from a place over the ground and the walls, and lines around things inside of it. `placeat(screen)` is the place in the map that a pixel shows, so the ring lies on whatever is there. The lines are where the distance from the camera jumps from one pixel to the next.

```
APXSHADER 1
usage screen
vec3 middle = 0,0,0 label="Where the scan begins"
float reach = 10 range=0,100 label="How far it is, in meters"
vec3 tint = 0.2,1,0.7 kind=color label="Color"
float lines = 1 range=0,1 label="Lines around things"
code
float step_in_depth(vec2 screen) {
	float here = depth(screen);
	float right = abs(depth(screen + vec2(1.0, 0.0)) - here);
	float above = abs(depth(screen + vec2(0.0, 1.0)) - here);
	return smoothstep(0.02, 0.06, max(right, above) / here);
}

vec4 shade(vec4 color, vec2 uv, vec2 screen) {
	vec3 now = scene(screen).rgb;
	float away = distance(placeat(screen), middle);
	float ring = smoothstep(reach - 1.5, reach, away) * step(away, reach);
	float inside = step(away, reach) * step_in_depth(screen) * lines;
	return vec4(now + tint * (ring + inside * 0.6), 1.0);
}
```

```gs2
function scan() {
  this.scan = new Shader("scan.apshader");
  this.scan.pass = "world";
  this.scan.middle = {30, 20, 1};
  this.scan.reach = 0;
  setTimer(0.02);
}

function onTimeout() {
  this.scan.reach += 0.4;
  if (this.scan.reach < 60) setTimer(0.02);
  else this.scan = null;
}
```

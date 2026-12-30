# Shaders and lights (client)

> Alpaxis engine addition.
>
> `floor` and `ceil` **do exist in shader functions**: the client translates a shader into GLSL and passes `floor`, `ceil`, `fract`, `sign`, `sqrt`, `tan`, `asin`, `acos`, `radians`, `degrees`, `abs`, `sin`, `cos` and `exp` to the graphics card, and `int(x)` becomes `sign(x) * floor(abs(x))`. They run on the card, so the problem the ordinary-script `floor`, `ceil` and `round` have on Alpaxis (see [Math](../basics/math.md#rounding-and-absolute-value)) does not apply to them. **`round` is not a shader function**: calling it makes the shader fail (`round() does not exist in a shader`, shown in the shader's `log`); use `floor(x + 0.5)`. The Alpaxis 3D shaders are a different system: [Sky, sun, fog and shaders](../3d/sky-sun-and-shaders.md).

Shaders let client scripts decide how things are drawn, pixel by pixel. A shader is an ordinary GS2 function of the script that returns the colour of one pixel; `new Shader("name")` makes it a `Shader` object, which is put on an image, a GUI control or a particle system, or run over the whole view as a scene pass. The client runs the function on the graphics card for every pixel. Lights are plain data that shaders read, so lighting, shadows, weather, fog, colour grading and screen effects are all written by scripts rather than built into the client. The same script works on Windows, Linux, the web and Android. They are our own addition, listed with the [client objects](client-objects.md#alpaxis-additions); particles are in [Particles.md](particle-system.md).

## Contents

- [Example](#example)
- [Shader object](#shader-object): [new Shader](#new-shadername), [this values](#this-values), [log](#log), [pass](#pass), [order](#order), [image](#image), [blend](#blend)
- [Where a shader applies](#where-a-shader-applies): [images](#images), [GUI controls](#gui-controls), [tile layers](#tile-layers), [particle systems](#particle-systems), [scene passes](#scene-passes), [on 3D maps](#scene-passes-on-3d-maps), [parts of 3D maps](#parts-of-3d-maps)
- [Writing a shader function](#writing-a-shader-function): [parameters](#parameters), [vectors](#vectors), [what a shader can use](#what-a-shader-can-use), [functions of the script](#functions-of-the-script), [texel](#texel), [imagetexel](#imagetexel), [world position](#world-position), [scene](#scene), [previous](#previous), [bloom](#bloom), [noise and fbm](#noise-and-fbm), [particle values](#particle-values)
- [Moving the points of a picture](#moving-the-points-of-a-picture)
- [Pictures a shader draws](#pictures-a-shader-draws)
- [Shader files](#shader-files): [values](#values-of-a-shader-file), [missing files and mistakes](#when-a-file-is-missing-or-has-a-mistake); the language and the format are in [apshader.md](../formats/apshader-files.md)
- [Light object](#light-object): [the shape of a light](#the-shape-of-a-light)
- [Shadows on the ground](#shadows-on-the-ground): [which things throw a shadow](#which-things-throw-a-shadow), [castshadow](#castshadow), [a sun](#a-sun), [things painted in the tiles](#things-painted-in-the-tiles)
- [Lights and shadows in a shader](#lights-and-shadows-in-a-shader)
- [Examples](#examples): [lighting with shadows](#lighting-with-shadows), [day and night](#day-and-night), [aurora](#aurora), [rain](#rain), [vignette and grade](#vignette-and-grade), [heat haze](#heat-haze), [grayscale](#grayscale), [hit flash](#hit-flash), [outline](#outline)
- [Client versions](#client-versions)

---

## Example

A shimmering picture:

```gs2
//#CLIENTSIDE
function onCreated() {
  this.wave = new Shader("wave");
  this.wave.strength = 1;
  showimg(200, "fire_02.png", 40, 40);
  changeimgvis(200, 4);
  findimg(200).shader = this.wave;
}

function wave(color, uv, screen) {
  temp.uv = uv;
  temp.uv.x += sin(uv.y * 18 + timevar2 * 4) * 0.03 * this.strength;
  return texel(temp.uv) * color;
}
```

## Shader object

### new Shader(name)

Makes a shader from the function `name` of the script that makes it (a function of a joined class works too), or, when the name ends with `.apshader`, from a [shader file](#shader-files) of the server. One shader can be used by any number of objects. Keep it in a `this.` variable: a shader in a `temp.` variable goes away when the function ends, and so does its pass.

The function is made ready the first time something draws with the shader. It is never called as a normal function, so it does not need to be public and does not run on the server.

### this values

Inside the shader function, `this.` is the `Shader` object. Any variable set on it is read by the function, every frame: a number, or an array of two to four numbers (a [vector](#vectors)).

```gs2
this.lighting = new Shader("lighting");
this.lighting.ambient = {0.1, 0.12, 0.26};
```

Changing a value (`this.lighting.ambient = {1, 1, 1};`) takes effect on the next frame. Up to 16 different `this.` values per function. The function can only read them.

From client 7.045. An array of more than four numbers, or an array of arrays, is a list: a palette, the places of waves, the weights of a blur. The function reads its entries with `[ ]`, also with a number it works out; before the first entry and after the last one it gives that entry. `.size()` is the number of entries.

```gs2
this.recolor = new Shader("recolor");
this.recolor.palette = {{0.05, 0.05, 0.2}, {0.2, 0.3, 0.5}, {0.5, 0.7, 0.6}, {0.9, 0.95, 0.7}};

function recolor(color, uv, screen) {
  temp.c = texel(uv);
  return {this.palette[int(temp.c.r * 3.99)], temp.c.a};
}
```

- An entry is a number or a vector of up to four. A list has up to 64 entries; all lists of a shader together 128, on a part of a 3D map 64.
- Lists do not count as one of the 16 values. A shader with lists cannot read the [lights](#lights-and-shadows-in-a-shader).
- The entries can change every frame. Another number of entries makes the shader ready anew, so keep that the same.

### log

Why the shader cannot be used: the function uses something a shader cannot do, or the graphics card refused it. It is empty when the shader works. Each new message is also written to the F2 window. The function is made ready the first time something draws with it, so read `log` a frame later:

```gs2
function onTimeout() {
  if (this.wave.log != "") echo(this.wave.log);
}
```

It names the function and what it uses, such as `shader function wave: ...`; for a [shader file](#shader-files) the file and the line, such as `water.apshader: line 9: ...`. While there is a message, things are drawn as without the shader. In the browser the graphics card's messages go to the browser's log instead; test shaders on the desktop.

### pass

Draws the shader over the whole game view by itself, as a scene pass:

| Value | Where |
|---|---|
| `"world"` | Over the world (tiles, players, NPCs, images on layers 0 to 3), under images on layer 4 and up and under the GUI |
| `"overlay"` | Over images on layer 4 and up, under the GUI |
| `""` | Not a pass (the default) |

### order

The order among the passes of the same layer, lowest first; 0 by default. Draw the lighting before a vignette that reads `scene`, for example.

### image

A picture of the server the function reads with [imagetexel](#imagetexel): a normal map, a mask, a palette. Empty by default.

### blend

From client 7.045.

How the colours the function returns go on what is drawn already:

| Value | Result |
|---|---|
| `""` | As the image, control, particle or tile does without the shader (the default) |
| `"normal"` | Over it, by the alpha |
| `"add"` | Added to it, times the alpha: light, fire |
| `"multiply"` | Multiplied with it, as far as the alpha goes: tinted glass, shade. White changes nothing |
| `"screen"` | Added, but never more than white: haze, soft glow |

It does not apply to parts of 3D maps and [pictures a shader draws](#pictures-a-shader-draws).

## Where a shader applies

### Images

`findimg(index).shader = shader;` draws that image (or polygon, or text) with the shader. `findimg(index).shader = null;` draws it as usual again.

### GUI controls

`Control.shader = shader;` draws the control and all its children with the shader. A child with a shader of its own uses its own.

### Tile layers

From client 7.045.

`tilelayers[2].shader = shader;` draws a whole [tile layer](tile-layers.md) with the shader: moving water, leaves in the wind, a level in another season. On a map a layer of the map and the same layer of one of its levels (`level.tilelayers`) can both have one; that of the level counts there.

The tiles are drawn in blocks of 4 by 4, so `uv` goes from 0 to 1 over 64 pixels of the level. Use `worldpos(screen)` for a pattern that goes on over the whole layer:

```gs2
function onPlayerEnters() {
  if (this.water == null) {
    this.water = new Shader("water");
  }
  tilelayers[1].shader = this.water;
}

function water(color, uv, screen) {
  temp.place = worldpos(screen);
  temp.c = texel(uv) * color;
  return {temp.c.rgb + noise(temp.place * 2 + timevar2) * 0.15, temp.c.a};
}
```

`texel` beyond the edges of a block gives the other side of the same block. Read `scene` for a distortion, which then shows what is under the layer.

### Particle systems

`system.shader = shader;` draws every particle of a [particle system](particle-system.md) with the shader.

### Scene passes

`shader.pass = "world";` fills the whole view with the shader at that depth (see [pass](#pass)). The function decides each pixel. It can return a colour with an alpha to lay over what is there (darkness, fog, rain). Or it can read what is there with [scene](#scene) and return it changed (distortion, grading, blur) with an alpha of 1. In a pass, `color` is white and there is no picture.

### Scene passes on 3D maps

Since client 7.045 a pass also draws over the picture of a 3D map, under images and the GUI. `"world"` and `"overlay"` lie at the same depth there, those of `"world"` first. It knows how far away each pixel is:

| Function | What it gives |
|---|---|
| `depth(screen)` | how many meters the camera is from what the pixel shows; the sky is as far as the view reaches |
| `placeat(screen)` | the place in the map that the pixel shows, `{x, y, z}` in meters |
| `camerapos()` | the place of the camera |

Fog that lies in the valleys, and a picture that is sharp only where the camera looks at something near:

```gs2
function valley(color, uv, screen) {
  temp.at = placeat(screen);
  temp.thick = (1 - smoothstep(0, this.top, temp.at.z)) * (1 - exp(-depth(screen) * 0.05));
  return {0.75, 0.8, 0.85, temp.thick * (0.7 + 0.3 * noise(temp.at.xy * 0.2 + timevar2 * 0.1))};
}

function lens(color, uv, screen) {
  temp.blur = min(abs(depth(screen) - this.sharp) / this.sharp, 1) * 6;
  temp.sum = scene(screen).rgb;
  for (temp.i = 1; temp.i < 12; temp.i++) {
    temp.a = temp.i * 2.4;
    temp.sum += scene(screen + {cos(temp.a), sin(temp.a)} * sqrt(temp.i / 12) * temp.blur).rgb;
  }
  return {temp.sum / 12, 1};
}
```

The light of a lamp in the fog: the function goes from the camera to what the pixel shows in 16 steps, and adds what the lamp at `this.lamp` lights on the way. Things before the lamp cut its light off, so it stands between them as shafts:

```gs2
function shafts(color, uv, screen) {
  temp.from = camerapos();
  temp.way = (placeat(screen) - temp.from) / 16;
  temp.sum = 0;
  for (temp.i = 0; temp.i < 16; temp.i++) {
    temp.at = temp.from + temp.way * (temp.i + random(0, 1));
    temp.away = distance(temp.at, this.lamp);
    temp.sum += length(temp.way) * noise(temp.at.xy * 0.8 + timevar2 * 0.2) / (1 + temp.away * temp.away * 4);
  }
  return {scene(screen).rgb + {1, 0.8, 0.5} * temp.sum * this.strength, 1};
}
```

- `scene`, `bloom`, `previous` and the pictures of the shader work as in other passes. `uv` goes from 0 to 1 over the view, from its top left corner.
- There are no tiles: the lights and shadows of levels do not reach it, and `worldpos` is not a place of the map. What a pass needs of a lamp, a script hands over as a value.
- Glass, water and parts with a shader have no depth: there it is that of what is behind them.
- On Android and in the browser `depth` and `placeat` know the solid parts and the characters that have no shader, at half the size of the view.
- Outside of 3D maps `depth` is 100000, and `placeat` and `camerapos` are `{0, 0, 0}`.

### Parts of 3D maps

Client 7.043 or newer.

On a part of a 3D map a shader gives the color of every point of its surface. In the map it is a [`shader` element](../formats/a3d-maps.md#shaders); a client script makes one like any other and puts it on a part:

```gs2
function onCreated() {
  this.rim = new Shader("rim");
  this.rim.power = 0.1;
  this.rim.bend = "wobble";
  find3d("ghost").shader = this.rim;
}

function rim(color, uv, screen) {
  temp.edge = 1 - abs(dot(surfacenormal(), viewdir()));
  return {color.rgb + {0.3, 0.6, 1} * pow(temp.edge, 3) * 2, 0.4 + temp.edge};
}

function wobble(place, normal) {
  return place + normal * sin(place.z * 6 + timevar2 * 3) * this.power;
}
```

- `color` is the finished surface with its light and shadows; with `shader.lit = false` it is the bare color.
- The alpha of the result lets that much of the part through; a point with alpha 0 or less is left out, which makes holes.
- `shader.bend` names a second function `(place, normal)` that gives a point of the part another place. A box has points at its corners only, so use a ball, a cylinder or a model with many points to bend. Shadows and collisions keep the old shape.
- Places are in meters, as in the map.

| Function | What it gives |
|---|---|
| `surfacepos()` | the place of the point, `{x, y, z}` |
| `surfacenormal()` | the direction the surface looks, of length 1 |
| `viewdir()` | the direction from the point to the camera, of length 1 |
| `camerapos()`, `playerpos()` | the place of the camera and of the feet of the own character |
| `barecolor()` | the color of the material without light, `{red, green, blue, alpha}` |
| `texel(uv)`, `imagetexel(uv)` to `imagetexel4(uv)` | the picture of the material, and the shader's own |
| `noise(place)`, `fbm(place)` | with two or with three numbers |

#### What is behind a part

From client 7.045.

| Function | What it gives |
|---|---|
| `scene(screen)` | the picture behind the part at a pixel of the window, `{red, green, blue, 1}` |
| `depth(screen)` | how many meters the camera is from what is there; the sky is as far as the view reaches |
| `placeat(screen)` | the place in the map of what is there, `{x, y, z}` |

With them a part bends what is seen through it, and knows where it meets other things: `depth(screen) - distance(surfacepos(), camerapos())` is how many meters are behind the point. A pane that bends the view, and water that fades out at its shore:

```gs2
function pane(color, uv, screen) {
  temp.bent = {noise(surfacepos().xz * 3), noise(surfacepos().xz * 3 + 50)} - 0.5;
  return {scene(screen + temp.bent * 20).rgb * {0.8, 0.95, 1}, 1};
}

function shore(color, uv, screen) {
  temp.deep = depth(screen) - distance(surfacepos(), camerapos());
  temp.foam = 1 - smoothstep(0, 0.3, temp.deep);
  return {mix(color.rgb, {1, 1, 1}, temp.foam), min(temp.deep * 2, 0.8)};
}
```

- Everything solid is in them, and what lets light through as far as it is farther away than the first part that reads them. Parts with such shaders do not see each other.
- A place beside the pixel can show something before the part. Compare `depth` there with the distance of the point when that is seen.
- On Android and in the browser `depth` and `placeat` know the solid parts and the characters that have no shader, at half the size of the view.
- In the picture of a part that a map with `mirror=` shows `scene` gives the color of the horizon.

In `bend` there is no `barecolor`, `texel`, `imagetexel`, `random` or anything of the last table. `previous`, `bloom`, `worldpos`, `screenpos`, the light functions and the particle values do not exist on parts. A loop ends after 256 rounds.

## Moving the points of a picture

From client 7.045.

`shader.bend` names a second function `(place, uv)` that puts the points of an image, a control or tiles somewhere else: grass that sways, a flag, a page that turns, a hit that shakes. The function of the pixels then runs on the moved picture, which can also go beyond its old edges.

```gs2
function onCreated() {
  this.flag = new Shader("cloth");
  this.flag.bend = "sway";
  this.flag.power = 6;
  findimg(200).shader = this.flag;
}

function cloth(color, uv, screen) {
  return texel(uv) * color;
}

function sway(place, uv) {
  return place + {0, sin(uv.x * 8 - timevar2 * 5) * uv.x * this.power};
}
```

- `place` is a point in the window in pixels, from the bottom left corner like `screen`; the function returns where it goes. `uv` is its place in the picture.
- An image or a filled rectangle is moved as a grid of 16 by 16 pieces, tiles in pieces of 8 pixels. Letters, polygons and particles are moved by their corners.
- The two functions share the 16 `this.` values, the lists and the pictures. Here `texel`, `scene`, `previous`, `bloom`, `random` and the particle values do not exist; `imagetexel` does.
- Clicks still count where the control was. In scene passes and [pictures a shader draws](#pictures-a-shader-draws) leave it out.
- On a part of a 3D map the function gets [other values](#parts-of-3d-maps), so use another shader there.

## Writing a shader function

```gs2
function name(color, uv, screen) {
  ...
  return {red, green, blue, alpha};
}
```

The function is called for every pixel drawn and returns that pixel's colour, each part 0 to 1. Returning three numbers `{red, green, blue}` gives an alpha of 1, and one number gives that grey. `return texel(uv) * color;` draws exactly as without a shader.

### Parameters

The function takes up to three parameters, in this order; name them as you like:

| Parameter | What it is |
|---|---|
| `color` | The colour the pixel would be tinted with: the image's colour and alpha, a control's colour, a particle's colour; `{red, green, blue, alpha}` |
| `uv` | Where in the picture this pixel is, 0 to 1 across and down; `{x, y}` |
| `screen` | The pixel's position in the window in pixels, from the bottom left corner; `{x, y}` |

### Vectors

In a shader, an array of two to four numbers is a vector, and arithmetic works on all its parts at once:

- `{1, 0.5, 0.2} * 0.5` is `{0.5, 0.25, 0.1}`.
- `temp.a + temp.b` adds the parts.
- `{temp.rgb, 1}` joins a three-part vector and a number into four parts.
- `.x`, `.y`, `.z`, `.w` (or `.r`, `.g`, `.b`, `.a`) read parts, and they can be combined: `color.rgb`, `temp.p.yx`.
- `temp.v[1]` reads the second part.
- Setting a part works too: `temp.uv.x += 0.1;`.

Each `temp.` variable takes the size of the largest value put in it. Mixing a vector with a single number works on every part; mixing two vectors of different sizes fills the smaller one up.

### What a shader can use

A shader function runs on the graphics card, so it can only work with numbers and vectors:

- **Variables:** `temp.` variables, its parameters and the shader's [this values](#this-values).
- **Statements:** `if`, `else`, `for`, `while`, `do`, `break`, `continue`, `return`, and `? :`.
- **Operators:** `+ - * / % ^`, comparisons, `&& || !`.
- **Built-in values:**
  - `timevar2`: seconds; `timevar` is the same.
  - `screenwidth` and `screenheight`: the window's size in pixels.
  - `pi`.
- **Math functions:**
  - `sin`, `cos`, `tan`, `asin`, `acos`, `arctan`, `atan` (one number, or `y, x`), `radians`, `degrees`.
  - `exp`, `log(base, x)`, `sqrt`, `abs`, `int` (truncates towards zero), `floor`, `ceil`, `fract`, `sign`. There is **no `round`**.
  - `min`, `max`, `pow`, `mod`, `random(low, high)`.
- **Vector functions:** `length`, `distance`, `dot`, `cross`, `normalize`, `mix(a, b, t)`, `clamp(x, low, high)`, `smoothstep(low, high, x)`, `step(edge, x)`.
- **Shader functions:** [texel](#texel), [imagetexel](#imagetexel), [scene](#scene), [previous](#previous), [bloom](#bloom), [noise and fbm](#noise-and-fbm), [worldpos and screenpos](#world-position), the [light functions](#lights-and-shadows-in-a-shader) with [lit](#lit), and on particles [particleage and particleseed](#particle-values).

- **Own functions:** the other functions of the same script, see [functions of the script](#functions-of-the-script).

Texts, objects (players, NPCs, GUI) and `with` do not exist in a shader; [log](#log) names what the function used.

### Functions of the script

From client 7.045.

A shader function can call the other functions of its script, and those can call further ones:

```gs2
function glow(color, uv, screen) {
  return {tinted(texel(uv).rgb, 0.4), 1};
}

function tinted(rgb, much) {
  return mix(rgb, bright(rgb) * this.tint, much);
}

function bright(rgb) {
  return dot(rgb, {0.3, 0.59, 0.11});
}
```

- They take and return numbers and vectors of any size, and one function can be used with different sizes. `texel`, `scene`, `this.` values and everything else work in them as in the shader function.
- A function gets as many arguments as it has parameters. Setting a parameter does not change the variable of the caller.
- A function cannot call itself, not through another one either.
- A function with the name of a built-in one (such as `noise`) is not used: the shader calls the built-in one.
- [log](#log) says in which function a mistake is.

### texel

`texel(uv)` reads the picture being drawn at a place, `{red, green, blue, alpha}`. It reads whole pixels, so pixel art stays sharp. It gives white when the thing drawn has no picture (a filled shape). Places outside 0 to 1 repeat the picture.

### imagetexel

`imagetexel(place)` reads the shader's own picture, set with `shader.image = "file.png";`, at a place from 0 to 1 across and down it, `{red, green, blue, alpha}`. On an image of the same size, `imagetexel(uv)` reads the same pixel as `texel(uv)`. Use it for a normal map (see [lit](#lit)), a mask to dissolve a picture away, a palette to recolour it, or a picture of noise to distort it.

```gs2
function dissolve(color, uv, screen) {
  temp.c = texel(uv);
  temp.edge = imagetexel(uv).r - this.amount;
  if (temp.edge < 0) return {0, 0, 0, 0};
  return temp.c + {1, 0.5, 0.1, 0} * (1 - smoothstep(0, 0.06, temp.edge));
}
```

From client 7.045. A shader has up to four pictures: `imagetexel2(place)`, `imagetexel3(place)` and `imagetexel4(place)` read those of `shader.image2`, `shader.image3` and `shader.image4`. How a picture is read is chosen with `shader.imagemode` (`imagemode2`, `imagemode3`, `imagemode4`), one word of each pair, with a comma between them:

| Word | Meaning |
|---|---|
| `smooth`, `hard` | Between two pixels their colors are mixed, or each pixel stays a square |
| `repeat`, `clamp` | Beyond 0 and 1 the picture begins again, or its last row goes on |

Empty, the default, is smooth, and beyond the edges as on the images and parts the shader is used on. Each picture that is read takes the place of one `this.` value.

```gs2
this.ground = new Shader("blendground");
this.ground.image = "grass.png";
this.ground.image2 = "sand.png";
this.ground.image3 = "mask.png";
this.ground.imagemode = "hard,repeat";
this.ground.imagemode2 = "hard,repeat";

function blendground(color, uv, screen) {
  temp.at = worldpos(screen) / 4;
  return mix(imagetexel(temp.at), imagetexel2(temp.at), imagetexel3(uv).r) * color;
}
```

### World position

| Function | What it gives |
|---|---|
| `worldpos(screen)` | The place in the level, in tiles like `player.x` (on a gmap counted over the whole map), that a screen pixel shows; follows the camera and the zoom |
| `screenpos(place)` | The screen pixel (from the bottom left) where a place in the level is drawn |

With these, a scene pass draws things fixed to the world: light pools around lamps, fog in a valley, rain that scrolls with the map.

### scene

`scene(screen)` reads the picture drawn so far at a screen pixel. Return it changed, with an alpha of 1, to replace the picture (distortion, grading, blur, pixelation). Images, GUI controls, particles and scene passes can use it: glass, heat above a fire, a blur behind a window.

```gs2
function frosted(color, uv, screen) {
  temp.sum = {0, 0, 0};
  for (temp.i = 0; temp.i < 16; temp.i++) {
    temp.a = temp.i * 2.4;
    temp.sum += scene(screen + {cos(temp.a), sin(temp.a)} * sqrt(temp.i) * 3).rgb;
  }
  return {mix(temp.sum / 16, {0.8, 0.9, 1}, 0.15), color.a};
}
```

The client copies the window for it only when something drawn uses it:

- **Scene passes** get a copy of their own, so each sees everything drawn before it, earlier passes included.
- **Images and particles** share one copy for each part of the frame: the world, the `world` [pass](#pass) layer, the images on layer 4 and up, the `overlay` layer. It shows what was drawn before the first of them, so two pieces of glass on one another do not show each other.
- **GUI controls** show the controls behind them. The first four in a frame get a copy of their own, the others share the last one.

Before client 7.045 only a scene pass can use `scene` and `bloom`. Before client 7.029, `scene`, `previous` and `bloom` gave black on the web client and possibly on Android.

### previous

`previous(screen)` reads what the window showed at a screen pixel right after this pass drew, one frame ago. Only a scene pass can use it. Mixing it into the picture leaves fading ghosts of everything that moves (motion blur, magic smears, a dream), and shifting it a little each frame makes ripples spread.

```gs2
function ghost(color, uv, screen) {
  temp.now = scene(screen);
  temp.old = previous(screen);
  return {mix(temp.now.rgb, temp.old.rgb, 0.75), 1};
}
```

### bloom

`bloom(screen)` is the glow of the bright parts of the picture around a screen pixel: the colour above 0.6 in every part, spread over the pixels around, `{red, green, blue, 0}`. `bloom(screen, threshold)` sets where the glow starts. It reads the picture like [scene](#scene). Add it to the picture:

```gs2
function glow(color, uv, screen) {
  temp.c = scene(screen) + bloom(screen, 0.5) * 1.5;
  return {temp.c.rgb, 1};
}
```

### noise and fbm

`noise(place)` is smooth noise, 0 to 1, that changes gently from place to place: the same place always gives the same number, and places a unit apart are unrelated. `fbm(place)` adds five layers of it, each finer and fainter, for clouds, fog, smoke, water and fire. Give them a world place (`worldpos(screen)`) to fix the pattern to the level, and add the time to make it drift.

```gs2
function fog(color, uv, screen) {
  temp.f = fbm(worldpos(screen) * 0.15 + {timevar2 * 0.06, timevar2 * 0.02});
  return {0.82, 0.86, 0.92, temp.f * 0.45};
}
```

### Particle values

On a [particle system](particle-system.md#particle-values-in-a-shader), `particleage` (0 at birth to 1 at death) and `particleseed` (a random number of the particle's own, 0 to 1) are each particle's own values. Elsewhere they are 0.

## Pictures a shader draws

From client 7.045.

`new ShaderPicture("ripples")` makes a picture that a shader draws and reads again in the next frame: ripples, trails, fog of war, fluid, a blur in several steps. Images, GUI controls and other shaders show it like a picture file, by its name.

| Property | Default | Meaning |
|---|---|---|
| `image` | | The name it is shown by, read-only: the one it was made with, in small letters. Choose a name no picture file has |
| `shader` | none | The [shader](#shader-object) that draws it |
| `width`, `height` | 256 | Its size in pixels: 16 to 1024, rounded up to a power of two. Another size makes it empty |
| `steps` | 1 | How often the shader draws it in a frame, 0 to 8. With 0 it stays as it is |
| `on` | true | Whether it is there. Off, it takes no memory and begins empty again |

`clear()` makes it empty: every pixel `{0, 0, 0, 0}`.

In the shader, `texel(uv)` is what the picture was before the step, and what the function returns is stored as it is, with its alpha. `screen` counts the pixels of the picture from its top left corner, `screenwidth` and `screenheight` are its size, and `drawstep` is the number of the step in this frame, from 0. For places between two pixels, read the picture through the shader's own `image`, with `imagemode = "smooth,clamp"`.

```gs2
function onCreated() {
  this.trail = new ShaderPicture("trail");
  this.trail.shader = new Shader("trail");
  with (findimg(200)) {
    image = "trail";
    x = 20; y = 20;
  }
  setTimer(0.05);
}

function onTimeout() {
  this.trail.shader.spot = {mousescreenx / screenwidth, mousescreeny / screenheight};
  setTimer(0.05);
}

function trail(color, uv, screen) {
  temp.old = texel(uv) * 0.97;
  temp.near = 1 - smoothstep(0, 0.05, distance(uv, this.spot));
  return max(temp.old, {0.4, 0.8, 1, 1} * temp.near);
}
```

- A pixel holds four values from 0 to 1 in 256 steps each. Store what can be below 0 as `value * 0.5 + 0.5`, and fade by at least 1/255, or a trail never goes away.
- Pictures are drawn at the begin of a frame, in the order they were made, at most 16 of them. `scene`, `bloom` and `previous` do not exist in their shaders.
- On parts of 3D maps they work as `image` of a shader on Windows and Linux, not on Android and in the browser.
- A picture goes away with its variable, and is empty after the window changed between full screen and window.

## Shader files

Since client 7.045. `new Shader("water.apshader")` makes a shader of a file of the server, which has its functions in GLSL, the language of graphics cards. How to write one is in [Shader files](../formats/apshader-files.md), with [examples](../formats/apshader-files.md#examples) to begin with. It suits a shader that several scripts share, one whose values are set in an editor, and code from elsewhere; for a few lines in one script a function is shorter.

```gs2
//#CLIENTSIDE
function onCreated() {
  this.water = new Shader("water.apshader");
  this.water.strength = 0.05;
  findimg(200).shader = this.water;
}
```

The file lies where pictures do, and the name has no folder. A server that was set up before shader files existed needs a `file` line for that folder in its folder configuration, such as `file    images/*.apshader`. Everything a shader of a function has works here too: `pass`, `order`, `blend`, `imagemode`, `lit`, `log`. Only `bend` is not set by the script: when the file has such a function, it is used.

| Put on | With |
|---|---|
| An image | `findimg(200).shader = this.water;` |
| A GUI control | `Window.shader = this.water;` |
| A tile layer | `tilelayers[1].shader = this.water;` |
| A particle system | `this.fire.shader = this.water;` |
| The whole view | `this.water.pass = "world";` |
| A [picture](#pictures-a-shader-draws) | `this.trail.shader = this.water;` |
| A part of a 3D map | `find3d("pond").shader = this.water;` |
| Parts, by the map itself | `shader water file=water.apshader strength=0.05`, then `box pond shader=water` |

### Values of a shader file

What the file declares are variables of the shader object. Scripts read and set them at any time, and the next frame shows it:

| In the file | In a script |
|---|---|
| `float strength = 0.03` | `this.water.strength = 0.05;` |
| `vec3 tint = 0.6,0.9,1` | `this.water.tint = {1, 0.5, 0.2};` and `this.water.tint[0]`; a single number counts for all parts |
| `vec3 palette[4] = 0,0,0;1,0.5,0` | `this.water.palette = {{0, 0, 0}, {1, 0.5, 0}};` and `this.water.palette[1]`, up to the number of entries in the file; those left out are 0 |
| `picture pattern = noise.png` | `this.water.pattern = "other.png";` |

- What a script sets before the file has arrived stays. Until then, a value the script has not set is empty when it reads it.
- Each `new Shader` has its own values, also with the same file.
- `image` to `image4` are the pictures of the file in their order; set them by their names in the file. `imagemode` to `imagemode4` go before the `mode=` of the file.
- `range=` and `label=` are for editors. A script can set any number.
- In a map the values stand on the `shader` line, and [`shader3d`](../3d/map-parts.md#shader3dshader-name-value) changes them for everybody.

### When a file is missing or has a mistake

Things are drawn as without the shader, and [log](#log) has the reason:

| What happened | `log` | Then |
|---|---|---|
| The file is still on its way | empty | It is used as soon as it is there |
| The server has none | `the server has no file water.apshader` | When it is uploaded, it is used |
| A mistake in it | `water.apshader: line 9: ...`, up to five of them | When it is corrected, it is read again and used |
| The graphics card refuses it | its message, with the line of the file | the same |

A new version of the file on the server reaches the clients by itself; the values scripts have set stay. For a shader of a map the server checks the file as well, and tells the staff who edit scripts the shader, the line and the reason.

## Light object

A `Light` is a point in the level that shaders can read; it draws nothing by itself. `new Light()` puts one in the scene until its `on` is set to false or the variable goes away. When the NPC goes, or the variable gets another light, the old one is gone in the same frame. Up to 36 lights in view reach the shaders (24 before client 7.039). When there are more, the 36 nearest to the middle of the view do (measured in their own radius), and the farthest of them fade out as the view moves away. Before client 7.037 it was the 24 made first, so that a script that made its lights again and again let them blink; set `x`, `intensity` and the other values of a light you have instead of making a new one.

A light belongs to the level (or gmap) of the NPC that makes it or sets its `x` or `y`; for a weapon that is the level the player is in. It does not shine in any other level. A light with `follow` is in the level of what it follows.

| Property | Default | Meaning |
|---|---|---|
| `x`, `y` | 0 | Its middle, in tiles like `player.x` (on a gmap counted over the whole map) |
| `radius` | 5 | How far it reaches, in tiles |
| `red`, `green`, `blue` | 1 | Its colour, 0 to 1 |
| `intensity` | 1 | Its brightness |
| `value` | 0 | A number for your shaders: a flicker amount, a kind of light, anything |
| `flicker` | 0 | How much the brightness varies, from 0 (steady) to 1 (a light that drops out) |
| `flickerspeed` | 1 | How fast it varies |
| `direction`, `cone` | 0, 0 | A spot: the direction it points in radians (0 to the right, 1.5708 is down) and its half angle; a `cone` of 0 shines all around |
| `image` | none | A picture that gives the light its [shape](#the-shape-of-a-light) (client 7.038) |
| `on` | true | Whether it is in the scene |
| `follow` | none | A player or NPC the light moves with every frame (`this.lantern.follow = player;`); while it follows, `x` and `y` are set for you |
| `offsetx`, `offsety` | 1.5, 2 | Where the light sits on what it follows, in tiles from its position (the middle of a player by default) |
| `castshadows` | false | Whether things throw [shadows](#shadows-on-the-ground) in this light. While it is false the light has none at all, also in `shadow` and `lit` |
| `darkness` | 0.5, or 0.8 | How dark a shadow is next to the light, 0 (none) to 1 (black). The default is 0.8 for a lamp while a scene pass reads the lights, otherwise 0.5 |
| `height` | 4 | How high a lamp hangs above the ground, in tiles: the lower, the longer its shadows |
| `size` | 0.5 | How wide the light itself is, in tiles: the wider, the softer the edges of its shadows |
| `sun` | false | A sun or moon: it shines everywhere toward its `direction`, whatever its place and `radius` |
| `elevation` | 0.7854 | How high a sun stands, in radians: 0 at the horizon, 1.5708 straight above |
| `wallheight` | -1 | How high the walls are, in tiles; -1 is higher than any lamp, and no wall shadows in the light of a sun. 0 gives none |
| `ignoreplayershadows`, `acceptplayershadows` | none | [Which players](#which-things-throw-a-shadow) throw a shadow in this light, by account |
| `ignoreshadownids`, `acceptshadownids` | none | Which NPCs throw one, by id |
| `ignoreshadowtiles`, `acceptshadowtiles` | none | Which tiles stop this light, by tile number |

```gs2
this.torch = new Light();
with (this.torch) {
  this.x = 20; this.y = 20; this.radius = 9;
  this.red = 1; this.green = 0.62; this.blue = 0.28;
  this.value = 1;
}
```

### The shape of a light

Since client 7.038. `image` is a picture of the server that the light shines through: white lets the light through, black and see-through pixels stop it, grey lets a part through. The picture is laid over the square around the light, two `radius` wide, so a square picture keeps its proportions. `direction` turns it.

```gs2
this.star = new Light();
with (this.star) {
  this.x = 30; this.y = 25; this.radius = 9;
  this.image = "light_star.png";
}

function onTimeout() {
  this.star.direction += 0.02;
  setTimer(0.05);
}
```

- A lighting pass needs no change: `shadow(place, i)` and `lit(normal, place)` have the shape in them, whether the light has `castshadows` or not. A shader that calls neither multiplies the light by `lightimage(place, i)`; one that calls `shadow` must not, or the shape counts twice.
- The light still fades from its middle to its `radius` as the shader says, so the corners of the picture stay dark.
- The shadows the client draws keep to the shape.
- Only the brightness and the alpha of the picture count; `red`, `green` and `blue` give the light its colour. An animated picture plays.
- The light is round until the picture has arrived, and when the server has no such picture. A `sun` has no shape.
- Pictures are kept at 204 by 204 pixels; a larger one shows no more detail.
- With a `cone`, `direction` turns both the cone and the picture.

Use `follow` for a light that moves with someone (a lantern, a glowing weapon): it moves every frame. Setting `x` and `y` from a timer makes the light trail behind a walking player.

## Shadows on the ground

Since client 7.030. Shadows are off until a script turns them on: with `castshadows = true` the client itself works out the shadows of a light and draws them on the ground. No shader is needed.

- Every player, NPC and image on the players' layer throws the shadow of its own picture, in the frame it shows, away from the light. Walls (tiles that block walking) stop the light of a lamp.
- A shadow gets longer and softer the farther it falls from what throws it, and it fades where the light ends. Where several lights shine, each only takes away its own light.
- Shadows only darken the ground: the tiles and what is drawn under the players. They never cover a player, an NPC, an image that stands, tiles over the players or anything on a higher layer.
- What a light follows, and the NPC that made it and stands within 3 tiles of it, throw no shadow in it.

```gs2
//#CLIENTSIDE
function onCreated() {
  this.lamp = new Light();
  with (this.lamp) {
    this.x = 30; this.y = 25; this.radius = 14;
    this.castshadows = true;
    this.darkness = 0.6;
  }
}
```

The light still draws nothing by itself; a [lighting pass](#lighting-with-shadows) gives it a colour. In such a pass `shadow(place, i)` is 1 for a light whose shadows the client draws, so nothing is darkened twice.

The shadows of a lamp look as if the pass had drawn them when `darkness` fits the pass's ambient light: `1 / (1 + ambient)`, so 0.8 (the default in such a scene) for an ambient light of 0.25, 0.9 for a night of 0.1 and 0.5 for a day of 1.

The client draws the shadows of up to 36 lights in view, twelve of which may reach each other. Players can lower that number with [`$pref::video::maxlights`](client-globals-variables.md#video-and-window) and the quality of the shadows with `$pref::video::shadowquality`, which can also turn them off. For any light beyond that, and in levels on a 3D server, `shadow(place, i)` gives the simpler shadows of the shader functions below.

Before client 7.031 `shadow` and `lit` gave shadows for a light with `castshadows` off. A script whose own lighting pass draws the shadows now needs `castshadows = true` on its lights.

### Which things throw a shadow

Since client 7.034. A light can have lists of what throws a shadow in it. They count for this light only; `castshadow` below is for every light.

- What is in an `ignore` list throws no shadow.
- As soon as an `accept` list has something in it, only that throws a shadow. What is in both lists throws none.
- An empty list, or none, changes nothing. A script may change a list at any time.
- Lists of players hold accounts, lists of NPCs their ids. Both also take the players and NPCs themselves, such as `{this}`.
- Lists of tiles hold tile numbers as `tiles[x, y]` gives them; for a [turned tile](tile-layers.md#layers-of-apx-levels) the number without its turn (`% 4096`). A tile in `acceptshadowtiles` stops the light even when it does not block walking.
- They are for the shadows the client draws. `shadow(place, i)` in a shader does not know them.

```gs2
with (this.lamp) {
  this.ignoreplayershadows = {player.account};
  this.ignoreshadownids = {this.fenceid, this.signid};
  this.ignoreshadowtiles = {0x2A4, 0x2A5};
}
```

Pictures that are partly see-through throw a lighter shadow there, and none where they are empty.

### castshadow

`object.castshadow` on a player, an NPC or an image (`findimg(index).castshadow`), client side:

| Value | Meaning |
|---|---|
| -1 | The default: what is on the players' layer throws a shadow, except pictures larger than 24 tiles |
| 0 | None, and none falls on it: a picture under the players (water, a sky, a glow) is drawn over the shadows |
| 1 | Always, whatever its layer and size |
| 2 | Only the shadow: the object itself is not drawn |

An NPC with `drawunderplayer()` lies on the ground: it throws no shadow, and shadows fall on it. Give it `castshadow = 1` when it stands, such as a gate: then it throws one, and none falls on it. While it is -1, reading it gives what applies: 1 or 0.

### A sun

One light for a whole level outdoors, with shadows to the lower right that are half as long as things are high:

```gs2
this.sun = new Light();
with (this.sun) {
  this.sun = true;
  this.direction = 0.64;
  this.elevation = 1.1;
  this.castshadows = true;
}
```

Turn `direction` and lower `elevation` over the day: the shadows turn and grow without a jump, and they fade out as the sun reaches the horizon.

### Things painted in the tiles

A tree that is part of the tiles has no shape the client knows. Put its picture on the same place with `castshadow = 2`: it throws the shadow of the picture, the picture is not drawn a second time, and no shadow falls on the painted tree.

```gs2
showimg(230, "big_tree.png", 36, 38);
findimg(230).castshadow = 2;
```

The tiles of the trunk block walking, so they would also throw the shadow of whole squares. From client 7.045 a type of the [tileset file](../formats/apt-tilesets.md#elements-of-a-tileset) with `shadow=no` throws none: `type trunk like=blocking shadow=no`. Before that, name the tiles in `ignoreshadowtiles` of each light.

## Lights and shadows in a shader

| Function | What it gives |
|---|---|
| `lightcount()` | The number of lights in the scene |
| `lightpos(i)` | Light `i`'s place, `{x, y}` |
| `lightradius(i)`, `lightintensity(i)`, `lightvalue(i)` | Light `i`'s `radius`, `intensity` and `value` |
| `lightcolor(i)` | Light `i`'s colour, `{red, green, blue}` |
| `castercount()` | The number of shadow casters: the player and the players nearest the view, up to 12 |
| `casterpos(i)`, `casterradius(i)` | Caster `i`'s place (at the feet) and radius, in tiles; the place is on the whole pixel the character is drawn at, so a shadow stays still under its feet while it walks |
| `lightcone(i)` | Light `i`'s spot, `{direction, half angle}` |
| `spot(place, i)` | How much of light `i`'s cone a place is in: 1 inside, falling to 0 at the edge; 1 everywhere for a light without a `cone` |
| `shadow(place, i)` | How lit a place is by light `i` behind the casters and the walls: 1 in the open, down to about 0.15 in a shadow; soft at the edges and fading with distance. A caster standing at the light (someone carrying it) casts no shadow from it. 1 everywhere for a light without [castshadows](#shadows-on-the-ground), and for one whose shadows the client draws on the ground itself. For a light with an [image](#the-shape-of-a-light) all of this is multiplied by `lightimage(place, i)` |
| `lightimage(place, i)` | How much of light `i` the [picture](#the-shape-of-a-light) it shines through lets reach a place, 0 to 1; 1 everywhere for a light without one. `shadow` has it in it already (client 7.038) |
| `shadowfrom(place, from)` | As `shadow`, for light coming from a point `{x, y}` instead of a light: an effect of its own (rays, a beam) gets the same shadows |
| `blocked(tile)` | 1 when the level tile holding the point is a wall, else 0; only for the 96 by 56 tiles around the view |

Walls are the tiles that block walking. `shadow` lets them stop light, so a room is dark behind its walls, and a wall stays lit where the light reaches it. A tile outside the block around the view casts no shadow.

The client only sends the lights, casters and walls to shaders that use these functions.

### lit

`lit(normal, place)` is the light that reaches a place of the level on a surface facing the way a normal map says, `{red, green, blue}`: every light's colour and intensity, fading out to its radius, brighter where the surface faces it, inside its spot and its [image](#the-shape-of-a-light) and behind no shadow. `normal` is the colour of a normal map in the usual form (red to the right, green up, blue out of the picture). With the normal map as the shader's [image](#imagetexel), a flat picture gets bumps and edges that light up from the side the light is on:

```gs2
function bumpy(color, uv, screen) {
  temp.c = texel(uv);
  temp.l = lit(imagetexel(uv).rgb, worldpos(screen));
  return {temp.c.rgb * (0.15 + temp.l), temp.c.a};
}
```

## Effects made from these

These are ordinary shaders; nothing about them is built in.

Bloom, where the bright parts of the picture glow (a `scene` pass after the lighting); [bloom](#bloom) gives the same glow in one call:

```gs2
function bloom(color, uv, screen) {
  temp.s = scene(screen);
  temp.sum = {0, 0, 0};
  for (temp.i = 0; temp.i < 12; temp.i++) {
    temp.a = temp.i * 0.5236;
    temp.r = 6 + 8 * (temp.i % 2);
    temp.t = scene(screen + {cos(temp.a), sin(temp.a)} * temp.r).rgb;
    temp.sum += max(temp.t - 0.62, 0);
  }
  return {temp.s.rgb + temp.sum / 12 * 1.6, 1};
}
```

Rays of light from a point: `atan` of the offset gives an angle to draw shafts along, and `this.strength` fades them with the time of day.

```gs2
function rays(color, uv, screen) {
  temp.d = worldpos(screen) - this.source;
  temp.len = length(temp.d);
  temp.a = atan(temp.d.y, temp.d.x);
  temp.shaft = max(sin(temp.a * 11 + timevar2 * 0.25) * sin(temp.a * 5 - timevar2 * 0.17), 0);
  temp.k = temp.shaft * exp(-temp.len * 0.16) * smoothstep(0.5, 2.5, temp.len);
  return {scene(screen).rgb + {0.5, 0.65, 1} * temp.k * this.strength, 1};
}
```

Dusk and dawn need no shader of their own: raise the red of the lighting shader's ambient while the day turns, `ambient = {1 - night * 0.9 + dusk * 0.3, ...}` with `dusk = 1 - abs(night * 2 - 1)`. Dust motes are a view-filling [particle system](particle-system.md) of tiny, slow, additive particles.

## Examples

### Lighting with shadows

A scene pass that multiplies the picture by the light that reaches each place: the ambient light plus every light, with players casting shadows. `ambient` is the light where no lamp reaches: `{1, 1, 1}` by day, something like `{0.1, 0.12, 0.26}` for a blue night. Because the picture is multiplied, dark stays dark and coloured lights really colour what they reach.

```gs2
function onCreated() {
  this.lighting = new Shader("lighting");
  with (this.lighting) { this.ambient = {0.1, 0.12, 0.26}; this.pass = "world"; }
}

function lighting(color, uv, screen) {
  temp.p = worldpos(screen);
  temp.light = this.ambient;
  for (temp.i = 0; temp.i < lightcount(); temp.i++) {
    temp.f = max(1 - distance(temp.p, lightpos(temp.i)) / lightradius(temp.i), 0);
    temp.f = temp.f * temp.f * lightintensity(temp.i) * (1 + lightvalue(temp.i) * 0.08 * sin(timevar2 * 13 + temp.i * 5));
    temp.light += lightcolor(temp.i) * temp.f * shadow(temp.p, temp.i);
  }
  return {scene(screen).rgb * temp.light, 1};
}
```

The `value` of a light is used here as its flicker.

### Day and night

Change the ambient light of the lighting pass over time:

```gs2
function onTimeout() {
  temp.night = 0.5 + 0.5 * sin(timevar2 * 0.12);
  this.lighting.ambient = {1 - temp.night * 0.9, 1 - temp.night * 0.88, 1 - temp.night * 0.74};
  setTimer(0.05);
}
```

### Aurora

A waving, streaked curtain of northern lights across the level, added to the picture (`this.top` is the level y it hangs at, `this.strength` 0 to 1, for example tied to the night):

```gs2
function aurora(color, uv, screen) {
  temp.p = worldpos(screen);
  temp.line = this.top + 6 * sin(temp.p.x * 0.07 + timevar2 * 0.21) + 3 * sin(temp.p.x * 0.19 - timevar2 * 0.37);
  temp.d = temp.p.y - temp.line;
  temp.glow = exp(-abs(temp.d) * 0.28) * (temp.d > 0 ? 1 : 0.35);
  temp.rays = 0.55 + 0.45 * sin(temp.p.x * 1.7 + timevar2 * 1.6 + 3 * sin(temp.p.x * 0.23 + timevar2 * 0.5));
  temp.tint = mix({0.15, 1, 0.55}, {0.6, 0.25, 1}, min(abs(temp.d) / 9, 1));
  return {scene(screen).rgb + temp.tint * temp.glow * temp.rays * this.strength, 1};
}
```

### Rain

Streaks fixed to the world, so they scroll with the map:

```gs2
function rain(color, uv, screen) {
  temp.q = worldpos(screen) * 16 / {14, 40};
  temp.q.y -= timevar2 * 2.5;
  temp.q.x -= temp.q.y * 0.15;
  temp.f = fract(temp.q) - 0.5;
  if (fract(sin(dot(floor(temp.q), {127.1, 311.7})) * 43758.5453) > 0.35)
    return {0, 0, 0, 0};
  temp.a = (1 - smoothstep(0, 0.06, abs(temp.f.x))) * (1 - smoothstep(0.2, 0.5, abs(temp.f.y)));
  return {0.75, 0.82, 1, temp.a * 0.45};
}
```

### Vignette and grade

Reads the picture and gives it back warmer and darker at the edges (`pass = "world"`, with an `order` after the lighting; `this.warmth` 0 to 1):

```gs2
function vignette(color, uv, screen) {
  temp.s = scene(screen);
  temp.d = screen / {screenwidth, screenheight} - 0.5;
  temp.graded = mix(temp.s.rgb, temp.s.rgb * {1.08, 0.96, 0.82}, this.warmth);
  return {temp.graded * (1 - 1.1 * dot(temp.d, temp.d)), 1};
}
```

### Heat haze

Wobbles the picture near a place in the level (`this.source = {x, y};`, an `order` before the lighting):

```gs2
function haze(color, uv, screen) {
  temp.k = max(1 - distance(worldpos(screen), this.source) / 3.5, 0);
  temp.shift = {sin(screen.y * 0.21 + timevar2 * 9), cos(screen.x * 0.17 + timevar2 * 7)} * temp.k * temp.k * 3;
  return scene(screen + temp.shift);
}
```

### Grayscale

```gs2
function grayscale(color, uv, screen) {
  temp.c = texel(uv) * color;
  temp.g = dot(temp.c.rgb, {0.299, 0.587, 0.114});
  return {temp.g, temp.g, temp.g, temp.c.a};
}
```

### Hit flash

Set `this.flash` to 1, then lower it back to 0:

```gs2
function flash(color, uv, screen) {
  temp.c = texel(uv) * color;
  return {mix(temp.c.rgb, {1, 1, 1}, this.flash * temp.c.a), temp.c.a};
}
```

### Outline

`this.color = {1, 0.8, 0, 1};` and `this.step = {1 / width, 1 / height};` of the picture:

```gs2
function outline(color, uv, screen) {
  temp.c = texel(uv);
  temp.around = texel(uv + {this.step.x, 0}).a + texel(uv - {this.step.x, 0}).a + texel(uv + {0, this.step.y}).a + texel(uv - {0, this.step.y}).a;
  if (temp.c.a < 0.1 && temp.around > 0)
    return this.color;
  return temp.c * color;
}
```

## Client versions

| Client | What came |
|---|---|
| 7.030 | [Shadows on the ground](#shadows-on-the-ground) |
| 7.031 | `shadow` and `lit` give shadows only for lights with `castshadows` |
| 7.034 | [Lists](#which-things-throw-a-shadow) of what throws a shadow in a light |
| 7.037 | The lights nearest to the middle of the view count, not those made first |
| 7.038 | The [shape of a light](#the-shape-of-a-light), `lightimage` |
| 7.039 | 36 lights in view instead of 24 |
| 7.045 | [Shader files](#shader-files); [functions of the script](#functions-of-the-script) in a shader; [scene](#scene) and `bloom` for images, controls and particles; `image2` to `image4` and [imagemode](#imagetexel); lists of [values](#this-values); [bend](#moving-the-points-of-a-picture) for images, controls and tiles; [blend](#blend); shaders on [tile layers](#tile-layers); what is [behind a part](#what-is-behind-a-part) and [passes on 3D maps](#scene-passes-on-3d-maps); [reflections](../formats/a3d-maps.md#reflections) of 3D maps without a shader; [ShaderPicture](#pictures-a-shader-draws) |

An older client writes the reason to `log` when a function uses something it does not have, and draws as without the shader.

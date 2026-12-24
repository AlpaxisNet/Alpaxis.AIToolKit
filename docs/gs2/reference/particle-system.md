# ParticleSystem (Alpaxis particles)

> Alpaxis engine addition.
>
> This is the `ParticleSystem` object. The older engine, where `showimg` pictures emit particles, is in the [particle engine](particle-engine.md) page.

A `ParticleSystem` emits many small pictures that move, turn, grow and fade: fire, smoke, sparks, falling leaves, snow, magic. Scripts make as many as they like and set every part of how the particles behave; the client moves and draws them, all of a system in one batch. It is our own addition, listed with the [client objects](client-objects.md#alpaxis-additions); a system can be drawn through a [Shader](client-shaders.md).

## Contents

- [Example](#example)
- [Properties](#properties)
- [Functions](#functions): [burst](#burstcount), [clear](#clear), [attract](#attractx-y-strength-radius)
- [Shapes](#shapes)
- [Sprite sheets](#sprite-sheets)
- [Colours and sizes over the life](#colours-and-sizes-over-the-life)
- [Walls](#walls)
- [Trails](#trails)
- [Particle values in a shader](#particle-values-in-a-shader)
- [Layers and units](#layers-and-units)
- [Weather over the whole view](#weather-over-the-whole-view)
- [Examples](#examples): [campfire](#campfire), [shapes from a shader](#shapes-from-a-shader), [falling leaves](#falling-leaves), [snow](#snow), [fireflies](#fireflies), [explosion](#explosion)

---

## Example

```gs2
//#CLIENTSIDE
function onCreated() {
  this.fire = new ParticleSystem();
  this.fire.image = "flame_puff.png";
  this.fire.x = 20; this.fire.y = 20;
  this.fire.rate = 45; this.fire.life = 0.8;
  this.fire.speed = 1.6; this.fire.direction = 270; this.fire.spread = 18;
  this.fire.startsize = 0.5; this.fire.endsize = 0.1;
  this.fire.startcolor = "1 0.75 0.3 0.9"; this.fire.endcolor = "1 0.2 0.05 0";
  this.fire.blend = "add";
}
```

`new ParticleSystem()` puts the system in the scene. It stays until the variable goes away, so keep it in a `this.` variable; when the NPC goes, or the variable gets another system, the old one is gone in the same frame. On the `world` layer it belongs to the level (or gmap) of the NPC that makes it, sets its `x` or `y` or calls `emitat` (for a weapon, the level the player is in) and is not drawn in any other level, unless `area` is `view`. With `follow` it is in the level of what it follows.

## Properties

| Property | Default | Meaning |
|---|---|---|
| `layer` | `world` | `world` (level tiles, scrolls with the view) or `overlay` (screen pixels, over images on layer 4 and up) |
| `area` | `""` | `view` to fill the whole view, for weather (see [Weather over the whole view](#weather-over-the-whole-view)); empty for the area of `x`, `y`, `width` and `height` |
| `x`, `y` | 0 | The middle of the area particles are born in |
| `width`, `height` | 0 | The size of that area; 0 for a single point |
| `image` | none | The picture of every particle; nothing is drawn without one |
| `emitting` | true | Whether particles are born at `rate` |
| `rate` | 20 | Particles born per second |
| `maxparticles` | 500 | The most particles alive at once (up to 10000); every system together holds at most 50000 |
| `life`, `lifevariance` | 1.5, 0.5 | Seconds a particle lives, and how much that differs either way |
| `speed`, `speedvariance` | 2, 1 | The speed of a new particle per second, and how much it differs |
| `direction` | 270 | Degrees new particles move in: 0 right, 90 down, 180 left, 270 up |
| `spread` | 30 | How many degrees the direction differs either way; 180 for all around |
| `gravity` | 0 | The pull down per second per second; negative pulls up (smoke) |
| `wind` | 0 | The push across per second per second; negative pushes left |
| `drag` | 0 | How much of its speed a particle loses per second, 0 to 1 |
| `startsize`, `endsize` | 1, 1 | The size at birth and at death; 1 is the picture's own size |
| `startcolor`, `endcolor` | `1 1 1 1`, `1 1 1 0` | The colour at birth and at death: red, green, blue, alpha, each 0 to 1 |
| `spin`, `spinvariance` | 0, 0 | Degrees a particle turns per second, and how much that differs |
| `blend` | `normal` | `normal`, or `add` to add particles to what is under them (bright fire and light) |
| `shader` | none | A [Shader](client-shaders.md) every particle is drawn with |
| `follow` | none | A player or NPC the emitting area moves with every frame (world layer); while it follows, `x` and `y` are set for you |
| `offsetx`, `offsety` | 1.5, 2 | Where the middle of the emitting area sits on what it follows, in tiles from its position |
| `altitude`, `altitudevariance` | 0, 0 | How high above the ground new particles start, in tiles, and how much that differs. Above 0 the particles fall: see [Falling particles](#falling-particles) |
| `flutter`, `flutterspeed` | 0, 3 | The sideways push of a fluttering particle per second per second, swinging both ways, and how fast it swings (radians per second) |
| `gust`, `gustspeed` | 0, 0.8 | How much the wind rises and falls in gusts that travel across the level (0 for steady), and how fast they come |
| `land` | `die` | What a falling particle does at the ground: `die`, or `settle` to lie there for `settletime` |
| `settletime` | 8 | Seconds a settled particle lies on the ground; it fades in the last second and a half |
| `splash`, `splashcount` | none, 1 | A `ParticleSystem` that gets `splashcount` particles where a particle lands |
| `align` | false | Whether particles turn to face where they move, the top of their picture first (rain streaks) |
| `order` | 0 | Where the system is drawn among the particle systems and HTML controls of its layer, the lowest first |
| `shape` | `area` | The form of the emitting area: `area` (the rectangle of `width` and `height`), `circle`, `ring` or `line` (see [Shapes](#shapes)) |
| `radius` | 1 | The radius of a `circle` or `ring` |
| `outward` | false | Whether `direction` counts from straight out of the shape (0 out, 180 in) instead of from the right |
| `frames` | 1 | The pictures of an animated particle in `image` as a sprite sheet (see [Sprite sheets](#sprite-sheets)) |
| `framecolumns` | 0 | How many of the pictures are in a row of the sheet; 0 for all in one row |
| `framerate` | 0 | Pictures per second, looping; 0 plays them once over the particle's life |
| `colors` | `""` | Colours over the life, two or more `red green blue alpha` separated by `;`; they replace `startcolor` and `endcolor` |
| `sizes` | `""` | Sizes over the life, two or more numbers; they replace `startsize` and `endsize` |
| `walls` | `none` | What a particle on the world layer does at a wall of the level: `none`, `bounce`, `stop` or `die` |
| `bounce` | 0.6 | How much of its speed a particle keeps when it bounces off a wall |
| `trail` | 0 | The seconds of movement a particle's fading streak shows behind it; 0 for none |
| `count` | | The number of particles alive (read only) |

## Functions

### burst(count)

Gives birth to a number of particles at once (an explosion, a hit), up to `maxparticles`.

### emitat(x, y, count)

Gives birth to particles at a place of the ground (level tiles on the world layer) instead of the emitting area. A splash system is fed this way.

### bringtofront(), pushtoback()

Draw the system over, or under, every particle system and HTML control of its layer. They set `order`; a control or system with the same `order` is drawn in the order it was made, systems first.

### clear()

Removes every particle.

### attract(x, y, strength, radius)

Adds a point that pulls the particles towards it: `strength` is the pull at the point, in units per second per second, weaker further out and nothing beyond `radius`. A negative `strength` pushes them away. Points stay until `clearattractors()`; call both from a timer to move one with a player.

```gs2
this.vortex.clearattractors();
this.vortex.attract(player.x + 1.5, player.y + 2, 25, 9);
```

### clearattractors()

Removes every point `attract` added.

## Shapes

`shape` decides where particles are born:

| Shape | Where |
|---|---|
| `area` | Anywhere in the rectangle of `width` and `height` around `x`, `y` (a point when both are 0) |
| `circle` | Anywhere in a circle of `radius` |
| `ring` | On the edge of a circle of `radius` |
| `line` | On the line across the rectangle, corner to corner: `width = 6; height = 0` is a level line six tiles long |

With `outward = true`, `direction` counts from straight out of the shape where the particle is born: 0 moves away from the middle (or off the line), 180 towards it, 90 along the edge. A ring with `outward = true; direction = 0; spread = 0` is a shockwave; with `direction = 180` it closes in on its middle.

```gs2
with (this.portal) {
  this.shape = "ring"; this.radius = 2; this.outward = true; this.direction = 180; this.spread = 5;
  this.speed = 1.4; this.life = 1.4; this.blend = "add";
}
```

## Sprite sheets

An animated particle takes its pictures from one image cut into equal cells: `frames` cells, `framecolumns` to a row (0 for one row), read left to right and top to bottom. With `framerate` the cells play at that many per second and loop; without it they play once over the particle's life, so the last cell shows as it dies. The size of 1 is the size of one cell.

```gs2
with (this.smoke) {
  this.image = "smoke_sheet.png"; this.frames = 16; this.framecolumns = 4;
}
```

## Colours and sizes over the life

`colors` and `sizes` take two or more values spread evenly over the life, and a particle passes smoothly from each to the next. Fire that is white at the root, then yellow, orange and grey smoke:

```gs2
this.colors = "1 1 1 1; 1 0.85 0.2 1; 1 0.35 0 0.8; 0.25 0.25 0.25 0";
this.sizes = "0.3 0.9 1.3 0.2";
```

Set them to `""` to go back to `startcolor`, `endcolor`, `startsize` and `endsize`.

## Walls

On the world layer, `walls` makes particles meet the walls of the level, the tiles that block walking. With `bounce` they bounce off, keeping `bounce` of their speed; with `stop` they stop at the wall; with `die` they disappear. Only the tiles around the view count, and falling particles (with `altitude`) pass over walls.

## Trails

With `trail` above 0 a moving particle is drawn as a streak from where it is back along its movement: `trail` seconds of it, fading to nothing at the tail, with the particle's picture stretched along it. Use it for sparks, comets, sword swings and fast magic; a still particle is drawn as usual.

## Particle values in a shader

A [shader](client-shaders.md) on a particle system reads each particle's own values:

| Value | What it is |
|---|---|
| `particleage` | How far the particle is through its life, 0 at birth to 1 at death |
| `particleseed` | A random number of the particle's own, 0 to 1, the same all its life |

One shader then varies every particle: a hue from the seed, a fade or a change of shape from the age.

```gs2
function sparkle(color, uv, screen) {
  temp.c = texel(uv);
  temp.h = particleseed * 6.28;
  return {temp.c.r * (0.5 + 0.5 * sin(temp.h)), temp.c.g * (0.5 + 0.5 * sin(temp.h + 2.1)), temp.c.b * (0.5 + 0.5 * sin(temp.h + 4.2)), temp.c.a * (1 - particleage)};
}
```

## Falling particles

With `altitude` above 0 a particle has a place on the ground and a height above it, and is drawn that far up from its place. `gravity` pulls the height down and `drag` holds the speed back, so a particle falls at most `gravity / drag` tiles per second. `wind` pushes it across, rising and falling with `gust` in gusts that travel across the level, and `flutter` swings it from side to side. At the ground it dies or, with `land = "settle"`, lies where it landed for `settletime` and fades; `splash` hands each landing to another system. In a system that fills the view, particles that leave it are born again at the top, so what lies on the ground stays where it fell as the view moves.

Rain falling at an angle, each drop a streak that follows its fall and a splash where it lands:

```gs2
this.splashes = new ParticleSystem();
with (this.splashes) {
  this.image = "flame_puff.png"; this.shader = thiso.splashshape; this.emitting = false;
  this.life = 0.35; this.lifevariance = 0.1; this.speed = 0; this.spread = 0;
  this.startsize = 0.25; this.endsize = 0.9; this.startcolor = "0.8 0.9 1 0.6"; this.endcolor = "0.8 0.9 1 0";
}
this.rain = new ParticleSystem();
with (this.rain) {
  this.image = "flame_puff.png"; this.shader = thiso.rainshape; this.area = "view"; this.align = true;
  this.maxparticles = 420; this.life = 3; this.speed = 0; this.spread = 0;
  this.altitude = 12; this.altitudevariance = 5; this.gravity = 70; this.drag = 2.2;
  this.wind = 9; this.gust = 0.6; this.splash = thiso.splashes;
  this.startsize = 1.1; this.endsize = 1.1; this.startcolor = "0.72 0.82 1 0.55"; this.endcolor = "0.72 0.82 1 0.55";
}
```

Leaves that sway down, tumble, and lie on the ground:

```gs2
with (this.leaves) {
  this.altitude = 5; this.altitudevariance = 3; this.gravity = 5; this.drag = 2.2;
  this.flutter = 7; this.flutterspeed = 3.4; this.wind = 1.2; this.gust = 1.5;
  this.land = "settle"; this.settletime = 14; this.spin = 90; this.spinvariance = 120;
}
```

## Layers and units

On the `world` layer, `x`, `y`, `width`, `height`, `speed`, `gravity` and `wind` are in level tiles, like `player.x` (on a gmap counted over the whole map), and a size of 1 is the picture's size at the game's scale; the particles scroll and zoom with the view and are drawn over the world. On the `overlay` layer they are screen pixels and the particles stay in place on the screen. A system on the world layer follows a player or NPC with `follow`, moved every frame.

## Weather over the whole view

With `area = "view"` the system covers whatever the player sees, wherever they walk:

- Its area is the view, plus a margin, every frame; `x`, `y`, `width`, `height` and `follow` are not used.
- While `emitting`, it keeps `maxparticles` particles alive at once, from the first frame on; `rate` is not used.
- A particle does not die at the end of its `life`: it starts its life again, so give `startcolor` and `endcolor` (and the sizes) the same values.
- A particle that leaves the view comes in again on the other side, so the screen stays covered when the player moves.
- With `emitting = false` the particles die at the end of their life, and the weather fades out.

## Examples

### Campfire

See the [example](#example) above. Add a `Light` with `value = 1` at the same place and a lighting pass from [Shaders.md](client-shaders.md#lighting-with-shadows) for a fire that lights its surroundings.

### Shapes from a shader

A particle's [shader](client-shaders.md) can draw its shape from `uv` and ignore the picture, so any square picture will do. Soft round flames and smoke (`this.puff = new Shader("puff");`):

```gs2
function puff(color, uv, screen) {
  temp.a = 1 - smoothstep(0, 1, length(uv - 0.5) * 2);
  return {color.rgb, color.a * temp.a * temp.a};
}
```

A leaf with a vein:

```gs2
function leaf(color, uv, screen) {
  temp.p = uv * 2 - 1;
  temp.a = 1 - smoothstep(0.82, 1, length(temp.p * {1, 1.6}));
  temp.vein = (1 - smoothstep(0, 0.07, abs(temp.p.y))) * step(abs(temp.p.x), 0.85);
  return {color.rgb * (0.78 + 0.32 * uv.x) * (1 - 0.3 * temp.vein), color.a * temp.a};
}
```

### Falling leaves

Leaves over the whole view, drawn by the leaf shader above:

```gs2
this.leafshape = new Shader("leaf");
this.leaves = new ParticleSystem();
with (this.leaves) {
  this.image = "flame_puff.png"; this.shader = thiso.leafshape; this.area = "view";
  this.maxparticles = 260; this.life = 8; this.lifevariance = 2;
  this.speed = 2.6; this.speedvariance = 0.8; this.direction = 85; this.spread = 20;
  this.gravity = 0.2; this.wind = 0.12; this.drag = 0.15; this.spin = 70; this.spinvariance = 110;
  this.startsize = 0.22; this.endsize = 0.22;
  this.startcolor = "0.92 0.48 0.12 1"; this.endcolor = "0.92 0.48 0.12 1";
}
```

### Snow

As the leaves, with a white flake picture and no shader, `spin = 0`, `speed = 0.8`, `direction = 90`, `spread = 15`, `wind = 0.05` and both colours `"1 1 1 0.9"`.

### Fireflies

Glowing specks drifting all over the view, each blinking on its own (`this.blink = new Shader("blink");`):

```gs2
with (this.fireflies) {
  this.image = "flame_ember.png"; this.shader = thiso.blink; this.area = "view"; this.blend = "add";
  this.maxparticles = 45; this.life = 6; this.speed = 0.35; this.speedvariance = 0.2; this.spread = 180;
  this.startsize = 0.7; this.endsize = 0.7; this.startcolor = "0.75 1 0.35 1"; this.endcolor = "0.75 1 0.35 1";
}

function blink(color, uv, screen) {
  temp.on = 0.25 + 0.75 * max(sin(timevar2 * 3.1 + screen.x * 0.13 + screen.y * 0.07), 0);
  return texel(uv) * color * {1, 1, 1, temp.on};
}
```

### Explosion

```gs2
this.boom = new ParticleSystem();
this.boom.image = "spark.png";
this.boom.emitting = false;
this.boom.speed = 8; this.boom.speedvariance = 4; this.boom.spread = 180;
this.boom.drag = 0.9; this.boom.life = 0.6;
this.boom.startcolor = "1 0.9 0.5 1"; this.boom.endcolor = "1 0.3 0.1 0";
this.boom.blend = "add";

function explodeAt(x, y) {
  this.boom.x = x; this.boom.y = y;
  this.boom.burst(120);
}
```

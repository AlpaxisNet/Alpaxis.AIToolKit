# 3D maps (.a3d)

Part of [the Alpaxis formats](alpaxis-formats.md); the rules all of them share are there. Scripts: [3D maps on one page](../3d/maps-in-short.md) and the pages it links. Client 7.043 or newer; see [versions](../3d/README.md#versions).

A 3D map is a list of parts: models and basic shapes, each with a place, a turn, a size and a color.

```
APXWORLD 1
settings title="Old harbor" fov=80 ambient=#606878
sun angle=50 turn=120 color=#fff2dd
sky back.png right.png front.png left.png up.png down.png
plane ground size=60,60 color=#6a8f4a
box wall at=0,20,2 size=20,0.5,4 color=#808890
ball at=5,10,1 size=2 color=#4060c0
model house file=house.glb at=10,5,0 turn=90
model windmill file=windmill.glb at=-8,12,0 animation=turning
spot start at=0,0,0
```

Name such a file like a level: in the server option `g3dscene` or in `player.enable3d("harbor.a3d")`. Upload a changed file again and the players in the map stay and see the new one.

- X and Y are the ground, Z is up, one unit is one meter.
- Values with three numbers are X, Y and Z, divided by commas.
- `turn` is in degrees, against the clock seen from the positive end of the axis. Three numbers turn around X, then Y, then Z, each around the fixed axis of the world. One number turns around Z.
- Colors are `#RRGGBB`, or `#RRGGBBAA` with an alpha for see-through parts.
- Names are optional for parts and lights and belong to one element only, in any case of the letters.

## Parts

| Element | Shape | `at` is |
| --- | --- | --- |
| `model` | the model of `file`, a `.glb` | the origin of the model |
| `box` | a box | its middle |
| `ball` | a ball, or an egg with three sizes | its middle |
| `cylinder` | a cylinder that stands along Z | its middle |
| `plane` | a flat piece, `size` has two numbers | its middle |
| `wedge` | a ramp: flat below, full height at +Y and nothing at -Y, so with `turn=0` one walks up towards +Y | the middle of the box around it |
| `cone` | a cone with its round base below and its tip above | the middle of the box around it |
| `prism` | a standing shape with `sides=6` flat sides, from 3 to 16: a triangle, a hexagon, an octagon; one of its corners points to +Y. Client 7.048 and later | the middle |
| `corner` | two walls that meet at an angle, [below](#corners). Client 7.048 and later | the middle of the box around it |
| `decal` | the `picture` on the surfaces of all visible parts in its box, as seen from its +Z; it stops nothing | the middle of that box |

| Named value | Default | Meaning |
| --- | --- | --- |
| `at` | `0,0,0` | the place |
| `turn` | `0` | the turn |
| `size` | `1` | the size in meters, for a model what its own size is multiplied with; one number, or one for each axis |
| `color` | `#ffffff` | what the colors of the part are multiplied with |
| `visible` | `yes` | `no` hides the part |
| `solid` | `yes` | `no` lets everything pass through |
| `hitgroup` | `parts` | the group by which the part stops others or goes through them, see [Groups that go through each other](../3d/map-land-and-physics.md#groups-that-go-through-each-other) |
| `light` | `0` | how many meters far the part shines, in its own color; it works on parts that move too |
| `lightpower` | `1` | how bright it shines |
| `lightcone` | `0` | the cone in degrees in which it shines, down with a turn of 0; `0` is all around |
| `lightshadows` | `no` | `yes`: what is in the cone throws shadows |
| `particles` | none | what comes out of the part, also out of an invisible one: `fire`, `smoke`, `sparks`, `magic`, `bubbles`, `leaves`, `snow` or `rain`. Leaves, snow and rain fall from the top of the part to its bottom, so a large invisible box is the weather; `color` colors them |
| `particlerate` | `1` | how many times the usual number; a part has at most 1500 at a time |
| `particlesize` | `1` | how many times the usual size |
| `trail` | `0` | how many seconds the band behind the part stays while it moves, up to 10 |
| `trailcolor` | the color of the part | the color of that band |
| `shown` | `yes` | `no` hides the part from all players until a script [shows it to some](../3d/map-parts.md#parts-for-chosen-players); clients do not get it |
| `cutaway` | `yes` | `no` keeps the part whole when the map has `cutaway=` in its `settings` |
| `sound` | none | a `.wav` file the part plays over and over; it gets louder the nearer the player is |
| `soundradius` | `20` | how many meters far the sound is heard |
| `soundvolume` | `1` | how loud it is, from 0 to 1 |
| `label`, `labelcolor` | none, `#ffffff` | a text above the part, one line of at most 200 characters, and its color |
| `prompt`, `promptkey`, `promptreach` | none, `E`, `3` | what a player near the part can do with it, one line of at most 60 characters, the key for it (a letter or a digit) and from how many meters away; its script gets `onPrompt3d()` |
| `mass` | `0` | kilograms; above 0 the part falls and can be pushed, see [Physics](../3d/map-land-and-physics.md#physics) |
| `grab` | `no` | `yes` lets players with a headset take the part into a hand, without a script (client 7.048 and later); its script gets `onPlayerGrabs3d(hand)` and `onPlayerDrops3d(hand)`, see [Taking parts](../3d/vr-server.md#taking-parts) |
| `gripat`, `gripturn` | as it was to the hand | where the part is in the hand that takes it, `x,y,z` in meters from the grip (X right, Y ahead, Z up), and how it is turned there, in degrees |
| `drive`, `drivepower` | `0`, `8` | for a part with a mass that players drive: its top speed in meters a second, and how fast it gets faster, in meters a second each second; see [Seats and vehicles](../3d/map-players.md#seats-and-vehicles) |
| `driving` | as the map says | who moves the part while a player drives it: `driver`, `server` or `unchecked`; see [Who moves a vehicle](../3d/map-players.md#who-moves-a-vehicle) |
| `movedby` | as the map says | who moves a part with a mass that nobody drives: `player`, `server` or `unchecked`; see [Who moves a loose part](../3d/map-players.md#who-moves-a-loose-part) |
| `material` | none, a model has its own | what the part is made of; on a model it lies over the pictures of the model: `wood`, `brick`, `grass`, `metal`, `glass`, `neon` or `water`, which nobody stands on without a `solid=yes`: in a box or cylinder of it that is deeper than 1.2 meters players swim, and parts lighter than water float; `color` still colors it, and bricks and planks keep their size however large the part is |
| `picture` | none | a `.png` file on every side of the part; its see-through places are holes, so a `plane` with one is a poster, a sign or a stain on a wall |
| `picturesize` | `0` | how many meters the picture covers before it begins again, for floors and walls; `0` puts it once over every side |
| `shader` | none | a [shader](#shaders) of the map that the part is drawn with |
| `materials` | none | what a model changes on the [materials](#materials-of-a-model) of its file |
| `animation` | none | the animation of a GLB model that plays over and over |
| `holds` | `no` | with `yes` the animation plays once and stays at its end, such as a lid that opens |
| `group` | none | the group the part belongs to, such as `village/house_1`; a `/` stands between a group and one inside of it |
| `class` | none | a class of the server that the part joins |
| `my.<name>` | none | a value of your own for scripts, such as `my.isRoad=yes my.speed=12 my.owner="Bob"`, [below](#values-of-your-own) |

Players are not sent `group`, `class` and scripts; they are for the server.

A part can have a script of its own, as a block like the one of an [NPC](apx-levels.md#names-and-classes-of-npcs):

```
box lift at=0,5,0.1 size=2,2,0.2 group=tower/inside:
	function onCreated() { setTimer(3); }
	function onTimeout() {
	  this.up = !this.up;
	  this.move3d(this.x, this.y, this.up ? 4 : 0.1, 2.5);
	  setTimer(3);
	}
end
```

- `this` is the part, with the functions and properties of [Parts of 3D maps](../3d/map-parts.md). The script runs on the server.
- `class` lets many parts share one script. The part's own script comes first. When there is no such class, the part is there without it and the server says so to the staff who edit scripts.

### Values of your own
Whatever scripts have to know of a part can be written in the map. A value `my.speed=12` is `part.speed` in the scripts of the server and of the client:

```
box road size=8,60,0.2 my.isRoad=yes my.speed=12 my.owner="Bob"
```

```gs2
temp.road = find3d("road");
if (temp.road.isRoad) player.chat = "At most" SPC temp.road.speed;
```

- `yes` and `true` are `1`, `no` and `false` are `0`; everything else is the number or the text as it is written.
- A name has letters, digits and `_`, does not begin with a digit and is none that parts have already, such as `mass`. Write it in scripts with the same capital letters as in the map. A part has up to 32 of them, a text up to 200 characters.
- A script can change them on its side; `save3d` writes them as they are then. Players get the values of the map. What the script of the server changes stays on the server.
- Client 7.048 and later.

### Corners
`corner` is two walls of the same length that meet at their outer edges. Seen from above, with `turn=0`, one goes along +X and the other is turned from it toward +Y.

```
corner wall at=0,0,1.5 size=6,6,3 angle=120 thick=0.1 round=yes material=brick
```

| Named value | Default | Meaning |
| --- | --- | --- |
| `angle` | `90` | the degrees between the walls, from `15` to `165` |
| `thick` | `0.2` | how thick the walls are, as a share of their length, up to `0.5`; `0` for sheets without a thickness, seen from both sides |
| `round` | `no` | `yes` fills the inner corner with a curve |

The longer side seen from above is as long as `size` says. The angle is as written while `size` is the same along X and Y. Players and other parts can stand between the walls; a corner with a `mass` counts as filled there.

`prism` and `corner` are models with a name that says their shape, so scripts add them like other models: `add3d("*prism8.glb", x, y, z)`, `add3d("*corner_120_0.1_1.glb", x, y, z)` with the angle, the thickness and `1` for round.

## Hills
`terrain` is a piece of land with hills. They are made from a number, so the file stays small and every player sees the same ones.

```
terrain land seed=7 size=300,300,25 hill=60 flat=20
```

| Named value | Default | Meaning |
| --- | --- | --- |
| `seed` | `1` | a whole number; another one gives other hills |
| `size` | `200,200,20` | the size along X and Y and the height from the deepest valley to the highest hill |
| `hill` | `40` | how many meters a hill is wide, about |
| `flat` | 12% of the shorter side | how far around the middle the land is flat, `0` for hills there too |
| `at` | `0,0,0` | the flat middle of the land; valleys go down below it, up to three tenths of the height, so a lake can lie in them |
| `material` | `grass` | its steep places are earth |

`color`, `turn`, `visible`, `solid`, `group`, `class` and a script work as for parts; hills have no `mass`. A script finds the height of a place with [`ground3d`](../3d/map-parts.md#ground3dx-y).

## Blocks and land
Land of blocks or smooth ground that scripts change: one `block` line for each kind, one `blocks` line for the land. All values: [Blocks and land](../3d/map-land-and-physics.md#blocks-and-land).

```
block grass picture=grass_side.png top=grass_top.png
block stone color=#8c8f96
block glass color=#c8ecff70 seethrough=yes
blocks land at=0,0,0 size=160,160,56 ground=17 rise=26 hill=52 caves=0.45 seed=11 layers=grass,dirt,dirt,stone
```

## Shaders
`shader` holds GS2 functions that the graphics card runs for every point of a part, and any number of parts can use one:

```
shader glasswall tint=0.4,0.8,1 power=0.05:
	function shade(color, uv, screen) {
	  temp.edge = 1 - abs(dot(surfacenormal(), viewdir()));
	  return {color.rgb * this.tint + temp.edge, 0.3 + temp.edge};
	}
	function bend(place, normal) {
	  return place + normal * sin(place.z * 6 + timevar2 * 3) * this.power;
	}
end
box window at=0,8,2 size=3,0.3,3 shader=glasswall
```

`shade` gives the color of a point, and `bend`, which can be left out, moves the points of the part. Other named values are what the functions read as `this.`: one number, or up to four with commas. `image=file.png` is a picture for `imagetexel(uv)`, `image2` to `image4` are more of them, `imagemode=hard,repeat` (and `imagemode2` to `imagemode4`) says [how they are read](../reference/client-shaders.md#imagetexel), and with `lit=no` the parameter `color` is the bare color without light. A shader with a mistake is left out: the part is drawn as usual, and the server tells the staff who edit scripts the shader, the line in its block and the reason. Both can call other functions of the block. With `file=water.apshader` they come from a [shader file](apshader-files.md) instead and no block follows; the named values then replace those the file begins with. What the functions can use: [Shaders on parts of 3D maps](../reference/client-shaders.md#parts-of-3d-maps).

## Trees, bushes and rocks
Four models belong to the client, so a map needs no files for them: `*tree.glb` (5.4 meters high), `*pine.glb` (5.5), `*bush.glb` (1) and `*rock.glb` (0.9). They stand on the ground at `at`.

```
model oak file=*tree.glb at=12,30,0 turn=40 size=1.3
```

Players walk through leaves; only the trunk stops them.

## Characters

```
character hero file=hero.glb height=1.8 turn=0 idle=Idle walk=Walk_Loop run=Run_Loop walkspeed=1.8 runspeed=4.8 hand="mixamorig:RightHand"
character robot file=robot.glb
```

A `character` is a model players walk around with, and its first value is its name. Players begin with the first one of the map; scripts change it with [`player.character3d`](../3d/map-players.md#characters-and-their-animations). Characters have names of their own, so a part may be called the same. Only `file` is needed:

| Named value | Without it | Meaning |
| --- | --- | --- |
| `file` | | the `.glb` |
| `height` | the size in the file | how tall it is in meters |
| `turn` | `0` | degrees it is turned, for a model that looks another way |
| `idle`, `walk`, `run`, `jump`, `fall`, `swim`, `sit`, `crouch`, `sneak`, `hover`, `fly` | the usual names | the animations by their names in the file; case does not matter. Without `run` it walks and without `walk` it runs, for the others it stands; without `crouch` and `sneak`, for crouching still and on the way, the client bends the legs of the figure itself |
| `walkspeed`, `runspeed` | the animation runs as in the file | how many meters a second the model goes in these animations; they get slower and faster with the player then, from half to double, so that feet do not slide |
| `hand`, `lefthand`, `head`, `chest` | the usual names | the nodes on which [parts hang](../3d/map-players.md#players) |

`settings player=hero.glb` is the short form of a single character without other values.

### Bodies

From client 7.045 and the GameServer that belongs to it.

A character does not have to be a person. A car, a dragon, a spider, a ball or a bird says what its body is like on the same line:

```
character car file=car.glb body=own speed=20 sprint=1.8 jumpheight=0 crouches=no swims=no weight=900
character spider file=spider.glb body=own height=0.8 maxslope=80
character slime file=*ball.glb moves=roll speed=4 jumpheight=3
character dragon file=dragon.glb body=own flies=yes flyspeed=18 bank=40 idle=Rest fly=Glide head=skull chest=spine2
```

Without any of these values a character is the usual figure: 1.8 meters high and 0.35 to each side, whatever its model looks like.

| Named value | Without it | Meaning |
| --- | --- | --- |
| `body` | `own` when one of `radius`, `bodyheight`, `stepheight`, `maxslope`, `eyes`, `feet`, `wheels`, `moves`, `lean` or `bank` is there | `own`: what is left out is read from the model, its size, eyes, feet and wheels. `usual`: it is that of the usual figure |
| `radius`, `bodyheight` | from the model | the upright capsule that walls stop, in meters; the height is at least twice the radius. A model with hips and two legs is as slim as the usual figure of its height |
| `stepheight` | a quarter of the height | the highest step it climbs |
| `maxslope` | `50` | the steepest ground it stands on, in degrees up to 89 |
| `eyes` | the `head` of the model, else near the top | how high it sees and aims from, in meters |
| `crouchheight` | two thirds of the height | how high it is while it crouches |
| `speed`, `sprint`, `jumpheight`, `fallspeed`, `flyspeed`, `crouches`, `flies` | as the map says | how it goes: the settings of the map for this character alone |
| `swims` | `yes` | `no`: water does not carry it, it walks on the ground below |
| `weight` | `70` | how many kilograms it weighs on what it stands on |
| `moves` | `wheels` or `feet` when the model has those and no animation for walking, else `none` | what moves without an animation. `feet`: they stay on the ground and step by themselves, any number of them. `wheels`: they turn with the way, the front ones into curves. `roll`: the whole body rolls. `none`: nothing |
| `feet` | nodes named after a foot, paw or hoof, else the ends of what is called a leg | the nodes that are feet, as in `feet=foot1,foot2,foot3`; each bends with the two nodes above it |
| `wheels` | nodes named after a wheel or tire | the nodes that are wheels |
| `lean` | `1` with wheels or more than two feet, else `0` | how much of a slope the body leans into, from 0 to 1 |
| `bank` | `0` | how many degrees it leans into curves at most, up to 80 |

- `speed`, `sprint`, `jumpheight`, `fallspeed`, `flyspeed`, `crouches`, `crouchheight`, `flies`, `swims` and `weight` alone leave the rest of the shape as it is.
- A body of its own whose model goes below its origin, as one made around its middle, is raised onto the ground.
- Names of nodes with a space need quotation marks around the whole list.
- What hangs on a bone that the model does not have hangs where it would be on a figure of that height.
- Scripts change all values but `file` for one player with [`player.body3d`](../3d/map-players.md#bodies).

## Materials of a model

```
model car file=car.glb at=3,0,0 materials="Body:#c02020;Glass:#a0d0ff60;Sign:sign.png;Trim:#808080,metal=1,rough=0.3,glow=0"
```

`materials` paints a model anew without another file. Each entry is the name of a material in the file, a colon, and values with commas in any order; `;` stands between entries. Case does not matter in names, a material without an entry stays as it is, and an entry for one the file does not have changes nothing.

- `#RRGGBB` or `#RRGGBBAA` takes the place of its color, and is multiplied with its picture. With an alpha below `ff` it is see-through.
- A `.png` takes the place of its picture. Until the client has it, the material is drawn with the picture of the file.
- `metal` and `rough` go from 0 to 1, `glow` is how strongly the material shines by itself in its color.

The `color` of the part is multiplied with all of them.

## Reflections

With `reflections` metal, polished and wet surfaces show what is around them, since client 7.045: `0` is not at all and `1` as clearly as they can. A rough surface shows it blurred, a very rough one not.

```
settings title="Car hall" reflections=0.8 reflectat=12,-4,1.8
```

- Without `reflectat` they show the sky: its colors, the glow around the sun and the clouds. It is the drawn sky, also in a map with pictures of its own for the sky; there `reflectat` is better.
- `reflectat` is a place, and the surfaces show what is seen from it in all directions: walls, lamps, other parts, the pictures of the sky. Put it in the middle of the room, about as high as the eyes. The farther a surface is from it, the less its reflection fits.
- The six pictures are 128 pixels wide. After that one of them is taken again every half second, so what moves shows up to three seconds late; for a character on a wet floor use `mirror`.
- A map without `reflections` costs nothing. With it each pixel costs a little more, and with `reflectat` the map is drawn two more times a second, small.
- Parts with a shader do not reflect, nor does what `mirror` draws upside down. Where the graphics card cannot draw into a picture, the sky is shown instead.

Scripts change how strong it is with [`look3d("reflections", 0.4)`](../3d/map-parts.md#look3dname-value); the place stays that of the map.

## Other elements

| Element | Named values |
| --- | --- |
| `settings` | `title`; `fov`, the view across in degrees; `ambient`, the light everywhere, `#737373` without one; `fog`, the color of the fog, which begins `fogstart` meters away (0) and hides everything from `fogend` meters on (300); `glow`, how much the brightest places shine onto what is around them (`0.6`, `0` for not at all); `creases`, how much corners and the ground around things are darkened (`1`, `0` for not at all; computers only); for the sky of a map without a `sky` line `skycolor`, its color above, `horizon`, its color at the horizon (the fog's with a `fog`), and `clouds`, how much of it they cover (`0.45`, from `0` to `1`); `rain`, `snow`, `wind`, `windturn` and `lightning`, the [weather](../3d/map-parts.md#look3dname-value), none without them; `saturation`, `contrast`, `brightness` and `tint`, the [colors of the finished picture](../3d/map-parts.md#look3dname-value); `fly=yes` and `flyspeed`, whether and how fast players [fly](../3d/map-parts.md); `cutaway`, how many meters around the line from the camera to the character walls are open, so that the camera sees through them instead of moving in front of them (`0`, not at all), with `cutawayedge` (`0.12`), the width of its rim, and `cutawaycolor` (`#1A1410`); `mirror`, the height of a wet road or a polished floor: players and all parts with a `mass`, with what hangs on them, are drawn a second time upside down below it (none), and are seen where the ground is see-through; `gravity`, `9.81` without one; `reflections` and `reflectat`, what metal and wet surfaces [reflect](#reflections); `driving`, [who moves the vehicles](../3d/map-players.md#who-moves-a-vehicle), `driver` without one; `movedby`, [who moves the loose parts](../3d/map-players.md#who-moves-a-loose-part), `player` without one; `rewind`, how many seconds back at most a [shot](../3d/map-players.md#shots) counts where the player saw the target (`0.25`, from `0` for not at all to `1`); `vrteleport=no` for a map in which players with a headset cannot [jump from place to place](../3d/vr-server.md#jumping-from-place-to-place); how players walk, see [Players](../3d/map-players.md#players) |
| `sun` | `angle`, its height in degrees (`45`); `turn`, the side it stands on, `0` is along Y; `color`; `power` (`1`); `shadows=no` for none |
| `light` | `at`; `kind`, `point` or `spot`; `color`; `radius`, how far it reaches (`10`); `power` (`1`); for a spot `turn`, which shines straight down without one, and `angle`, its whole cone in degrees (`45`), and `shadows=yes` when what is in the cone throws shadows (the two nearest such lights do). The eight strongest lights near a part count for it |
| `sky` | none; five or six pictures as values: back (-Y), right (+X), front (+Y), left (-X), up and down, each as it is seen from inside. The lower edge of up joins the upper edge of front, the upper edge of down its lower edge |
| `joint` | `one` and `other`, the names of two solid parts, one of which has a mass; `kind`: `weld` (without one), `hinge`, `ball`, `rope` or `spring`; `at`, where it holds; `axis` of a hinge (`0,0,1`); `to`, the other end of a rope or spring, on the part `other`; `motor`, degrees a second, and `force`, how strong it is, for a hinge that turns by itself. See [Joints](../3d/map-land-and-physics.md#joints) |
| `spot` | `at` and `turn`: a named place. Players arrive at the one called `start`, else at the first one. `turn=0` looks along Y |
| `area` | `at`, the middle of its floor, and `size`: a named space |
| `nohit` | none; two groups as values, such as `nohit players doors`, that go through each other; at most 256 lines. See [Groups that go through each other](../3d/map-land-and-physics.md#groups-that-go-through-each-other) |

## GLB models

- A model holds its meshes, pictures, skeletons and animations in one file. The front of the model, +Z in the file, looks along Y.
- Pictures are PNG or JPEG inside the file.
- Files that keep parts elsewhere or are packed with Draco are not read.
- A mesh whose node has a name that begins with `col_` is not drawn; it is the shape clicks and rays meet.

A map has at most 20000 elements. When the file on the server changes, the next player who enters gets the new map, and so do all who are in it.

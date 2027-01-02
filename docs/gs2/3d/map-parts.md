# Parts of 3D maps (server)

Server scripts add, find, move, change and delete the parts of a [3D map](../formats/a3d-maps.md) while players are in it, and everybody in the map sees every change. Needs client 7.043 or newer and a GameServer that has it; see [versions](README.md#versions).

All of it is **server side**. Scripts after `//#CLIENTSIDE` have [functions of their own](map-clientside.md) for what only their player sees. Players, things in the hand, vehicles and building: [Players in 3D maps](map-players.md). Blocks, physics, joints and ragdolls: [Land and physics](map-land-and-physics.md). Shapes that scripts build: [Meshes](map-meshes.md). The short version of all of them: [3D maps on one page](maps-in-short.md).

## Contents

- [Which map a script works in](#which-map-a-script-works-in)
- [Functions that add and find parts](#functions-that-add-and-find-parts)
- [Functions of a part](#functions-of-a-part)
- [Properties of a part](#properties-of-a-part)
- [Values of your own](#values-of-your-own)
- [Scripts and classes on parts](#scripts-and-classes-on-parts)
- [Movement](#movement)
- [Walking](#walking)
- [How long changes last](#how-long-changes-last)

## Which map a script works in

The functions take the 3D map that is the **level of the script**. When the script's level is no 3D map, they take the level of the player who caused the event. Without a 3D map there, functions that give a part return `null`, and `near3d` returns an empty list.

**A database NPC** goes into the map with `warpto`. After that its timers and events work in the map, also while nobody is there:

```gs2
function onCreated() {
  this.warpto("harbor.a3d", 0, 0);
  setTimer(1);
}
function onTimeout() {
  temp.boat = find3d("boat_1");
  if (temp.boat != null) temp.boat.move3d(-4.2, 40, -0.6, 10);
}
```

- `warpto` gives `false` when the map is not found or cannot be read. The reason is in the server's log.
- Begin in `onTimeout`, `onPlayerEnters` or `onNpcWarped`, not in the lines right after `warpto`: the event that runs keeps the level it began with.
- The NPC gets `onPlayerEnters` and `onPlayerLeaves` for players in the 3D map. `level.players` lists them.

**An NPC made by a script**: `findlevel("harbor.a3d").putnpc2(0, 0, script)` puts an NPC with that script into the map. It is gone when the server unloads the map, and its timers wait while nobody is there (server option `holdidlelevelnpcs`).

**A weapon** has no level of its own. Its server side works in the map of its player, when the player is in the 3D view:

```gs2
function onActionServerSide(action) {
  if (action != "lamp" || !player.isstaff) return;
  temp.lamp = addball3d(0, 0, 3, 0.5);
  if (temp.lamp != null) temp.lamp.color = "#ffe08a";
}
```

**Name a map by its file name alone** in `warpto`, `findlevel`, `player.enable3d` and the option `g3dscene`. `levels/harbor.a3d` leads to the same map as `harbor.a3d`. Only when two folders have a map of the same name, the folder tells them apart.

Players enter with [`player.enable3d("harbor.a3d")`](scenes-and-assets.md#switching-to-the-3d-view) and leave with `player.disable3d()`.

## Functions that add and find parts

Places are in meters: X to the right, Y to the front, Z up. A number that is left out counts as 0, and a text that is no number as -1. Places end at 100000 in every direction.

### add3d(file, x, y, z)
Adds a model with its origin at the place. Gives the part.

```gs2
temp.tree = add3d("tree.glb", 4, 10, 0);
if (temp.tree != null) temp.tree.turnz = 45;
```

- The file has to end in `.glb`, `.3ds`, `.dts` or `.dif`; for any other name the result is `null`.
- The result is also `null` when the server does not find the file.
- Folders of models need a `file` line in `config/foldersconfig.txt`, such as `file 3d/*.glb`.

### addbox3d(x, y, z, sizex, sizey, sizez)
Adds a box with its middle at the place. Gives the part.

```gs2
temp.crate = addbox3d(0, 5, 0.5, 1);          // 1 meter in every direction, standing on the ground
temp.wall  = addbox3d(0, 9, 1.5, 8, 0.3, 3);
```

- One size counts for all three directions; without a size it is 1. A direction that is left out takes the first size.
- A size of 0 or less becomes 0.001.

### addball3d(x, y, z, sizex, sizey, sizez)
Adds a ball; with three sizes an egg. The sizes are the whole width, not the radius. The rest is as in `addbox3d`.

```gs2
temp.moon = addball3d(0, 5, 3, 2);
if (temp.moon != null) temp.moon.color = "#ffe08a";
```

### addcylinder3d(x, y, z, sizex, sizey, sizez)
Adds a cylinder that stands upright: `sizex` and `sizey` are its width, `sizez` its height. The rest is as in `addbox3d`.

```gs2
addcylinder3d(3, 5, 2, 0.4, 0.4, 4);          // a post 4 meters high
```

### addplane3d(x, y, z, sizex, sizey)
Adds a flat piece that lies on its back, without a thickness. With one size it is a square.

```gs2
temp.carpet = addplane3d(0, 5, 0.02, 3, 6);
temp.carpet.color = "#a03040";
```

Put it a little above the ground. Two surfaces at the same height flicker.

### addwedge3d(x, y, z, sizex, sizey, sizez)
Adds a ramp: flat below, `sizez` high at its +Y side and nothing at its -Y side. The place is the middle of the box around it. The rest is as in `addbox3d`.

```gs2
temp.ramp = addwedge3d(0, 8, 1, 3, 6, 2);     // goes up 2 meters to the front
if (temp.ramp != null) temp.ramp.turnz = 180; // now it goes up to the back
```

### addcone3d(x, y, z, sizex, sizey, sizez)
Adds a cone that stands upright with its tip above. The place is the middle of the box around it. The rest is as in `addbox3d`.

```gs2
addcone3d(6, 5, 3, 3, 3, 2);                  // a roof from 2 to 4 meters
```

### adddecal3d(picture, x, y, z, size, normalx, normaly, normalz)
Puts a picture on the surfaces around a place, for bullet holes, blood, scorch marks, road lines and posters: it follows walls, corners, slopes and models. `picture` is a `.png` file, `size` its width and height in meters, `1` without it. The last three say where the surface looks, as `ray3d` gives it; without them the picture lies on the ground.

```gs2
temp.hit = ray3d(x, y, z, tox, toy, toz);
if (temp.hit != null) temp.mark = adddecal3d("hole.png", temp.hit.x, temp.hit.y, temp.hit.z, 0.3, temp.hit.normalx, temp.hit.normaly, temp.hit.normalz);
```

The result is a part with the `kind` `decal`: it can be moved, turned, colored, hung on another part and deleted, and it never stops anything. It lies on all visible parts in its box, `sizez` is how deep that box is. `null` is for a file that is no `.png`, or a full map. It needs GameServer 1.0.167 and client 7.043 or newer.

### find3d(name)
Gives the part with that name, in any case of the letters, or `null`. A part that a script added is found after the script gave it a [name](#properties-of-a-part).

```gs2
temp.door = find3d("door");
if (temp.door == null) return;
```

### group3d(name)
Gives a list of the parts of a group, in any case of the letters. The parts of the groups inside of it are in the list as well: `group3d("village")` has those of `village` and of `village/house_1`. The list is empty when there is no such group. The map file says which group a part is in (`group=village/house_1`).

```gs2
for (temp.part : group3d("village/house_1")) temp.part.color = "#808080";
```

### findspot3d(name) and findarea3d(name)
Give a `spot` or an `area` of the map file, or `null`. A spot has `name`, `x`, `y`, `z` and `turn`. An area has `name`, `x`, `y`, `sizex`, `sizey`, `sizez` and `z`, which is its floor. Changing these values changes nothing in the map.

```gs2
temp.shop = findarea3d("shop");
if (temp.shop != null) addball3d(temp.shop.x, temp.shop.y, temp.shop.z + 1, 0.5);
```

### near3d(x, y, z, radius)
Gives a list of the parts whose place is at most `radius` meters away, the nearest first. The list is empty when there are none and for a radius below 0.

```gs2
for (temp.part : near3d(0, 10, 0, 5)) {
  if (temp.part.kind == "ball") temp.part.destroy();
}
```

The place of a part is its middle, for a model its origin. A large ground plane is therefore found only near its middle. Parts of the map file and parts of scripts are both in the list.

### ray3d(x, y, z, tox, toy, toz)
Gives the first solid part on the straight line between two places, or `null` when nothing is in the way. The result has `part`, the place `x`, `y`, `z` where the line meets its surface, the direction `normalx`, `normaly`, `normalz` this surface faces, and `distance` in meters.

```gs2
temp.hit = ray3d(0, 5, 50, 0, 5, -50);        // what is the ground here?
if (temp.hit != null) addbox3d(0, 5, temp.hit.z + 0.5, 1);
```

- A line that begins inside of a part does not meet that part.
- Of models only `.glb` files are met: their `col_` meshes, or everything when they have none.

### sweepball3d(x, y, z, tox, toy, toz, radius, group)

From client 7.045 and the GameServer that belongs to it.

Moves a ball in thought from one place to another and gives the first solid part it meets, or `null` when nothing is in the way: for thrown things, thick shots and whether something has room. The result has `part`; `x`, `y`, `z`, where the middle of the ball is then; `hitx`, `hity`, `hitz`, where it touches; `normalx`, `normaly`, `normalz`, the direction the surface faces there; and `distance`, how far the ball came.

```gs2
temp.hit = sweepball3d(x, y, z + 1, x, y + 20, z + 1, 0.3);
if (temp.hit != null) burst3d("sparks", temp.hit.hitx, temp.hit.hity, temp.hit.hitz);
```

- A part the ball is in from the beginning counts too: `distance` and the normal are 0. With the same place twice it tells what is there.
- With a `group` it goes through all parts [that group goes through](map-land-and-physics.md#groups-that-go-through-each-other); without one every solid part stops it.
- A way is at most 200 meters long, longer ones end there. A radius or side is from 0.01 to 50 meters. Players are not met, as with `ray3d`.

### sweepbox3d(x, y, z, tox, toy, toz, sizex, sizey, sizez, turnz, group)

From client 7.045 and the GameServer that belongs to it.

The same with a box around its middle, turned by `turnz` degrees. One size counts for all sides. `sweepbox3d(x, y, z + 1, x, y, z + 1, 2, 4, 2) == null` tells whether a car has room there.

### ground3d(x, y)
Gives the height of the highest solid part at a place, or `null` when there is none: the place for something that is to stand on [hills](../formats/a3d-maps.md#hills). With a third number it is the highest one below that height, for a floor under a roof.

```gs2
temp.x = random(-80, 80);
temp.y = random(-80, 80);
add3d("*tree.glb", temp.x, temp.y, ground3d(temp.x, temp.y));
```

Files whose name begins with `*` are [models of the client](../formats/a3d-maps.md#trees-bushes-and-rocks).

### burst3d(kind, x, y, z, size, color)
Lets particles fly off from a place once, for everybody in the map. The kinds are those of `part.particles`; without the last two they have their usual size and color. The result is `false` for an unknown kind.

```gs2
burst3d("fire", part.x, part.y, part.z, 4);
burst3d("magic", part.x, part.y, part.z, 2, "#80ff80");
```

### shake3d(x, y, z, power, seconds, radius)
Shakes the camera of everybody in the map, the more the nearer they are. A `power` of `1`, used when it is left out, is a heavy explosion, and `5` the most. It gets weaker until `seconds` (`0.5`) are over and is felt `radius` meters far (`30`).

```gs2
burst3d("fire", this.x, this.y, this.z, 4);
shake3d(this.x, this.y, this.z, 0.8, 0.6, 25);
```

### playsound3d(file, x, y, z, radius, volume)
Lets everybody in the map hear a `.wav` file once, from that place. Without the last two it is heard 30 meters far, at full volume. Clients get the file from the server by themselves; the first time it can come a moment late.

```gs2
playsound3d("bell.wav", this.x, this.y, this.z, 50);
```

### save3d(group)
Gives the parts of a group as text, without a group all parts of the map: something to keep in a string, a file or a database. Classes, scripts and values of your own are not in it, nor what a part hangs on: such a part is written with the place it has at that moment.

### load3d(text, x, y, z)
Adds the parts of such a text and gives the list of them, or `null` when the text is damaged. With three numbers they are moved that far, so one text can be a house that is put up in many places. A part whose name is in the map already comes without a name, and a model whose file the server does not have is left out.

```gs2
server.savestring("house_" @ player.account, save3d("house_" @ player.account));
temp.parts = load3d(server.loadstring("house_" @ player.account), 40, 0, 0);
```

### look3d(name, value)
Changes the light or the sky for everybody in the map, those who come later too. Without a value it gives the present one. The result of a change is `false` when the name does not exist or the value does not fit.

| Name | Without a value of the map |
| --- | --- |
| `sunangle`, `sunturn` | `45`, `0`: height and side of the sun in degrees |
| `suncolor`, `sunpower` | `#FFFFFF`, `1` |
| `ambient` | `#737373`: the light everywhere |
| `fog`, `fogstart`, `fogend` | no fog; `0` and `300` meters |
| `skycolor`, `horizon`, `clouds` | they follow the sun; `0.45` |
| `rain`, `snow` | `0`: how strongly it rains or snows, up to `3`; not below roofs |
| `wind`, `windturn` | `0`, `0`: how fast the wind blows rain, snow, [cloth and hair](#cloth-and-hair) in meters a second, up to `50`, and where to in degrees |
| `lightning` | `0`: how often lightning lights up the map in a minute, up to `60`; the thunder is a `playsound3d` of yours |
| `saturation` | `1`: how strong the colors of the picture are; `0` is gray, up to `4` |
| `contrast` | `1`: how far light and dark are apart, up to `4` |
| `brightness` | `1`: how bright the picture is, up to `4` |
| `tint` | `#FFFFFF`: the color the picture is multiplied with; with `saturation` 0 it gives a picture in one color |
| `fov` | the `fov` of the map: the view across in degrees, from `1` to `179`; a small one in a client script is a zoom |
| `sky` | the `sky` of the map: five or six picture files with commas between them, as in the map file |
| `glow` | `0.6` |
| `creases` | `1`: how much corners and the ground around things are darkened, on computers only |
| `reflections` | `0`: how much metal, polished and wet surfaces reflect the sky, or the pictures of the map's [`reflectat`](../formats/a3d-maps.md#reflections), up to `1` (client 7.045) |
| `cutaway` | how many meters around the line from the camera to the character walls are open, so that the camera sees through them; `0`, as without it, is not at all and the camera moves in front of the wall |
| `cutawayedge`, `cutawaycolor` | `0.12`, `#1A1410`: how wide the rim of that hole is, and its color |

```gs2
look3d("fog", "#8090a0");
look3d("fogend", 60);
look3d("fog", "");          // back to what the map says
```

### shader3d(shader, name, value)
Changes a value that the functions of a [shader of the map](../formats/a3d-maps.md#shaders) read as `this.`, for every part drawn with it and for everybody in the map: a number, or an array with as many numbers as the value has in the map. It returns whether that worked. Without `value` it gives the present one, or `null`.

```gs2
shader3d("glasswall", "power", 0.2);
shader3d("glasswall", "tint", {1, 0.3, 0.3});
```

### timeofday3d(hour)
Gives the map the light of an hour, from `0` to `24`: the sun rises at 6 on the side of +X, stands highest at 12 and sets at 18; at night there is a moon. It sets the sun, the ambient light and the color of the sky with [`look3d`](#look3dname-value). A day of 24 minutes:

```gs2
function onCreated() onTimeout();
function onTimeout() {
  this.hour = (this.hour + 1 / 60) % 24;
  timeofday3d(this.hour);
  setTimer(1);
}
```

### When a part cannot be added
The functions that add a part give `null` when the script has no 3D map and when the map has 20000 parts. Check the result when you go on working with it.

## Functions of a part

On a part that was deleted, all of them do nothing.

| Function | Result | What it does |
| --- | --- | --- |
| `move3d(x, y, z, seconds, ease)` | none | Moves the part to a place. Without `seconds` it is there at once; `ease` is the [course](#how-a-part-gets-faster-and-slower) |
| `lookat3d(x, y, z, seconds, ease)` | none | Turns the front of the part (+Y) to a place, the short way round. Give the part's own `z` to keep a figure upright: `part.lookat3d(p.x, p.y, part.z, 0.2)`. GameServer 1.0.165 or newer |
| `clone3d(x, y, z)` | the new part, `null` when the map is full | Adds a part that is like this one, with its script and the class of the map file but without its name, values of your own and classes joined later; at the same place without numbers. GameServer 1.0.165 or newer |
| `walk3d(x, y, z, speed, animation, swims)` | `true`, `false` when there is no way | Lets the part [walk](#walking) to a place, around what is in the way |
| `animate3d(animation)` | whether the model has it | Plays an animation of a GLB model once, then goes on with `animation`. **`onAnimationEnds3d(animation)`** runs on the part at the end; another `animate3d` before that takes its place, and only the last one ends with the event |
| `stopwalk3d()` | whether it walked | Lets it stand still where it is |
| `turn3d(turnx, turny, turnz, seconds, ease)` | none | Turns the part to three angles in degrees. Without `seconds` at once |
| `resize3d(size)`, `resize3d(x, y, z)` | none | Gives the part a size, at once. With two numbers the first counts for all directions |
| `push3d(x, y, z)` | none | Adds to the speed of a part with a mass, in meters a second |
| `attach3d(holder, x, y, z, turnx, turny, turnz, bone)` | `true` when it hangs | Hangs the part on a player or on another part, see [Things in the hand](map-players.md#things-in-the-hand) |
| `detach3d()` | `true` when it hung on something | Leaves the part where it is |
| `give3d(player)` | `true` when the player's client got it | Lets the client of a player move the part, see [Who moves a loose part](map-players.md#who-moves-a-loose-part) |
| `take3d()` | `true` when a client moved it | Lets the server move the part, for three seconds also when players push it |
| `destroy()` | `true` when the part was there | Takes the part out of the map |
| `objecttype()` | `TPart3D` | The kind of object |

```gs2
temp.lift = find3d("lift");
temp.lift.move3d(13, -2.8, 5.9, 5);     // up in 5 seconds
temp.sails = find3d("sails");
temp.sails.turn3d(0, 90, 0, 2);         // a quarter around Y in 2 seconds
temp.ball = find3d("beacon");
temp.ball.resize3d(2);                  // 2 meters
temp.ball.destroy();
```

- `seconds` goes from 0 to 3600; numbers outside are changed to the nearest of these.
- Numbers that are left out are 0: `move3d(5)` moves the part to `5, 0, 0`. To change one direction, use a property (`part.x = 5`) or give the others as they are (`part.move3d(part.x, part.y, 4, 2)`).

### How a part gets faster and slower

`move3d`, `turn3d` and `lookat3d` take a course as the last value. Without it the part has the same speed all the way.

| `ease` | What the part does |
|---|---|
| `"in"` | begins slowly |
| `"out"` | ends slowly |
| `"smooth"` | begins and ends slowly |
| `"bounce"` | bounces at the end like a ball that falls |
| `"spring"` | goes a little too far and comes back |

```gs2
part.move3d(part.x, part.y, 8, 3, "smooth");   // a lift
door.turn3d(0, 0, 90, 0.6, "spring");          // a door that swings
```

It needs GameServer 1.0.166 and client 7.043 or newer. An older client moves the part at the same speed all the way and arrives at the same time.

## Properties of a part

A change is sent to everybody at once.

| Property | Write | Value | With a wrong value | Example |
| --- | --- | --- | --- | --- |
| `x`, `y`, `z` | yes | the place in meters | a text that is no number counts as -1 | `part.z += 2;` |
| `turnx`, `turny`, `turnz` | yes | the turn around each axis in degrees; `turnz` turns on the ground | a text that is no number counts as -1 | `part.turnz = 90;` |
| `sizex`, `sizey`, `sizez` | yes | the size in meters; for a model what its own size is multiplied with | 0 or less becomes 0.001 | `part.sizez = 4;` |
| `color` | yes | `#RRGGBB`, or `#RRGGBBAA` for a see-through part (`00` cannot be seen, `ff` is solid). A model's own colors are multiplied with it | nothing changes | `part.color = "#4060c080";` |
| `visible` | yes | whether the part is drawn | | `part.visible = false;` |
| `solid` | yes | whether the part stops what runs into it, see [Physics](map-land-and-physics.md#physics) | | `part.solid = false;` |
| `hitgroup` | yes | the [group](map-land-and-physics.md#groups-that-go-through-each-other) by which it stops others or goes through them | `parts` without a change | `part.hitgroup = "doors";` |
| `light` | yes | how many meters far the part shines, in its own color, also while it moves | `0` for not at all | `part.light = 8;` |
| `lightpower` | yes | how bright it shines | `1` without a change | `part.lightpower = 2;` |
| `lightcone` | yes | the cone in degrees in which the part shines, straight down with a turn of 0; it turns with the part | `0`, all around | `part.lightcone = 50;` |
| `lightshadows` | yes | whether what is in that cone throws shadows; the two nearest lamps with shadows have them | `false` | `part.lightshadows = true;` |
| `particles` | yes | what comes out of the part, also out of an invisible one: `fire`, `smoke`, `sparks`, `magic`, `bubbles`, `leaves`, `snow` or `rain` | `""` for none; leaves, snow and rain fall from the top of the part to its bottom | `part.particles = "fire";` |
| `particlerate` | yes | how many times the usual number | `1` without a change, at most 1500 at a time for a part | `part.particlerate = 0.5;` |
| `particlesize` | yes | how many times the usual size | `1` without a change | `part.particlesize = 3;` |
| `picture` | yes | a `.png` file on every side of the part; see-through places are holes | empty for none | `part.picture = "poster.png";` |
| `picturesize` | yes | how many meters the picture covers before it begins again; set it after `picture` | `0` for once over every side | `part.picturesize = 2;` |
| `shader` | yes | the [shader of the map](../formats/a3d-maps.md#shaders) it is drawn with | empty for none | `part.shader = "glasswall";` |
| `trail` | yes | how many seconds the band behind the part stays while it moves | `0` for none, up to `10` | `part.trail = 0.3;` |
| `trailcolor` | yes | the color of that band | empty for the color of the part | `part.trailcolor = "#80C0FF";` |
| `cutaway` | yes | whether the camera may look through the part in maps with `cutaway` | `true` without a change | `part.cutaway = false;` |
| `sound` | yes | a `.wav` file it plays over and over, louder the nearer a player is; of several parts with the same file the loudest is heard | `""` for none | `part.sound = "fire.wav";` |
| `soundradius` | yes | how many meters far the sound is heard | `20` without a change | `part.soundradius = 8;` |
| `soundvolume` | yes | how loud it is | `0` to `1` | `part.soundvolume = 0.5;` |
| `label` | yes | a text above the part, seen from up to 40 meters away when nothing hides it | one line of at most 200 characters, `""` for none | `part.label = "Shop";` |
| `labelcolor` | yes | the color of that text | any other text than `#RRGGBB` changes nothing | `part.labelcolor = "#ffd040";` |
| `drive`, `drivepower` | yes | top speed of a part that players drive, and how fast it gets faster, see [Seats and vehicles](map-players.md#seats-and-vehicles) | from `0` to `200`; `0` and `8` without a change | `part.drive = 20;` |
| `driving` | yes | who moves the part while a player drives it, see [Who moves a vehicle](map-players.md#who-moves-a-vehicle) | `driver`, `server` or `unchecked`; empty as the map says | `part.driving = "server";` |
| `movedby` | yes | who moves the part while it falls, rolls or is pushed and nobody drives it, see [Who moves a loose part](map-players.md#who-moves-a-loose-part) | `player`, `server` or `unchecked`; empty as the map says | `part.movedby = "server";` |
| `mover` | no | the player whose client moves the part now, `null` while the server does | | `if (part.mover == player) part.color = "#40ff40";` |
| `steerx`, `steery` | no | what the player who drives the part does: to the right (`steerx`) and ahead (`steery`), for brake lights or the sound of an engine | from `-1` to `1`; `0` without a driver | `if (part.steery < 0) lamp.light = 6;` |
| `mass` | yes | kilograms; above 0 the part falls and can be pushed, see [Physics](map-land-and-physics.md#physics) | below 0 counts as 0 | `part.mass = 10;` |
| `grab` | yes | whether players with a headset can take the part into a hand, see [Taking parts](vr-server.md#taking-parts) | `true` or `false` | `part.grab = true;` |
| `gripat`, `gripturn` | yes | where the part is in the hand that takes it, in meters, and how it is turned there, in degrees | `"x,y,z"`; `""` for as it was to the hand | `part.gripturn = "0,0,90";` |
| `speedx`, `speedy`, `speedz` | yes | the speed in meters a second; 0 without a mass | nothing changes without a mass | `part.speedz = 6;` |
| `material` | yes | what the part is made of; on a model it lies over the model's own pictures, so a hill made elsewhere gets grass with `grass`: `wood`, `brick`, `grass`, `metal`, `glass`, `neon`, `water`, or `""` | any other text means its color alone, or the model's own materials | `part.material = "brick";` |
| `materials` | yes | what a model changes on the materials of its file: colors, pictures, shine, see [Materials of a model](../formats/a3d-maps.md#materials-of-a-model) | `""` for nothing; materials the file does not have change nothing | `part.materials = "Body:#c02020;Sign:sign.png";` |
| `animation` | yes | the animation of a GLB model, `""` for none; case does not matter. It plays over and over, unless the [file says something else](#how-an-animation-ends) | the model stands still | `part.animation = "wave";` |
| `holds` | yes | whether `animation` plays once and stays at its end; set `animation` to another one, such as `close`, to go on | `false` without a change | `lid.holds = true;` |
| `holder3d` | no | the player or the part this part hangs on, `null` for none | | `if (part.holder3d == player) part.detach3d();` |
| `exists` | no | whether the part is still in the map | | `if (!this.block.exists) return;` |
| `kind` | no | `model`, `box`, `ball`, `cylinder`, `plane`, `wedge`, `cone` or `decal`; `prism` and `corner` are a `model` | | `if (part.kind == "box") count++;` |
| `file` | no | the file of a model, `""` for a shape | | `echo(part.file);` |
| `name` | yes | the name by which `find3d` finds the part, `""` for none | a name another part has changes nothing | `part.name = "crate_1";` |
| `group` | yes | the group the part belongs to, `""` for none | | `part.group = "forest";` |
| `level` | no | the level of the map the part is in | | `part.level.players` |

- The turns count against the clock, seen from the positive end of the axis: first around X, then Y, then Z, each around the fixed axis of the world. With `turn=0` a model looks along Y.
- On a deleted part numbers of place and turn are 0, sizes 1, texts empty, the color `#ffffff`, and writing does nothing.

### Parts for chosen players

From client 7.045 and the GameServer that belongs to it.

A part can be there for some players only: the door of a quest, a trail to follow, the marks of a team. The clients of the others never get it, nor its scripts or changes, so nobody can find it with a changed client.

| Function | What it does |
| --- | --- |
| `part.hide3d(players)` | hides the part from a player, or from an array of players or accounts; without players from everybody, also those who come later |
| `part.show3d(players)` | shows it to them; without players to everybody |
| `part.shown3d(player)` | whether the player gets the part; without a player whether those do of whom no script said something else |
| `hidegroup3d(group, players)`, `showgroup3d(group, players)` | the same for all parts that are in a group now; they give how many it were |

```gs2
function onQuestDone() {
  temp.door = find3d("door");
  temp.door.hide3d(player);
  showgroup3d("treasure", player);
}
```

- A part with `shown=no` in the map file is hidden from everybody at first.
- A rule for a player counts until a call without players, also when the player leaves the map and comes back. An account that is not in the map can be named too.
- What hangs on a hidden part is hidden with it.
- The player walks through a hidden part, and so does a vehicle the player drives; for all others it is as solid as before. Clicks, prompts, building and `player.aim3d` do not find it. A part that is not solid still gives `onPlayerEnter3d`, so a trap can be hidden from everybody.
- `ray3d` and `find3d` of the server find all parts. To stop drawing a part that clients may know about, `visible` is enough.

### What clients share

From client 7.045 and the GameServer that belongs to it.

Scripts of the client [share values and signals](map-client-character.md#values-and-signals-for-the-others) with the other players of the map. The server passes them on and can read them. **The client can say anything**: use them for looks and hints, never for money, damage or rights.

| Function | What it does |
| --- | --- |
| `player.fromclient3d(name)` | the value the player's own client shares under a name, or `null`; without a name an array of the names |
| `sharing3d(allowed, names)` | for all clients in the map: `sharing3d(false)` ends sharing, `sharing3d(true, "mood,aim")` allows these names alone, `sharing3d(true)` allows all. Values under other names go at once |

| Event in scripts of the map | When |
| --- | --- |
| `onPlayerShares3d(key, value)` | the client of `player` shares something new; `value` is an empty text when it ended |
| `onPlayerSignals3d(key, value)` | the client of `player` sent a signal |

```gs2
function onPlayerSignals3d(key, value) {
  if (key == "wave") this.chat = player.nick @ " waves";
}
```

In the `settings` line of the map `share=no` switches it off and `sharenames="mood,aim"` allows these names alone.

### How an animation ends

A `.glb` file can say what comes after the end of each of its animations, in the `extras` of the animation. It counts for `animation` of a part:

| Name | Value |
|---|---|
| `loop` | `"loop"`: it begins again, as without `extras`. `"once"`: the model goes back to its pose at rest. `"hold"`: the model stays as it is at the end, as with `holds` |
| `length` | how many seconds one round takes, when that is longer than the last key |

```json
"animations": [{ "name": "open", "extras": { "loop": "hold", "length": 1.5 }, "channels": [], "samplers": [] }]
```

`holds=yes` of the part is stronger than the file, and `animate3d` always plays an animation once. Characters repeat their walk, run and other movements whatever `loop` says.

### Cloth and hair

Bones of capes, hair, hoods, tails and flags swing after the animation, with the movement of the model, the wind and the gravity. A `.glb` file says which in the `extras` of a node. It counts for that bone and all bones below it:

```json
"nodes": [{ "name": "cape1", "extras": { "spring": { "stiffness": 0.3, "drag": 0.4, "gravity": 0.5, "wind": 1, "radius": 0.03, "collide": true } } }]
```

| Name | Value |
|---|---|
| `stiffness` | `0.3`: how hard the bone goes back to where the animation has it, from 0 to 1 |
| `drag` | `0.4`: how fast its swinging dies down, from 0 to 1 |
| `gravity` | `0.5`: its share of the gravity, from 0 to 2 |
| `wind` | `1`: its share of the wind and of the air it moves through, from 0 to 2 |
| `radius` | `0.03`: how thick it is where it meets the body, in units of the file, from 0 to 1 |
| `collide` | `true`: whether it stays outside of the body |
| `tip` | where the bone ends, as three numbers in its own coordinates; for the last bone of a chain. Without it the bone is as long as the one before it. Counts for this bone only |

- What is left out is as for the bone above, and as in the table for the first one. Numbers outside of the range become the nearest one in it.
- `"spring": true` takes all values from above or from the table, and `"spring": false` ends the swinging: that bone and those below it only follow.
- What a player wears with `attach3d`, such as a cape on `chest`, swings with the player and stays outside of the player's body.
- The wind is that of `look3d`, in gusts. How deep a bone lies in the body while the model stands stays allowed, so hair on a head is not pushed off it.
- Every client works the swinging out for itself. Rays, clicks and players meet a part without an animation as it is in the file.
- At most 128 bones of a model swing, on the 32 models nearest to the camera. The others follow their animation.

Swinging needs client 7.045 or newer; older ones show these models without it.

## Values of your own

A part keeps values that a script gives it, until the part is deleted. `find3d` and `near3d` always give the same object for the same part, so every script sees them.

```gs2
temp.crate = addbox3d(0, 5, 0.5, 1);
if (temp.crate != null) temp.crate.owner = player.account;

for (temp.part : near3d(0, 5, 0, 20)) {
  if (temp.part.owner == player.account) temp.part.destroy();
}
```

Only scripts of the server see these values. They are not sent to the players.

A value can also be written in the map file, as `my.speed=12`; then it is `part.speed` in the scripts of the server and of the client. See [Values of your own](../formats/a3d-maps.md#values-of-your-own) of the format, client 7.048 and later.

## Scripts and classes on parts

A part in the map file can have a script or a class, see [the format](../formats/a3d-maps.md#parts). There `this` is the part:

```
box lift at=0,5,0.1 size=2,2,0.2:
	function onCreated() { setTimer(3); }
	function onTimeout() {
	  this.up = !this.up;
	  this.move3d(this.x, this.y, this.up ? 4 : 0.1, 2.5);
	  setTimer(3);
	}
end
```

- `onCreated` runs after the map was loaded, again when it is loaded anew. Timers, `scheduleevent`, `onPlayerEnters` and `onPlayerLeaves` work as for an NPC, and the functions of this page work in the part's map.
- A script can give any part a class: `part.join("lift")`. Then `onCreated` of the class runs for the part a moment later.
- Timers of parts wait while nobody is in the map, unless the server option `holdidlelevelnpcs` is `false`.
- The script ends when the part is deleted and when the server unloads or replaces the map.
- When the `.a3d` file of a map is uploaded again, its players stay where they are and see the new map. It starts as the file says: parts that scripts added and changes they made are gone, so a script that builds something builds it again in `onLevelFileUpdated(filename)`, which every database NPC gets. A changed `.glb` is used for what players walk on as soon as it is uploaded.
- All of this is server side. The script of a part has no client side; use a weapon or an NPC with [client functions](map-clientside.md).

## Movement

- The server has the part at its goal at once; the clients draw the way. Right after `move3d(0, 0, 9, 5)` the property `z` is 9, and `near3d` finds the part there.
- The way is a straight line at the same speed. A new `move3d` begins where the part is drawn at that moment.
- To move and turn at the same time, call `move3d` and `turn3d` one after the other with the same seconds. With different seconds each takes its own time.
- Writing `x`, `y` or `z` ends a `move3d`, and writing `turnx`, `turny` or `turnz` ends a `turn3d`: the part is at its goal with the new value at once. Other changes, such as `color`, do not disturb a movement.
- A new part can move in the same event. It begins at the place it was added at:

```gs2
temp.block = addbox3d(0, 5, 6, 1);
if (temp.block != null) temp.block.move3d(0, 5, 0.5, 1);
```

- For something that never stands still, call `turn3d` or `move3d` again before the time is over, for example every 2 seconds with 2.2 seconds. Do not set the place in a fast timer: one `move3d` with seconds is smoother and sends much less.
- `turn3d` goes through all angles between: from 0 to 720 are two rounds, from 350 to 10 is almost a whole round back. Go to 370 for the short way. Angles end at 100000, so take off whole rounds before that.
- A box, ball or cylinder turns around its middle, a model around its origin. Give a door a model with the origin at its hinge.
- A player who enters during a movement sees the rest of it.

## Walking

`walk3d` finds the way over the ground, around walls, up slopes and stairs, and leads the part there. It looks where it goes. Where there is room, it keeps away from the edges of ramps, bridges and platforms. It also goes around thin things such as handrails and ropes, when they are between 0.6 and 1.6 meters above the ground.

```gs2
function onCreated() {
  this.speed = 2;
  onWalkEnds3d(true);
}
function onWalkEnds3d(arrived) {
  sleep(2);
  temp.goal = findspot3d("post_" @ int(random(1, 5)));
  if (!this.walk3d(temp.goal.x, temp.goal.y, temp.goal.z, this.speed, "walk")) setTimer(5);
}
function onTimeout() {
  onWalkEnds3d(false);
}
```

- `speed` is in meters a second, `2` when left out. `animation` is one of the model's; the part gets back the one it had when it stands. `*hero.glb`, the usual figure of players, has `idle`, `walk`, `run`, `jump`, `fall`, `swim` and `sit`; `*person.glb`, a simple figure of round shapes, has the same ones in plainer form.
- **`onWalkEnds3d(arrived)`** runs on the part at the end: `true` when it is there, `false` when something came into the way and there is no other. `walks3d` is `true` until then.
- Parts that stand still are in the way, other walking parts are not. A part that stands in another one can still walk away from it when the other one walked before or its model has the animation `walk`.
- To follow a player, call `walk3d` again about once a second with `player.place3d()`; the part turns from where it is.
- A model walks with its place on the ground, a shape with its lower side.
- It goes where a grown person fits: 0.6 meters wide and 1.7 high, steps up to 0.45 meters, slopes up to 45 degrees, not over gaps. It wades through water up to 1.2 meters deep. Deeper water it swims through when the way around is more than about three times as long: at 0.6 of its speed, with the animation `swim` when its model has one and `animation` is given. It climbs out where the edge is up to 0.6 meters above the water. With `false` for `swims`, `walk3d(x, y, z, speed, animation, false)`, it stays out of deep water. Other walking parts, players and parts with a `mass` are not in the way.
- A way is about 45 meters long at most when the land is open and something is in between; send the part from spot to spot for more. A straight way without anything in between can be longer.
- `move3d`, writing `x`, `y` or `z`, and `attach3d` end the walk without the event. Up to 200 parts of a map walk at the same time.

`path3d(x, y, z, tox, toy, toz, swims)` gives such a way as a list of corners with `x`, `y` and `z` for the feet, or `null`; with `false` for `swims` it stays out of deep water: for an arrow that shows the way, or to know whether a place can be reached.

## How long changes last

What scripts change is kept in memory and never written into the map file. The map begins again as it is in its file

- when the server restarts,
- when the map file was changed and somebody opens the map again,
- when the map was empty for as long as the server option `unloadinactiveleveltime` says (600 seconds; with `0` the map stays).

A variable that holds a part from before then is of no use: `find3d` the part again. A script that runs for long should do so in every timer. A database NPC comes back into the map by itself.

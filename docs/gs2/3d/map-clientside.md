# 3D maps in client scripts

Scripts after `//#CLIENTSIDE` can read the parts of the [3D map](../formats/a3d-maps.md) their player is in, change how they look, and add parts of their own. Only that player sees it, and it happens at once, without the way to the server and back. They need client 7.043 or newer.

The own character, its camera, the other players and values for them: [own page](map-client-character.md). Controls, videos and cameras on parts: [screens and cameras](map-client-screens.md).

Use it for effects, markers, hover and hit feedback, decoration and menus in the world. Everything that counts (money, damage, doors that must stay shut) belongs into the [server side](map-parts.md), because a player can change what the own client does.

```gs2
//#CLIENTSIDE
function onClick3d(part, x, y, z) {
  burst3d("sparks", x, y, z, 0.4);
  if (this.marker == null || !this.marker.exists) this.marker = addcone3d(x, y, z + 1, 0.4, 0.4, 0.6);
  this.marker.turnx = 180;
  this.marker.material = "neon";
  this.marker.color = "#ffd040";
  this.marker.solid = false;
  this.marker.move3d(x, y, z + 0.5, 0.3);
}
```

## Functions
| Function | What it does |
| --- | --- |
| `find3d(name)` | the part with that name, or `null` |
| `near3d(x, y, z, radius)` | list of the parts whose place is within so many meters, the nearest first |
| `place3d()` | where the own character is: an object with `x`, `y`, `z` of the feet and `turn` in degrees, or `null` |
| `ray3d(x, y, z, tox, toy, toz)` | the first solid part on the line, as an object with `part`, `x`, `y`, `z`, `normalx`, `normaly`, `normalz` and `distance`, or `null` |
| `sweepball3d(x, y, z, tox, toy, toz, radius, group)`, `sweepbox3d(x, y, z, tox, toy, toz, sizex, sizey, sizez, turnz, group)` | what a ball or a box meets first on its way, [as on the server](map-parts.md#sweepball3dx-y-z-tox-toy-toz-radius-group): an object with `part`, `x`, `y`, `z` of its middle, `hitx`, `hity`, `hitz`, `normalx`, `normaly`, `normalz` and `distance`, or `null` |
| `hits3d(one, other, hits)` | whether two [groups](map-land-and-physics.md#groups-that-go-through-each-other) stop each other; with a third value it changes that for this player only, until the server changes a rule |
| `lookmouse3d()` | gives the mouse back to the view from the eyes after a window was open (`releasemouse()` frees it); `false` in other views |
| `mouse3d()` | the part at the mouse pointer, or in the middle of the view in first person: an object with `part`, `x`, `y`, `z` and `distance` from the own character, or `null`; it also meets parts with `solid=no`, such as things that lie on the ground or fly by, so use `ray3d` for what players dig or hit |
| `vrhead()`, `vrhand(hand)`, `vrpointer(hand)` | where the head and the hands of a player with a headset are, and what a hand points at; buttons, panels and things in the hands are in [VR](vr-client.md). With a headset (`vractive`) `mouse3d()` gives what the hand points at. Client 7.048 or newer |
| `players3d()`, `findplayer3d(account)` | the characters of the [other players](map-client-character.md#other-players), the nearest first; that of one account, or `null` |
| `toscreen3d(x, y, z)` | where a place of the map is in the view: an object with `x` and `y` in pixels, as `mousescreenx` counts them, and `distance` from the camera; outside of the window too, so an arrow at the edge can point there. `null` behind the camera. Client 7.043 or newer |
| `look3d(name, value)` | changes [light or sky](map-parts.md) for this player only, with the same names as on the server; an empty value brings back that of the map; `false` for a wrong name or value |
| `add3d(file, x, y, z)` | adds a `.glb` model, `null` for any other file; the client gets the file from the server |
| `addbox3d(x, y, z, sizex, sizey, sizez)` | adds a box; one size counts for all, none is 1 |
| `addball3d(...)`, `addcylinder3d(...)`, `addcone3d(...)`, `addwedge3d(...)` | the same for the other shapes |
| `addplane3d(x, y, z, sizex, sizey)` | adds a flat piece |
| `adddecal3d(picture, x, y, z, size, normalx, normaly, normalz)` | puts a `.png` on the surfaces there, [as on the server](map-parts.md); client 7.043 or newer |
| `newmesh3d(data)` | a new [mesh](map-meshes.md) that the script builds and changes with the same functions as on the server; client 7.045 or newer |
| `addmesh3d(mesh, x, y, z)` | adds a part that shows a mesh, for this player only |
| `burst3d(kind, x, y, z, size, color)` | particles that fly off once; `false` for an unknown kind |
| `shake3d(x, y, z, power, seconds, radius)` | shakes the camera of this player |
| `playsound3d(file, x, y, z, radius, volume)` | a `.wav` file once; 30 meters and full volume when left out |
| `showgui3d(part, control, side, width, height)` | shows a control on a part, see [Screens](map-client-screens.md#screens) |
| `addcamera3d(x, y, z, turn, tilt, fov)` | adds a [camera](map-client-screens.md#cameras); it looks along +Y with `turn` 0, up with `tilt` above 0, and sees 60 degrees across when `fov` is left out |
| `addmirror3d(part, side)` | makes a side of a part a mirror and returns its camera |
| `addportal3d(part, exit, side, exitside)` | shows on a side of `part` what is before a side of the part `exit`, as through a window, and returns its camera |

Outside of a 3D map they give `null`, and `near3d` and `players3d` an empty list. What a script [shares with the others](map-client-character.md#values-and-signals-for-the-others) goes through `body3d()`.

## A part
| Function | What it does |
| --- | --- |
| `move3d(x, y, z, seconds, ease)` | moves to a place, over some seconds when they are given; `ease` is [as on the server](map-parts.md#how-a-part-gets-faster-and-slower), for `turn3d` and `lookat3d` too. Client 7.043 or newer |
| `animate3d(animation)` | plays an animation of a GLB model once, for this player only |
| `playlayer3d(...)`, `reach3d(...)`, `gaze3d(...)` | several animations at once, hands and feet that reach, heads that look: [below](#several-animations-at-once) |
| `turn3d(turnx, turny, turnz, seconds, ease)` | turns to these angles in degrees |
| `lookat3d(x, y, z, seconds, ease)` | turns its front (+Y) to a place, the short way round; give its own `z` to keep a figure upright. Client 7.043 or newer |
| `clone3d(x, y, z)` | adds an own part that looks the same and returns it, at the same place without numbers; without name, script and prompt. Client 7.043 or newer |
| `resize3d(size)`, `resize3d(x, y, z)` | gives it a size |
| `attach3d(holder, x, y, z, turnx, turny, turnz, bone)` | hangs an own part on another part, or on the own character with `player`, or on that of [another player](map-client-character.md#other-players); `bone` is `right_hand` when left out, `left_hand`, `head` or `chest`. It is not solid from then on |
| `tomesh3d(x, y, z)` | a place of the map as the mesh or model of the part has it, an array with three numbers. Client 7.045 or newer |
| `destroy()` | takes an own part away; `false` for a part of the server |

Read and write: `x y z`, `turnx turny turnz`, `sizex sizey sizez`, `color`, `visible`, `solid`, `hitgroup`, `animation`, `holds`, `material`, `materials`, `light`, `lightpower`, `lightcone`, `lightshadows`, `particles`, `particlerate`, `particlesize`, `trail`, `trailcolor`, `cutaway`, `picture`, `picturesize`, `shader`, `label`, `labelcolor`, `prompt`, `promptkey`, `promptreach`, `sound`, `soundradius`, `soundvolume`. They mean the same as [on the server](map-parts.md#properties-of-a-part). `name` can be written for own parts only.

`trail` is how many seconds the band behind a moving part stays, from 0 (none) to 10: the swipe of a sword, a thrown ball, the tail lights of a car. It is as wide as the part across its way and has the color of the part, or `trailcolor`:

```gs2
temp.sword = find3d("sword_" @ player.account);
temp.sword.trail = 0.3;
temp.sword.trailcolor = "#80c0ff";
```

`shader` is a [`Shader` object](../reference/client-shaders.md#parts-of-3d-maps) here, and `null` takes it off; on the server it is the name of a shader of the map.

Read only: `kind`, `file`, `exists`, `islocal`, which is `true` for a part this client added, and `movedhere`, which is `true` while this client moves a part of the server: the vehicle its player drives, or a [loose part](map-players.md#who-moves-a-loose-part) its player pushed or dropped.

`part.mesh` is the mesh of a part, or `null`. That of the server can only be read; `part.mesh = part.mesh.clone3d()` shows a copy that the client can change, until the server changes that part.

Any other name is a value of your own: `part.hits = 3`.

## Several animations at once

From client 7.045.

A GLB model plays its own animation (`animation`, or what the character does) and up to 16 layers over it, each on the bones you name: the legs run while an arm waves.

```gs2
temp.guard = find3d("guard");
temp.guard.animationblend = 0.25;
temp.guard.animation = "run";
temp.guard.playlayer3d("arms", "wave", "right_arm", 1, 0.2, 0.3, 1.5, "once");
temp.guard.reach3d("left_hand", 12, 4.5, 1.1, 0.4);
temp.own = place3d();
temp.guard.gaze3d(temp.own.x, temp.own.y, temp.own.z + 1.6, 0.3);
```

| Function | What it does |
| --- | --- |
| `playlayer3d(layer, animation, bones, weight, fadein, fadeout, speed, end)` | runs an animation over the others; `layer` is a name of your own. Another animation under the same name takes its place smoothly, and the same looping one only takes the new weight and speed. `false` when the model does not have the animation or the bones |
| `changelayer3d(layer, weight, seconds, speed)` | changes the weight of a running layer over some seconds, and its speed when it is given |
| `stoplayer3d(layer, seconds)` | ends a layer; all of them for `""` |
| `layer3d(layer)` | what a layer does now: an object with `animation`, `bones`, `time`, `length`, `weight` and `speed`, or `null` |
| `reach3d(limb, x, y, z, seconds, weight)` | bends an arm or leg so that its end is at a place of the map: `left_hand`, `right_hand`, `left_foot`, `right_foot`, or any node of the model, which reaches with the two nodes above it. When it is too far, the limb points there. `false` without those bones |
| `stopreach3d(limb, seconds)` | lets it go back; all of them for `""` |
| `gaze3d(x, y, z, seconds, weight, turn, tilt, bone)` | turns the head to a place, at most `turn` degrees to each side (70) and `tilt` up and down (40). For a place behind it the head looks ahead again. `bone` is `head`; another node, such as the top of a turret with `turn` 180, works too |
| `stopgaze3d(seconds, bone)` | lets the head go back; without `bone` all that look |

- **`bones`**: `upperbody`, `lowerbody`, `arms`, `legs`, `left_arm`, `right_arm`, `left_leg`, `right_leg`, `head`, `chest`, or a node of the model, with commas between them. Each stands for its bone and all below it, and a minus takes bones out: `upperbody,-head`. Empty is the whole model.
- **`weight`** is from 0 to 1 and 1 when left out, **seconds and fades** are 0.2, **`speed`** is 1 and goes from -10 (backward) to 10.
- **`end`** is `loop` when left out, `once` (it fades out at its end) or `hold` (it stays as it is at the end).
- **A later layer lies over an earlier one**, and hands, feet and head go to their places after all of them.
- **A place that moves**, such as a door handle or a player: call `reach3d` or `gaze3d` again from a timer with 0.1 to 0.2 seconds; the hand glides from one place to the next.
- They stay when the server changes the part, until you end them. A character that fell over does not do them.

`animationspeed` is how many times as fast the own `animation` runs, from 0 to 10; `animate3d` keeps its speed. `animationblend` is how many seconds the model takes from one own animation to the next, 0 (at once) when not set. Both can be read and written.

## Vehicles of the client
For a map with a single player, or a ride that nobody else sees, a client script can make a vehicle out of its own parts. Nothing of it goes to the server.

| Function | What it does |
| --- | --- |
| `sit3d(part, x, y, z)` | sits the player down on an own part; `x, y, z` is the place of the seat seen from the part. `Space` stands up |
| `stand3d()` | stands up from an own part |
| `seat3d()` | the part the player sits on, or `null` |

An own part with `drive` above 0, its top speed in meters a second, is driven while the player sits on it. `drivepower` (`8`) is how fast it gets faster, `mass` (`1000`) what it weighs against the crates of the server. It drives as [vehicles of the server](map-players.md#seats-and-vehicles) do, stops at every solid part, and rolls out when the player stands up. Client 7.045 or newer.

```gs2
//#CLIENTSIDE
function onCreated() {
  temp.me = place3d();
  this.kart = addbox3d(temp.me.x, temp.me.y + 4, temp.me.z + 1, 1.6, 3, 0.5);
  this.kart.drive = 18;
}
function onClick3d(part, x, y, z) {
  if (part == this.kart) sit3d(part, 0, -0.3, 0.25);
}
```

- The server still knows where the player is, so a map in which players drive such vehicles faster than they walk needs `checkwalk=no`. Other players see the player, not the vehicle.
- It moves only with a driver: an own part without one stays where it is, in the air too.

## The event onClick3d(part, x, y, z)
Client weapons and NPCs of the level that have this function get it when the player clicks a part, with the place that was clicked. The part on the server still gets its own `onClick3d()`; for a part that only this client has, nothing goes to the server.

## Good to know
- **A changed part of the server** keeps the change until the server changes anything on that part; then all of it is as the server says.
- **Own parts** go when the player leaves the map, when `destroy()` is called and when the object whose script added them is gone. A client can have 2000 of them.
- **A long throw** is cheap to look ahead: `temp.hit = sweepball3d(b.x, b.y, b.z + 1.5, tx, ty, tz, 0.2);` in a picture or two, not for hundreds of balls in every picture. A ball that begins wholly inside of a part meets it on the client only where it comes to its surface.
- **A solid own part** stops the own character and the vehicle the player drives. Other players and parts with a mass do not know it.
- **Physics** (joints, ragdolls, parts that fall) are made on the server. Of its parts a client moves only the vehicle its player drives and the [loose parts](map-players.md#who-moves-a-loose-part) its player pushed or dropped; [vehicles of the client](#vehicles-of-the-client) are its own.
- **Rays and sweeps of the client** test the map as it is drawn. To let a hit count, tell the server that the player shot and let it ask with [`player.aim3d` or `player.shoot3d`](map-players.md#shots), which know what the player saw.
- **Own meshes** are for this player alone and cost nothing on the way: ropes that swing, dents, trails, previews of what is built. Parts show at most 512 of them, and each has the [limits of a mesh](map-meshes.md#limits), but not that of changes a second.
- A timer of the client can run every 0.05 seconds, but `move3d` with seconds is smoother: it moves in every picture.

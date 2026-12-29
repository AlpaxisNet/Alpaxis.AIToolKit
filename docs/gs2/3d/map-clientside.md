# 3D maps in client scripts

Scripts after `//#CLIENTSIDE` can read the parts of the [3D map](../formats/a3d-maps.md) their player is in, change how they look, and add parts of their own. Only that player sees it, and it happens at once, without the way to the server and back. They need client 7.043 or newer.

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
| `lookmouse3d()` | gives the mouse back to the view from the eyes after a window was open (`releasemouse()` frees it); `false` in other views |
| `mouse3d()` | the part at the mouse pointer, or in the middle of the view in first person: an object with `part`, `x`, `y`, `z` and `distance` from the own character, or `null`; it also meets parts with `solid=no`, such as things that lie on the ground or fly by, so use `ray3d` for what players dig or hit |
| `toscreen3d(x, y, z)` | where a place of the map is in the view: an object with `x` and `y` in pixels, as `mousescreenx` counts them, and `distance` from the camera; outside of the window too, so an arrow at the edge can point there. `null` behind the camera. Client 7.043 or newer |
| `look3d(name, value)` | changes [light or sky](map-parts.md) for this player only, with the same names as on the server; an empty value brings back that of the map; `false` for a wrong name or value |
| `add3d(file, x, y, z)` | adds a `.glb` model, `null` for any other file; the client gets the file from the server |
| `addbox3d(x, y, z, sizex, sizey, sizez)` | adds a box; one size counts for all, none is 1 |
| `addball3d(...)`, `addcylinder3d(...)`, `addcone3d(...)`, `addwedge3d(...)` | the same for the other shapes |
| `addplane3d(x, y, z, sizex, sizey)` | adds a flat piece |
| `adddecal3d(picture, x, y, z, size, normalx, normaly, normalz)` | puts a `.png` on the surfaces there, [as on the server](map-parts.md); client 7.043 or newer |
| `burst3d(kind, x, y, z, size, color)` | particles that fly off once; `false` for an unknown kind |
| `shake3d(x, y, z, power, seconds, radius)` | shakes the camera of this player |
| `playsound3d(file, x, y, z, radius, volume)` | a `.wav` file once; 30 meters and full volume when left out |

Outside of a 3D map they give `null`, and `near3d` an empty list.

## A part
| Function | What it does |
| --- | --- |
| `move3d(x, y, z, seconds, ease)` | moves to a place, over some seconds when they are given; `ease` is [as on the server](map-parts.md#how-a-part-gets-faster-and-slower), for `turn3d` and `lookat3d` too. Client 7.043 or newer |
| `animate3d(animation)` | plays an animation of a GLB model once, for this player only |
| `turn3d(turnx, turny, turnz, seconds, ease)` | turns to these angles in degrees |
| `lookat3d(x, y, z, seconds, ease)` | turns its front (+Y) to a place, the short way round; give its own `z` to keep a figure upright. Client 7.043 or newer |
| `clone3d(x, y, z)` | adds an own part that looks the same and returns it, at the same place without numbers; without name, script and prompt. Client 7.043 or newer |
| `resize3d(size)`, `resize3d(x, y, z)` | gives it a size |
| `attach3d(holder, x, y, z, turnx, turny, turnz, bone)` | hangs an own part on another part, or on the own character with `player`; `bone` is `right_hand` when left out, `left_hand`, `head` or `chest`. It is not solid from then on |
| `destroy()` | takes an own part away; `false` for a part of the server |

Read and write: `x y z`, `turnx turny turnz`, `sizex sizey sizez`, `color`, `visible`, `solid`, `animation`, `holds`, `material`, `materials`, `light`, `lightpower`, `lightcone`, `lightshadows`, `particles`, `particlerate`, `particlesize`, `trail`, `trailcolor`, `cutaway`, `picture`, `picturesize`, `shader`, `label`, `labelcolor`, `prompt`, `promptkey`, `promptreach`, `sound`, `soundradius`, `soundvolume`. They mean the same as [on the server](map-parts.md#properties-of-a-part). `name` can be written for own parts only.

`trail` is how many seconds the band behind a moving part stays, from 0 (none) to 10: the swipe of a sword, a thrown ball, the tail lights of a car. It is as wide as the part across its way and has the color of the part, or `trailcolor`:

```gs2
temp.sword = find3d("sword_" @ player.account);
temp.sword.trail = 0.3;
temp.sword.trailcolor = "#80c0ff";
```

`shader` is a [`Shader` object](../reference/client-shaders.md#parts-of-3d-maps) here, and `null` takes it off; on the server it is the name of a shader of the map.

Read only: `kind`, `file`, `exists`, and `islocal`, which is `true` for a part this client added.

Any other name is a value of your own: `part.hits = 3`.

## The event onClick3d(part, x, y, z)
Client weapons and NPCs of the level that have this function get it when the player clicks a part, with the place that was clicked. The part on the server still gets its own `onClick3d()`; for a part that only this client has, nothing goes to the server.

## Good to know
- **A changed part of the server** keeps the change until the server changes anything on that part; then all of it is as the server says.
- **Own parts** go when the player leaves the map, when `destroy()` is called and when the object whose script added them is gone. A client can have 2000 of them.
- **A solid own part** stops the own character. Other players and parts with a mass do not know it.
- **Physics** (`mass`, joints, seats, ragdolls) are server side only.
- A timer of the client can run every 0.05 seconds, but `move3d` with seconds is smoother: it moves in every picture.

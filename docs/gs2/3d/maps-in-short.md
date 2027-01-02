# 3D maps on one page

All that is needed to write an `.a3d` map and the scripts for it. Needs client 7.043 or newer and a GameServer that has it; see [versions](README.md#versions). Details: [the .a3d format](../formats/a3d-maps.md), [parts](map-parts.md), [players](map-players.md), [land and physics](map-land-and-physics.md), [client scripts](map-clientside.md).

## Rules
- Use only the functions on this page and GS2 functions you have looked up. Do not invent names.
- Everything here runs on the **server**, except the section [Client side](#client-side).
- Players walk, jump, climb steps and swim without any script, and crouch with `C` (`settings crouch=no` turns that off, `crouchheight=1.2 crouchspeed=0.4` change it); `settings fly=yes flyspeed=10` lets all fly (Space twice, Space up, `C` down); the spot `start` is where they begin.

## The map: a text file `name.a3d`

```
APXWORLD 1
settings title="My place" fov=80 ambient=#606878
sun angle=45 turn=140 color=#fff2dd power=0.9
plane ground at=0,0,0 size=60,60 color=#6a8f4a
box wall at=0,20,2 size=20,0.5,4 color=#808890
ball lamp at=5,10,3 size=1 color=#ffe08a
cylinder post at=5,10,1.25 size=0.3,0.3,2.5 color=#404850
box glass at=-5,10,1 size=3,0.1,2 color=#c0e8ff60
wedge ramp at=-8,5,0.5 size=2,4,1 color=#808890
cone roof at=5,10,4 size=2,2,1 color=#a04030 group=village/lamp
model flag file=flag.glb at=8,10,0 turn=90 animation=wave
character hero file=hero.glb height=1.8 walk=Walk_Loop walkspeed=1.8 runspeed=4.8
spot start at=0,-10,0 turn=0
area market at=0,10,0 size=10,10,4
```

- First line exactly `APXWORLD 1`. One element a line: kind, name, then `key=value`. No blanks around `=` or after commas. No comments.
- X right, Y front, Z up, in meters. `at` is the **middle** of a shape: a box 4 high stands on the ground with z = 2. For a model it is the origin.
- `size`: one number or `x,y,z`, above 0; a `plane` has `x,y`. A cylinder stands along Z. A `wedge` is a ramp that goes up towards +Y; a `cone` has its tip above. A `decal` with `picture=mark.png` puts the picture on whatever is in its box, seen from its +Z; it stops nothing. `at` is the middle of the box around them.
- `turn`: degrees; one number turns around Z, or `x,y,z`.
- `prism` with `sides=6` (3 to 16) is a standing shape with flat sides; `corner` is two walls that meet at `angle=90`, with `thick=0.2` and `round=yes` for a curve (both client 7.048 or newer).
- `my.speed=12` on a part is `part.speed` in scripts of both sides; `yes` and `no` are 1 and 0 (client 7.048 or newer).
- `color`: only `#RRGGBB` or `#RRGGBBAA` (last two = how solid). No color names.
- Also for parts: `visible=no`, `solid=no`, `group=village/house_1`, `class=lift` (a server class the part joins).
- A part can have a script: `:` at the end of its line, the script with a tab before every line, then a line `end`. In it `this` is the part.
- Land of blocks, or smooth land to dig in, without models: one `block <name> picture=side.png top=top.png` (or `color=`, `seethrough=yes`) for each kind, then `blocks land size=160,160,56 ground=17 rise=26 hill=52 caves=0.45 seed=11 layers=grass,dirt,stone`; `smooth=yes` for a smooth surface.
- Each name once in the whole map, in any case. Letters, digits and `_`. A value with blanks or `:` stands in double quotes.
- Every part gets a name that says what it is: `barrier_1`, `lamp_2_post`.
- Things that belong together get the same `group=`, with `/` for a group inside a group: `group=track/barriers`, `group=houses/house_1`; two levels at most.
- Players arrive at `spot start`; `turn=0` looks along +Y. The eyes are 1.7 above the spot. Put what they should see in front, at larger Y.
- `sky side.png side.png side.png side.png up.png down.png` is optional: back, right, front, left, up, down.
- `settings mirror=0`: a wet road or polished floor at that height. Players and parts with a `mass` are drawn upside down below it, and are seen where the ground has a color with alpha, like `#30303890`.
- One mistake and the whole map is refused; the server's log says which line of the map is wrong or which name.

## Functions

| Call | Gives |
| --- | --- |
| `add3d(file, x, y, z)` | new model part, `null` for a file that is no model or not on the server; `*tree.glb`, `*pine.glb`, `*bush.glb` and `*rock.glb` are always there |
| `addbox3d(x, y, z, sizex, sizey, sizez)` | new part; one size counts for all, none is 1 |
| `addball3d(...)`, `addcylinder3d(...)`, `addwedge3d(...)`, `addcone3d(...)` | the same for a ball, a cylinder, a ramp and a cone |
| `addplane3d(x, y, z, sizex, sizey)` | new flat part |
| `find3d(name)` | the part with that name, or `null` |
| `group3d(name)` | list of the parts of a group and the groups inside of it |
| `findspot3d(name)` | a spot with `x y z turn`, or `null` |
| `findarea3d(name)` | an area with `x y z sizex sizey sizez`, or `null`; `z` is its floor |
| `near3d(x, y, z, radius)` | list of parts, the nearest first |
| `ray3d(x, y, z, tox, toy, toz)` | the first solid part on the line, as an object with `part x y z normalx normaly normalz distance`, or `null` |
| `path3d(x, y, z, tox, toy, toz, swims)` | the way on foot or swimming between two places as a list of corners with `x y z`, or `null` |
| `sweepball3d(x, y, z, tox, toy, toz, radius, group)`, `sweepbox3d(x, y, z, tox, toy, toz, sizex, sizey, sizez, turnz, group)` | the first solid part a ball or box meets on its way (at most 200 m), as an object with `part x y z hitx hity hitz normalx normaly normalz distance` (`x y z` is its middle), or `null`; what it is in from the beginning counts with distance 0; `group` is left out or a hit group |
| `hits3d(one, other, hits)` | whether two hit groups stop each other; with `false` they go through each other, with `true` not any more |
| `ground3d(x, y)` | the height of the highest solid part there, or `null`; with a third number the highest one below it |
| `getblock3d(land, x, y, z)`, `setblock3d(land, x, y, z, kind)` | reads or puts a block of the `blocks` line with that name; `""` is air |
| `fillblocks3d(land, x, y, z, tox, toy, toz, kind)` | fills between two corners |
| `shapeblocks3d(land, x, y, z, radius, amount, kind)` | digs (`amount` below 0) or raises (above 0) in a ball; -1 and 1 at once |
| `blockground3d(land, x, y)` | height of the land there, or `null` |
| `saveblocks3d(land)`, `loadblocks3d(land, text)` | the changes as text, and back |
| `noise3d(x, y, z, seed)` | smooth noise from 0 to 1, always the same for the same numbers |
| `adddecal3d(picture, x, y, z, size, normalx, normaly, normalz)` | puts a `.png` on the surfaces there (bullet hole, poster); the normal is that of `ray3d`, none is the ground; returns a part |
| `newmesh3d()`, `addmesh3d(mesh, x, y, z)` | a mesh that scripts build and change, and a part that shows it (GameServer 1.0.173 and client 7.045 or newer): `mesh.box3d`, `ball3d`, `cylinder3d`, `extrude3d(outline, path)`, `tube3d(path, radius)`, `revolve3d(profile)`, `grid3d(heights, columns, cell, bottom)`, `cut3d(other, x, y, z)`, `pieces3d(count)`, `push3d`, `setpoints3d(array, first)`, `settriangles3d(array, first)`; for holes in walls, digging, ropes; all in [Meshes made by scripts](map-meshes.md) |
| `burst3d(kind, x, y, z, size, color)` | particles that fly off once; kinds: `fire smoke sparks magic bubbles leaves snow rain` |
| `shake3d(x, y, z, power, seconds, radius)` | shakes the cameras near a place; `power` 1 is a heavy explosion |
| `playsound3d(file, x, y, z, radius, volume)` | a `.wav` file once for everybody in the map; radius 30 meters and volume 1 when left out |
| `save3d(group)` | the parts of a group as text, all parts without one; no classes and scripts |
| `load3d(text, x, y, z)` | adds the parts of such a text, moved that far, and gives their list; `null` for a damaged text |
| `shader3d(shader, name, value)` | changes a value of a [shader](../formats/a3d-maps.md#shaders) of the map: `shader3d("glasswall", "power", 0.2)` |
| `look3d(name, value)` | changes light or sky for all: `sunangle sunturn suncolor sunpower ambient fog fogstart fogend skycolor horizon clouds rain snow wind windturn lightning saturation contrast brightness tint fov sky glow creases reflections cutaway cutawayedge cutawaycolor`; without a value it gives the present one |
| `timeofday3d(hour)` | light of an hour from 0 to 24, night included |
| `part.push3d(x, y, z)` | adds to the speed of a part with a mass, meters a second |
| `part.move3d(x, y, z, seconds, ease)` | moves to that place; `ease` is `in`, `out`, `smooth`, `bounce` or `spring`, without it the speed stays the same (GameServer 1.0.166 and client 7.043 or newer); `turn3d` and `lookat3d` take it too |
| `part.walk3d(x, y, z, speed, animation, swims)` | walks there around walls, up slopes and stairs, through deep water when the way around is long (not with `false` for `swims`), and looks where it goes; `false` when there is no way; `onWalkEnds3d(arrived)` runs on the part at the end; `part.stopwalk3d()`, `part.walks3d` |
| `part.turn3d(x, y, z, seconds, ease)` | turns to these angles in degrees |
| `part.lookat3d(x, y, z, seconds, ease)` | turns its front (+Y) to a place; give `part.z` as `z` to keep it upright (GameServer 1.0.165 or newer) |
| `part.clone3d(x, y, z)` | adds a part like this one, script included, and returns it; without name and own values (GameServer 1.0.165 or newer) |
| `part.resize3d(size)` or `(x, y, z)` | new size |
| `part.attach3d(holder, x, y, z, turnx, turny, turnz, bone)` | hangs the part on a player or another part; place and turn are seen from the holder; `bone`: `right_hand` (when left out), `left_hand`, `head`, `chest`; not solid and does not fall meanwhile; `false` when not possible. When the player leaves, added parts are deleted and parts of the map file go back to their place |
| `part.detach3d()` | leaves it where it is, `solid` and `mass` count again |
| `part.give3d(player)`, `part.take3d()` | lets the client of a player move a loose part, `false` when it cannot; lets the server move it again, for three seconds also when players push it |
| `part.destroy()` | deletes the part |
| `player.enable3d("name.a3d")` | sends a player into the map, `false` when that is not possible |
| `player.sit3d(part, x, y, z)` | puts the player on a part, `x y z` seen from its middle; the first one on a part with `drive` drives it; `Space` stands up and runs `onStand3d` on the part |
| `player.ragdoll3d()` | the player falls over until `player.stand3d()`; returns the chest, which can be pushed |
| `ragdoll3d(x, y, z, turn, group, character)` | a figure that falls over and looks like a character of the map; returns the list of its parts, the chest first |
| `player.build3d(group)`, `player.endbuild3d()` | lets the player move, turn (`Alt`), size (`Shift`) and delete the parts of a group with the mouse; without a group all parts |
| `player.chosen3d(part)` | the part a player who builds chose; with a part it chooses that one |
| `player.stand3d()`, `player.seat3d()` | lets the player stand up; the part the player sits on, or `null` |
| `joint3d(kind, one, other, x, y, z, tox, toy, toz)` | joins two solid parts, one with a mass: `weld`, `hinge` (point, axis), `ball` (point), `rope` or `spring` (point on each); returns its number, `0` when it fails |
| `motor3d(joint, speed, force)`, `unjoint3d(joint)` | drives a hinge in degrees a second; takes a joint away |
| `player.disable3d()` | sends the player back to 2D |
| `player.place3d()` | where the player is: an object with `x y z turn`, or `null` |
| `player.warp3d(x, y, z, turn)` | puts the player there |
| `player.push3d(x, y, z)` | adds to the player's speed, meters a second; `(0, 0, 12)` throws up |
| `player.walk3d(speed, jump, fallspeed)` | how the player walks (`6, 1.4, 20`); `(0, 0)` holds the player, no arguments is normal again |
| `player.camera3d(x, y, z, tox, toy, toz, seconds)` | leads the camera there, looking at the second place; `player.camera3d(seconds)` brings it back |
| `player.aim3d(reach)` | what the player looks at or clicked: an object with `x y z distance fromx fromy fromz` and `part` or `player`, neither when nothing is within reach (100) |
| `player.shoot3d(x, y, z, tox, toy, toz, radius, group)` | the first part or other player a shot of the player meets, where the player saw them: an object as of `sweepball3d` with `part` or `player`, or `null`; for own weapons. `aim3d` always counts like that, `ray3d` and the sweeps in `onPlayerClicks3d`, `onClick3d` and `onPrompt3d`; `settings rewind=0.25` is the limit in seconds, `0` turns it off |
| `player.delay3d` | read only; seconds to the client and back, measured by the server |
| `player.character3d` | read and write; the name of a `character` of the map, everybody sees it; an unknown name changes nothing |
| `part.animate3d(name)` | plays an animation of the GLB model once, then goes on with `part.animation`; `false` when the model has none of that name; `onAnimationEnds3d(name)` runs on the part at the end, such as for the moment an attack hits |
| `player.animate3d(name, loops)` | plays any animation of the character's model until the player moves; `loops` false is once |
| `player.swing3d(seconds)` | swings the right arm once, with what hangs on it, also while walking; `0.35` seconds when left out; needs no animation |
| `player.crouch3d(allowed)`, `player.crouches3d()` | forbids or allows crouching, no argument is as the map says; whether the player crouches |
| `player.fly3d(flies)`, `player.flies3d()` | lets the player fly or ends it, in every map; whether the player flies |
| `player.fell3d()` | how many meters deep the player fell before the last landing |
| `player.view3d("first")` | first person: the mouse turns the view, clicks go to the middle; `"free"` is from behind, no argument is as the map says (`settings view=first`) |

| Property of a part | |
| --- | --- |
| `x y z`, `turnx turny turnz`, `sizex sizey sizez` | numbers, read and write |
| `color` | `"#RRGGBB"` or `"#RRGGBBAA"`, read and write |
| `visible`, `solid`, `animation` | read and write |
| `hitgroup` | read and write; the group for collisions (`parts`); `player.hitgroup3d` is that of a player (`players`); `hits3d("red", "reddoor", false)` or the map line `nohit red reddoor` lets two groups go through each other |
| `holds` | read and write; `true`: `animation` plays once and stays at its end (a lid: `animation="" holds=yes`, then `part.animation = "open"`, later `"close"`) |
| `light`, `lightpower` | read and write; how many meters far the part shines in its color, and how bright (`1`) |
| `lightcone`, `lightshadows` | read and write; the cone in degrees in which the part shines, down with a turn of 0 (`0` all around), and whether what is in it throws shadows |
| `particles`, `particlerate`, `particlesize` | read and write; one of the kinds of `burst3d` that comes out of the part all the time, how many times the usual number and size (`1`); for weather everywhere use `look3d("rain", 1)` |
| `trail`, `trailcolor` | read and write; how many seconds the band behind a moving part stays (`0`, up to `10`), its color (that of the part) |
| `picture`, `picturesize` | read and write; a `.png` on every side of the part, and how many meters it covers before it repeats (`0`: once per side); a `plane` with a picture is a sign or poster |
| `cutaway` | read and write; `false` keeps a part whole in maps with `cutaway=` |
| `label`, `labelcolor` | read and write; a text above the part, such as a name, a price or a health bar |
| `sound`, `soundradius`, `soundvolume` | read and write; a `.wav` file it plays over and over, how many meters far (`20`) and how loud (`0` to `1`) |
| `drive`, `drivepower` | read and write; a part with a mass and `drive` above 0 is a vehicle, `drive` is its top speed in meters a second; its front is +Y |
| `driving` | read and write; who moves the vehicle while it is driven: `driver` (the driver's client at once, checked by the server; how it is without a value), `server`, or `unchecked`; for all vehicles of a map `settings driving=...` |
| `movedby` | read and write; who moves a part with a mass that nobody drives: `player` (the client of the player who pushed or dropped it last, checked by the server; how it is without a value), `server`, or `unchecked`; for a whole map `settings movedby=...`. Use `server` for a part that decides about money, goals or damage |
| `mover` | read only; the player whose client moves the loose part now, or `null` |
| `steerx`, `steery` | read only; what the driver does, `-1` to `1`: to the right and ahead; `0` without a driver (GameServer 1.0.160 or newer) |
| `mass` | read and write, kilograms; above 0 the part falls, rolls and collides, 0 stands still; `mass=5` in the map file |
| `grab`, `gripat`, `gripturn` | read and write; whether players with a headset can take the part into a hand, and its place `"x,y,z"` and turn there; `""` for as it was to the hand |
| events `onPlayerGrabs3d(hand)`, `onPlayerDrops3d(hand)` | in the script of a part with `grab`, when a hand, `"left"` or `"right"`, takes it or lets go; `player` is that player |
| `speedx speedy speedz` | read and write, meters a second, only with a mass |
| event `onCollide3d(other, speed)` | in the script of a part, when a part with a mass begins to touch it or it touches another |
| event `onClick3d()` | in the script of a part, when a player clicks it; `player` is that player |
| `prompt`, `promptkey`, `promptreach` | read and write; what a player near the part can do, such as `Open`, its key (`E`) and how many meters away (`3`) |
| event `onPrompt3d()` | in the script of a part, when a player uses its prompt by key or tap; `player` is that player; better than a click for doors, shops and chests |
| event `onPlayerTouchs3d()` | in the script of a part, when a player begins to touch it; `player` is that player |
| events `onPlayerEnter3d()`, `onPlayerLeave3d()` | in the script of a part with `solid=no`, when a player goes into it and out of it: shops, checkpoints, safe zones |
| event `onPlayerClicks3d()` | in a database NPC in the map, at every click of a player, also into the air; for shooting and tools together with `player.aim3d()` |
| events `onPlayerJumps3d()`, `onPlayerLands3d()` | in every script of the map, when a player jumps or comes down on the ground; `player.fell3d()` says how deep |
| `material` | read and write; a box or cylinder of `water` with depth can be swum in, and lighter parts with a mass float in it; what it is made of, on a model over its own pictures: `wood`, `brick`, `grass`, `metal`, `glass`, `neon`, `water` or `""` |
| `materials` | read and write; repaints materials of a model by their names in the file: `"Body:#c02020;Sign:sign.png;Trim:#808080,metal=1,rough=0.3,glow=0"`, `""` for the file's own |
| `name` | read and write; a name another part has changes nothing |
| `holder3d` | read only; the player or part it hangs on, or `null` |
| `exists`, `kind`, `file`, `level` | read only; `kind` is model, box, ball, cylinder, plane, wedge, cone or decal |
| `group` | read and write; `village/house_1` is inside of `village` |
| any other name | a value of your own, kept with the part: `part.owner = "Bob"` |

A sword in the hand of everybody who comes, and a click that hits what is aimed at (database NPC in the map):

```gs2
function onPlayerEnters() {
  temp.sword = addbox3d(0, 0, 0, 0.06, 0.02, 1);
  temp.sword.name = "sword_" @ player.account;
  temp.sword.material = "metal";
  temp.sword.attach3d(player, 0, 0.1, 0.5);
}
function onPlayerClicks3d() {
  temp.aim = player.aim3d(3);
  if (temp.aim == null) return;
  if (temp.aim.player != null) temp.aim.player.push3d(0, 0, 5);
  else if (temp.aim.part != null) burst3d("sparks", temp.aim.x, temp.aim.y, temp.aim.z, 0.3);
}
```

## Client side
After `//#CLIENTSIDE` in a weapon or NPC, for what only this player sees; never for money, damage or rights:

- `enable3d()`, `disable3d()`, `isgame3d`, events `on3DEnabled()` and `on3DDisabled(reason)`.
- `mouse3d()` gives what the mouse points at (`part`, `x`, `y`, `z`, `distance`) or `null`, parts with `solid=no` included (`ray3d` meets only solid ones); `look3d(name, value)` changes light and sky for this player only.
- `find3d`, `near3d`, `ray3d`, `add3d`, `addbox3d` and the other shapes, `adddecal3d`, `burst3d`, `shake3d`, `playsound3d` as above. `lookmouse3d()` gives the mouse back to the first person view after a window. Added parts exist for this player alone.
- `place3d()`: the own character, an object with `x y z turn`, or `null`.
- `body3d()` and `camera3d()` control the own character and its camera (speed, up direction, size, contacts, pressed keys; place, turn, tilt, roll, fov, shoulder, target), with the events `onMove3d(seconds)` and `onCamera3d(seconds)` in every picture: see [the own character and the camera](map-client-character.md#body3d). Fast movement of client scripts needs `player.check3d(true, speed, upspeed)` on the server.
- Parts for chosen players (server): `part.hide3d(players)`, `part.show3d(players)`, `part.shown3d(player)`, `hidegroup3d(group, players)`, `showgroup3d(group, players)`; `players` is a player, an account or an array, left out for everybody. Clients of the others never get the part. `shown=no` in the map file hides it at first.
- `sweepball3d`, `sweepbox3d` and `hits3d` work in client scripts too; there `hits3d(one, other, false)`, `part.hitgroup` and `body3d().hitgroup` change things for this player only.
- Shared values: `body3d().share3d(name, value)` (number, text, small array; the newest counts, latecomers get it), `body3d().signal3d(name, value)` (once, in order, to players within 60 m), `shared3d(name)` and `sharednames3d()` of `body3d()` or another player, events `onShared3d(p, key, value)`, `onSignal3d(p, key, value)`, `onShareLimit3d(key, reason)`. On the server `player.fromclient3d(name)`, `onPlayerShares3d(key, value)`, `onPlayerSignals3d(key, value)` (not `name`: that reads the object's own name), `sharing3d(allowed, names)`: set by the client, never trust them for money, damage or rights.
- `players3d()`, `findplayer3d(account)`: the characters of the other players, with `account nick chat x y z turn speedx speedy speedz lookx looky lookz pose seat character height exists`, `visible` (can be written), `bone3d("head")` (an object with `x y z turnx turny turnz`) and the functions for layers below; own parts hang on them with `part.attach3d(p, x, y, z, 0, 0, 0, "head")`. Events `onPlayerComes3d(player)` and `onPlayerGoes3d(player)`.
- `toscreen3d(x, y, z)`: where a place of the map is in the view, an object with `x y` in pixels and `distance`, or `null` behind the camera; for health bars, markers and arrows (client 7.043 or newer).
- `sit3d(part, x, y, z)`, `stand3d()`, `seat3d()`: seats on own parts; an own part with `drive` (and `drivepower`, `mass`) is a vehicle for this player alone, for single-player maps (client 7.045 or newer).
- `newmesh3d()` and `addmesh3d(mesh, x, y, z)` as above, for this player alone; `part.mesh` of the server can only be read (client 7.045 or newer).
- VR (client 7.048 or newer, see [VR](vr-client.md)) works in every 3D map without a script: clicks, prompts and things on `right_hand` and `left_hand` follow the controllers. `vractive`, `vrhead()`, `vrhand(hand)`, `vrpointer(hand)`, `vibratehand(hand, strength, seconds)`, `setvrhand(hand, "glove.glb", "glove_closed.glb")`, `attachtohand(part, hand)`, `releasehand(hand)`, `showvrpanel(control, x, y, z, width, turn)`, `setvrmove("teleport")`, `setvrscale(scale)`, with the events `onVRStart()`, `onVREnd()`, `onVRButton(hand, button, down)`, `onVRGrab(hand, part)` and `onVRRelease(hand, part)`; `hand` is `"left"` or `"right"`, in these events 0 or 1. Players take parts of the map with `grab=yes` by the grip, without a script.
- Parts have `move3d`, `turn3d`, `lookat3d` and `clone3d` (both client 7.043 or newer), `resize3d`, `animate3d`, `attach3d` (own parts, on a part or on `player`), `destroy` (own parts) and the properties above without `driving`, `speedx` and `group`; `mass`, `drive` and `drivepower` can be written for own parts; `islocal` is `true` for own parts, `movedhere` while this client moves a part of the server.
- GLB parts play several animations at once: `part.playlayer3d(layer, animation, bones, weight, fadein, fadeout, speed, end)` with `bones` such as `upperbody` or `left_arm,right_arm` and `end` `loop`, `once` or `hold`; `changelayer3d(layer, weight, seconds, speed)`, `stoplayer3d(layer, seconds)`. `part.reach3d(limb, x, y, z, seconds, weight)` bends `left_hand`, `right_hand`, `left_foot` or `right_foot` to a place, `part.gaze3d(x, y, z, seconds, weight, turn, tilt)` turns the head there; `stopreach3d(limb, seconds)` and `stopgaze3d(seconds)` end it. `animationspeed` and `animationblend` belong to `animation`.
- `showgui3d(part, control, side, width, height)` shows a control (with buttons, lists, text fields, or a `GuiHtmlCtrl`) on a side of a part, where it can be clicked and typed in; sides `front back left right top bottom slope`; returns a screen with `glow` (0 lit by the map, 1 shines), `opacity`, `background`, `ontop`, `reach`, `rate`, `soundradius` (20) and `soundvolume` (1) of its videos and web pages, `visible`, `active`, `destroy()`. At most 32. A `<video>` or `<iframe>` (YouTube too) of a `GuiHtmlCtrl` plays on it with sound by distance; pause it with `embedcommand(id, "pause")`.
- `addcamera3d(x, y, z, turn, tilt, fov)` returns a camera: `show3d(part, side)` shows it on a part, a `GuiCamera3DCtrl` with `camera = thecamera` on the window. Properties `x y z turn tilt fov part view width height rate far fog players particles flipped active`, functions `leaveout3d(part, true)`, `destroy()`. `addmirror3d(part, side)` and `addportal3d(part, exit, side, exitside)` return cameras too. At most 8; each costs a drawing of the map, so keep `far` and `rate` low.
- Event `onClick3d(part, x, y, z)` in the client script: the player clicked a part.

Everything else of this page does not exist there. More: [client scripts](map-clientside.md), [the own character, other players and shared values](map-client-character.md), [screens and cameras](map-client-screens.md).

## Chat and changed files
- Chat works as in a 2D level: an NPC in the map gets `onPlayerChats(message)`, and `player.chat` is the text over the head.
- `player.enable3d("other.a3d")` also takes a player who is in a 3D map to another one.
- When the `.a3d` file of a map is uploaded again, its players stay where they are and see the new map. It starts as the file says: parts that scripts added and changes they made are gone, so a script that builds something builds it again in `onLevelFileUpdated(filename)`, which every database NPC gets. A changed `.glb` is used for what players walk on as soon as it is uploaded.

## Usual mistakes
1. **The script is not in the map.** A database NPC has to call `this.warpto("name.a3d", 0, 0)` in `onCreated` and use parts from `onTimeout` or `onPlayerEnters` on. Otherwise `find3d` gives `null`.
2. **No check for `null`.** Check after `find3d` and `add...`.
3. **`find3d` for an added part.** Added parts have no name until the script gives one: `part.name = "crate_1"`. Or mark them with a value of your own and use `near3d`.
4. **Writing `x`, `y` or `z` during a `move3d`.** It ends the movement and the part jumps.
5. **`move3d` as a distance.** It takes the place to reach, all three numbers. Relative: `part.move3d(part.x, part.y, part.z + 2, 1)`.
6. **A fast timer that sets `x`.** Server timers have steps of 0.1 seconds. Give `move3d` seconds and call it seldom.
7. **Folder not in `config/foldersconfig.txt`.** It needs `level 3d/*.a3d`, `file 3d/*.glb` and `file 3d/*.png` for files in `levels/3d/`.
8. **GS2:** `@` joins text and `+` adds. Use `int()`, not `floor`. `sin` and `cos` take radians. Do not call a variable `name`.
9. **Expecting it to be saved.** Changes are gone after a restart and when the map was empty for 10 minutes.

## A complete example
Database NPC `MyPlace` for the map above, saved as `myplace.a3d`. Every 3 seconds the lamp goes up or down, and boxes come to stand in a circle until there are 8; then they are removed.

```gs2
function onCreated() {
  this.up = false;
  this.boxes = 0;
  if (this.warpto("myplace.a3d", 0, 0)) setTimer(1);
}

function onPlayerEnters() {
  setTimer(1);
}

function onTimeout() {
  if (level.players.size() == 0) return;   // onPlayerEnters starts it again
  setTimer(3);

  temp.lamp = find3d("lamp");
  if (temp.lamp != null) {
    this.up = !this.up;
    temp.lamp.move3d(5, 10, this.up ? 6 : 3, 2.5);
  }

  if (this.boxes >= 8) {
    for (temp.part : near3d(0, 10, 0, 20)) {
      if (temp.part.mine) temp.part.destroy();
    }
    this.boxes = 0;
    return;
  }
  temp.angle = this.boxes * 45 * pi / 180;
  temp.box = addbox3d(4 * cos(temp.angle), 10 + 4 * sin(temp.angle), 0.5, 1);
  if (temp.box == null) return;
  temp.box.mine = true;
  temp.box.color = "#c08040";
  this.boxes++;
}
```

To send players there, the server side of a weapon calls `player.enable3d("myplace.a3d")`.

## Letters of other languages

Labels, prompts, chat, pages and controls show letters of every language. In a script a text with letters beyond Latin-1, such as `日本`, is its UTF-8 bytes: `text.length()` counts bytes, and `charat` can cut a letter in half.

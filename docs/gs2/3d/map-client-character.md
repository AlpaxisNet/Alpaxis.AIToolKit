# The own character, other players and shared values (client)

What scripts after `//#CLIENTSIDE` can do in a [3D map](../formats/a3d-maps.md) with the player's own character and its camera, what they know of the other players, and how they send values to the others. Client 7.045 or newer. Parts, layers of animations and own vehicles: [3D maps in client scripts](map-clientside.md).

- [The own character and the camera](#the-own-character-and-the-camera)
- [Other players](#other-players)
- [Values and signals for the others](#values-and-signals-for-the-others)

## The own character and the camera

Client 7.045 or newer. `body3d()` gives the own character and `camera3d()` its camera; both are `null` outside of a 3D map with characters. Reading a value gives what is true now, writing one changes it at once. Everything is as the map says until a script changes it, and again in the next map.

```gs2
//#CLIENTSIDE
// Two jumps, and a slide down walls.
function onMove3d(seconds) {
  temp.b = body3d();
  if (b.onground) this.jumps = 1;
  temp.pressed = b.wantsjump && !this.held;
  this.held = b.wantsjump;
  if (b.onwall && !b.onground && b.speedz < -2) b.speedz = -2;
  if (!pressed || b.onground) return;
  if (b.onwall) b.speed3d(b.wallx * 7, b.wally * 7, 8);
  else if (this.jumps > 0) {
    this.jumps--;
    b.speedz = 8;
  }
}
```

| Event | When |
| --- | --- |
| `onMove3d(seconds)` | in every picture, before the character moves; `seconds` since the last one |
| `onCamera3d(seconds)` | in every picture, after everything moved and before it is drawn |

They run in weapons and NPCs at once, 60 times a second and more, so keep them short.

### `body3d()`

| Value | What it is |
| --- | --- |
| `x` `y` `z`, `turn` | the feet and where it looks, in degrees |
| `speedx` `speedy` `speedz` | the speed in meters a second |
| `upx` `upy` `upz` | where up is; read only, `up3d` changes it |
| `radius` `height` | the shape for collisions, `0.35` and `1.8`; a ball with a height of twice the radius. The model keeps its size |
| `stepheight` `maxslope` | the highest step it climbs, `0.45`, and the steepest ground it stands on, `50` degrees |
| `walkspeed` `sprint` `jumpheight` `fallspeed` `flyspeed` | as the [settings of the map](map-players.md#players), for this player |
| `controls` | `false` takes the keys away: the character only does what scripts say, and falls and collides as before |
| `collides` | `false` lets it go through everything; set `fallspeed` to 0 too, or it falls through the ground |
| `hitgroup` | its [group for collisions](map-land-and-physics.md#groups-that-go-through-each-other), `players` or what the server says; a change counts for the walking on this computer until the server gives it another one |
| `flies` | whether it flies |
| `visible` | `false` hides it from this player only |
| `pose` | what it does, for everybody: `idle` `walk` `run` `jump` `fall` `swim` `sit` `crouch` `sneak` `hover` `fly`; an empty text lets the client choose again |
| `faces` | `way`: it looks where it walks; `view`: where the camera looks, for aiming and walking sideways; `none`: as the script sets `turn` |
| `onground` `ground` `slope`, `groundx` `groundy` `groundz` | whether it stands, on which part, how steep that is in degrees and where the ground faces |
| `onwall` `wall`, `wallx` `wally` `wallz` | whether it touches a wall, which part, and where the wall faces |
| `inwater` `depth` `swims` `crouches` `seat` | the water above its feet in meters, and what it does |
| `wantedx` `wantedy` `wantedz` | the direction of the map the player presses, on keys, touch or gamepad, seen from the camera; from 0 to 1 long |
| `wantsahead` `wantsright` | the same without the camera, each from -1 to 1 |
| `wantsjump` `wantsdown` `wantssprint` `wantswalk` | what else the player holds |

| Function | What it does |
| --- | --- |
| `place3d(x, y, z, turn)` | puts it there; it keeps its speed |
| `speed3d(x, y, z)`, `push3d(x, y, z)` | sets the speed or adds to it |
| `walk3d(x, y, jumps)` | walks in this direction of the map in the next picture instead of what the keys say, also while `controls` is off; call it in `onMove3d` |
| `up3d(x, y, z)` | says where up is: it falls the other way, walks on walls, ceilings or around planets, and the camera follows. There is no swimming while up is not the usual one. Others see it from GameServer 1.0.173 on |
| `playlayer3d` `changelayer3d` `stoplayer3d` `layer3d`, `reach3d` `stopreach3d`, `gaze3d` `stopgaze3d` | [several animations at once](map-clientside.md#several-animations-at-once), hands that reach and a head that looks, for the own character; `animationspeed` and `animationblend` too. Only this player sees them |
| `bone3d(bone)` | where a bone is now, as for [other players](#other-players) |
| `reset3d()` | everything as the map says |

A planet: `b.up3d(b.x - planet.x, b.y - planet.y, b.z - planet.z)` in `onMove3d`.

The server still checks how fast players get through the map, and puts back who is too fast. A world whose scripts move the player says on the server what is allowed: `player.check3d(true, 40, 20)` for 40 meters a second over the ground and 20 upward, or `player.check3d(false)` for no check. What a client says about itself is never proof: decide about prizes and damage on the server.

### `camera3d()`

| Value | What it is |
| --- | --- |
| `x` `y` `z` | where it is; writing one leaves the player, as `place3d` does |
| `follows` | `true` while it follows the character; `false` lets it stay where it is |
| `turn` `tilt` `roll` | in degrees; `tilt` from -90 (straight down) to 90 |
| `aheadx` `aheady` `aheadz` | the direction it looks in, read only |
| `fov` | the field of view in degrees; `0` is as the map says |
| `distance` `mindistance` `maxdistance` | how far behind the character, and how far the wheel can go |
| `mintilt` `maxtilt` | how far the player can tilt it |
| `shoulder` `lift` | to the right of the character (negative to the left) and above its eyes, in meters |
| `walls` | `false`: walls do not push it nearer to the character |
| `turns` `zooms` | `false`: the player cannot turn it or change the distance |
| `lockmouse` | `true`: the mouse turns it without a button, as in the view from the eyes, and clicks go to the middle of the view |
| `fromeyes` | the view from the eyes |
| `target` | a part it keeps looking at, `null` for none |
| `quickness` | how fast it turns to a target, `12`; `0` is at once |

| Function | What it does |
| --- | --- |
| `place3d(x, y, z)` | puts it there |
| `lookat3d(x, y, z)` | looks there once |
| `lock3d(x, y, z)`, `unlock3d()` | keeps looking there, or ends that |
| `reset3d()` | as the map says |

- Over the shoulder: `c.shoulder = 0.7; c.distance = 2.5; c.lockmouse = true; body3d().faces = "view";`
- From above: `c.tilt = -89; c.turns = false; c.distance = 15; c.walls = false;`
- From the side: `c.turn = 0; c.tilt = 0; c.turns = false; c.distance = 12;`, and in `onMove3d` `b.walk3d(b.wantsright, 0, b.wantsjump)`

While `player.camera3d` of the server leads the camera, that one counts.

A list of shots with bars, shaking and events, also from place to place with a zoom: [Camera shots](../reference/camera-shots.md#on-3d-maps).

## Other players

`players3d()` lists the characters of the other players in the map, the nearest first, and `findplayer3d(account)` gives one of them or `null`. The object of a character stays the same until it goes, so a script can keep it and give it values of its own.

```gs2
//#CLIENTSIDE
// A hat of light over everybody.
function onPlayerComes3d(p) {
  temp.hat = addball3d(p.x, p.y, p.z + 2, 0.2);
  temp.hat.material = "neon";
  temp.hat.attach3d(p, 0, 0, 0.45, 0, 0, 0, "head");
  p.hat = temp.hat;
}
function onPlayerGoes3d(p) {
  p.hat.destroy();
}
```

| Event | When |
| --- | --- |
| `onPlayerComes3d(player)` | a character is in the map: somebody came, or the own player came and the others were there already |
| `onPlayerGoes3d(player)` | it is gone, also when the own player leaves the map; `account`, `nick` and values of your own can still be read |

| Value | What it is |
| --- | --- |
| `account` `nick` `chat` | who it is and what it says above its head |
| `x` `y` `z`, `turn` | the feet as they are drawn, and where it looks in degrees |
| `speedx` `speedy` `speedz` | how fast it goes, in meters a second |
| `lookx` `looky` `lookz` | the direction in which the player looks, one meter long, in steps of about 3 degrees |
| `upx` `upy` `upz` | where up is for it |
| `pose` | what it does, with the names of `body3d().pose`; also `sit` and `lie` |
| `seat` | the part it sits on, or `null` |
| `character`, `height`, `radius` | the name of its character in the map, and how large that is |
| `visible` | can be written: `false` hides it from this player only |
| `animationspeed` `animationblend` | can be written, as for a part, for this player only |
| `exists` | `false` once it is gone |

| Function | What it does |
| --- | --- |
| `bone3d(bone)` | where a bone is now: an object with `x`, `y`, `z`, `turnx`, `turny` and `turnz`, or `null`. `bone` is `right_hand`, `left_hand`, `head`, `chest` or a node of the model |
| `playlayer3d` `changelayer3d` `stoplayer3d` `layer3d`, `reach3d` `stopreach3d`, `gaze3d` `stopgaze3d` | [as for parts](map-clientside.md#several-animations-at-once), for this player only |

The server sends places ten times a second and the client goes smoothly from one to the next, so what is drawn is about 0.1 to 0.2 seconds old. Everything here is for this player alone, and all but `account` and `nick` is what the client of the other player says.

## Values and signals for the others

What a script of the client shares goes to the clients of the other players in the map and to the server by itself. A value stays: the newest one counts, and who comes later gets it. A signal arrives once, in order.

```gs2
//#CLIENTSIDE
function onWeaponFired() {
  body3d().signal3d("shot", {player.x, 12});
}
function setMood(mood) {
  body3d().share3d("mood", mood);
}
function onShared3d(p, key, value) {
  if (key == "mood") p.face = value;
}
function onSignal3d(p, key, value) {
  if (key == "shot") p.playlayer3d("shoot");
}
```

| Function | What it does |
| --- | --- |
| `body3d().share3d(name, value)` | shares a number, a text or an array of numbers and texts under a name; without a value it ends that. `false` when it is not sent |
| `body3d().signal3d(name, value)` | sends a signal once, with a value or without. `false` when it is not sent |
| `shared3d(name)` | the value under a name, or `null`: of `body3d()` or of [another player](#other-players) |
| `sharednames3d()` | the names under which there are values, an array: also of both |

| Event | When |
| --- | --- |
| `onShared3d(player, key, value)` | another player shares something new, or was there with it already; `value` is `null` when it ended |
| `onSignal3d(player, key, value)` | another player near by sent a signal |
| `onShareLimit3d(key, reason)` | something was not sent, at most once a second for each reason |

`key` is the name it was shared under. A parameter called `name` would read the name of the object the script belongs to.

| Limit | | `reason` |
| --- | --- | --- |
| names | 1 to 32 letters, digits, `_`, `.` and `-`; capitals do not count | `name` |
| names at a time | 32 for each player | `names` |
| a value | 512 characters as it is sent, an array 32 elements, without arrays in it | `value` |
| changed values | ten times a second, 4096 characters a second; what is more waits, and only the newest value of a name goes out | none |
| signals | 20 a second and 4096 characters a second; what is more is dropped | `rate` |
| the map | [the server](map-parts.md#what-clients-share) can switch it off, or allow some names | `off`, `name` |

- Players up to 60 meters away get new values at once, up to 200 meters once a second, farther ones every three seconds. Signals go to players up to 60 meters away.
- The values end when the player leaves the map; share them again in the next one.
- `onShared3d` does not come for the own values. A script reads them with `body3d().shared3d(name)` at once.

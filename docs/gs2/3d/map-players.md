# Players in 3D maps (server)

What players can do in a [3D map](../formats/a3d-maps.md) without a script, and how server scripts move them, dress them, seat them and let them build. Needs client 7.043 or newer and a GameServer that has it; see [versions](README.md#versions). Everything here is **server side**.

## Contents

- [Players](#players)
- [Things in the hand](#things-in-the-hand)
- [Seats and vehicles](#seats-and-vehicles)
- [Building inside the game](#building-inside-the-game)
- [Bodies](#bodies)
- [Shots](#shots)

## Players

In a 3D map every player has a character that walks, jumps, climbs steps up to 0.45 meters and slides along walls. Nothing has to be scripted for it.

| Key | What it does |
| --- | --- |
| arrow keys or `W` `A` `S` `D` | run where the camera looks |
| `Shift` held | sprint; before client 7.045 walk slowly |
| `\`, or `Ctrl` held | walk slowly; `\` turns it on and off. In a browser use `\`, since `Ctrl` with `W` closes the tab |
| `Space` | jump; in deep water swim up |
| `C` held | crouch, where the map allows it; dive in deep water; go down while flying |
| Space twice | begin or end flying, in a map with `fly=yes` |
| right mouse button held | turn the camera |
| mouse wheel | camera nearer and farther; all the way in is the view from the eyes |

On a touch screen (in the browser client from the first touch on) there is a stick at the lower left and a button to jump at the lower right, with a second one to crouch (a tap down, a tap up) or to dive while swimming; it is not there where the player can do neither. Any other finger turns the camera, two of them change its distance, and a tap is a click.

These named values of the `settings` line of the map change it:

| Name | Without it | Value |
| --- | --- | --- |
| `character` | yes | `no` for a map without characters, in which scripts move the camera |
| `player` | `*hero.glb`, a figure of the client | a GLB model for all players, in the size of its file with its feet at 0; the short form of one [character](../formats/a3d-maps.md#characters) |
| `speed` | `6` | meters a second |
| `sprint` | `1.5` | how many times as fast players are while they hold `Shift`, up to `10`; `1` for no sprinting |
| `jump` | `1.4` | how high players jump in meters, `0` for not at all |
| `fallspeed` | `20` | how fast falling gets faster for players; more feels snappier |
| `crouch` | yes | `no` for a map in which players cannot crouch |
| `crouchheight` | `1.2` | how high a crouching player is in meters, from `0.75` to `1.75`; one who stands is 1.8 |
| `crouchspeed` | `0.4` | how much of the speed is left while crouching, from `0` to `1` |
| `fly` | `no` | `yes` lets every player fly: Space twice begins and ends it |
| `flyspeed` | `10` | how fast players fly, in meters a second |
| `checkwalk` | yes | `no` turns off the server's check of how players walk, see below |
| `driving` | `driver` | who moves the vehicles of the map: `driver`, `server` or `unchecked`, see [Who moves a vehicle](#who-moves-a-vehicle) |
| `movedby` | `player` | who moves the loose parts of the map: `player`, `server` or `unchecked`, see [Who moves a loose part](#who-moves-a-loose-part) |
| `rewind` | `0.25` | how many seconds back at most a shot counts where the player saw the target, up to `1`; `0` turns it off, see [Shots](#shots) |
| `camera` | `5` | how far behind the player the camera begins, `0` for the view from the eyes |
| `view` | `free` | `first` for a map that players always see from the eyes of their character, see below |

The server checks where players say they are: who gets through the map faster than walking, falling, `warp3d`, `push3d`, seats and moving parts allow is put back to the last good place. Short breaks of the connection do no harm.

Scripts of the server reach a player through these functions. They give `false` when the player is in no 3D map, and they work in `onPlayerEnters` already:

| Function | What it does |
| --- | --- |
| `player.place3d()` | an object with `x`, `y`, `z` of the feet and `turn` in degrees, `null` when the player is in no 3D map |
| `player.warp3d(x, y, z, turn)` | puts the player there; without `turn` the camera keeps its direction |
| `player.push3d(x, y, z)` | adds to the speed in meters a second: `player.push3d(0, 0, 12)` throws the player 3.6 meters high |
| `player.check3d(checks, speed, upspeed)` | how the server checks where this player goes, for worlds whose client scripts [move the character](map-client-character.md#the-own-character-and-the-camera): `false` for not at all, or the most meters a second over the ground and upward; without values as usual. GameServer 1.0.173 or newer |
| `player.walk3d(speed, jump, fallspeed)` | how this player walks; `player.walk3d(0, 0)` holds the player, `player.walk3d()` is as the map says again |
| `player.body3d(name, value)` | changes a value of the player's character for this player alone, see [Bodies](#bodies) |
| `player.camera3d(x, y, z, tox, toy, toz, seconds)` | leads the camera to a place, looking at another one, over some seconds |
| `player.camera3d(seconds)` | brings the camera back to the player |
| `player.view3d("first")` | shows the world from the eyes of the character; `player.view3d("free")` from behind it, `player.view3d()` is as the map says again |
| `player.crouch3d(allowed)` | `false` forbids this player to crouch, `true` allows it, also in a map with `crouch=no`; `player.crouch3d()` is as the map says again |
| `player.crouches3d()` | whether the player crouches now |
| `player.vrteleport3d(allowed)` | `false` forbids this player to [jump from place to place](vr-server.md#jumping-from-place-to-place) with a headset, `true` allows it, also in a map with `vrteleport=no`; `player.vrteleport3d()` is as the map says again |
| `player.vractive`, `player.vrhead()`, `player.vrhand(hand)` | whether the player sees the map in a headset, and where head and hands are, see [VR](vr-server.md#scripts) |
| `player.fly3d(flies)` | `true` lets this player fly, `false` ends it; it works in every map, also without `fly=yes` |
| `player.flies3d()` | whether the player flies now |
| `player.fell3d()` | how many meters deep the player fell before the last landing |
| `player.shoot3d(x, y, z, tox, toy, toz, radius, group)` | what a shot of this player meets first, a part or another player, see [Shots](#shots) |
| `player.delay3d` | how many seconds a message needs to this player's client and back, as the server measured it; `0` while it is not known. Read only |

Chat is the same as in 2D levels: what a player says shows over the head, and the NPCs of the 3D map get `onPlayerChats(message)`. `player.enable3d("other.a3d")` also takes a player who is in a 3D map to another one.

Players with a headset see the map in virtual reality without a script, from client 7.048: [VR on the server](vr-server.md) and [on the client](vr-client.md).

Who crouches fits under things that are too low to stand, and stays down until there is room. Crouching needs GameServer 1.0.167 and client 7.043 or newer.

Who flies has no weight: Space goes up, `C` down, and solid parts still stop the player. Nobody can fly in a map unless it has `fly=yes` or a script calls `player.fly3d(true)`.

`onPlayerJumps3d` comes when a player jumps, and `onPlayerLands3d` when one comes down on the ground, in every script of the map. This hurts players who fall deep:

```gs2
function onPlayerLands3d() {
  temp.deep = player.fell3d();
  if (temp.deep > 6) player.hearts -= (temp.deep - 6) / 2;
}
```

Flying and both events need GameServer 1.0.168 and client 7.043 or newer.

### Characters and their animations
A map can have [characters](../formats/a3d-maps.md#characters) of its own. Players begin with the first one.

- `player.character3d` is the name of the character the player has. Writing it gives the player another one, which everybody sees, also who comes later. A name the map does not have changes nothing. In another map the player begins with its first character again.
- `player.animate3d(animation, loops)` plays any animation of the model of the character, by its name in the file, and everybody sees it. With `loops` false it plays once, with true or without `loops` over and over. It ends when the player moves. The result is `false` in no 3D map; the server does not know which animations the file has, so a wrong name shows nothing.
- `player.swing3d(seconds)` swings the right arm once, for a blow, digging or placing something, with what hangs on `right_hand`. The legs go on with what they do, so the player can walk meanwhile. Without `seconds` it takes 0.35. It needs no animation in the file, only an arm bone. For digging call it again when it is over.

```gs2
function onPlayerTouchs3d() {
  player.character3d = "knight";
  player.animate3d("Wave", false);
}
```

In the view from the eyes the mouse turns the view without a button, a dot marks the middle, and a click goes to the part behind the dot. `Escape` frees the mouse, for windows and the chat; the next click into the view takes it back. While a player builds, the mouse is free. The mouse wheel does nothing there.

`player.aim3d(reach)` gives what the player aims at, from the eyes in the direction of the view or of the last click, up to 100 meters or `reach`: an object with `x`, `y`, `z` and `distance`, with `part` when a solid part is there and `player` when another player is in front of it. Without either nothing is within reach. `fromx`, `fromy` and `fromz` are the eyes, `normalx`, `normaly` and `normalz` the way the side that was hit faces. Every click in the map runs `onPlayerClicks3d()` for the NPCs of the map, also one that meets nothing:

```gs2
function onPlayerClicks3d() {
  temp.aim = player.aim3d(60);
  if (temp.aim == null) return;
  playsound3d("shot.wav", temp.aim.fromx, temp.aim.fromy, temp.aim.fromz);
  burst3d("sparks", temp.aim.x, temp.aim.y, temp.aim.z, 0.5);
  if (temp.aim.player != null) temp.aim.player.push3d(0, 0, 8);
  else if (temp.aim.part.mass > 0) temp.aim.part.push3d(0, 0, 5);
}
```

A pad that throws players up, and a look at the tower:

```
box pad size=2,2,0.2 at=4,0,0.1 color=#40c060:
	function onPlayerTouchs3d() {
	  player.push3d(0, 0, 14);
	  playsound3d("jump.wav", this.x, this.y, this.z);
	}
end
```

```gs2
player.walk3d(0, 0);
player.camera3d(20, -20, 12, 0, 0, 5, 3);
sleep(6);
player.camera3d(1);
player.walk3d();
```

The place comes from the player's client, ten times a second: check distances before you give something away for being somewhere.

- Players begin at the spot `start` and come back to it when they fall below a height of -500.
- Everybody sees the names of the others above their heads. When a script makes a `GuiShapeNameHud`, that one draws the names.
- They stand on parts that move and go along with them.
- Parts with a mass do not stop players: players push them. Who jumps onto one stands on it and weighs 70 kilograms, so a raft sinks a little and a loose plank tips.
- **`onPlayerTouchs3d()`** runs on a part with a script when a player begins to touch it. `player` is the one who does:

```
box pad size=2,2,0.3 at=4,0,0.15 color=#40c060:
	function onPlayerTouchs3d() {
	  player.chat = "Up!";
	  find3d("lift").move3d(8, 0, 6, 3);
	}
end
```

- **`onPlayerEnter3d()`** and **`onPlayerLeave3d()`** run on a part with a script and `solid=no` when a player goes into it and out of it again: shops, checkpoints, safe zones. An invisible box does it as well. Models do not notice players. Whoever falls or runs right through it between two looks gets both events, one after the other, while the part itself stands still; a `warp3d` past it runs neither. A player who goes to another level or offline leaves as well; when nobody is left in the map, `onPlayerLeave3d` waits until somebody comes:

```
box shop size=6,4,3 at=10,0,1.5 solid=no visible=no:
	function onPlayerEnter3d() {
	  player.chat = "Welcome!";
	}
	function onPlayerLeave3d() {
	  player.chat = "Bye!";
	}
end
```

- **`onClick3d()`** runs on a part with a script when a player clicks it with the left mouse button from at most 20 meters away. `player` is the one who does:

```
box button size=0.5,0.2,0.5 at=0,8,1.4 color=#d04040:
	function onClick3d() {
	  this.color = "#40d040";
	}
end
```

- **`onPrompt3d()`** runs on a part with a `prompt` when a player near it presses its key, or taps the prompt on a touch screen. `player` is the one who does. The nearest prompt within reach is shown at its part, such as `E   Open`:

```
box door size=1.4,0.2,2.4 at=0,8,1.2 material=wood prompt="Open":
	function onPrompt3d() {
	  this.open = !this.open;
	  this.solid = !this.open;
	  this.prompt = this.open ? "Close" : "Open";
	  this.turn3d(0, 0, this.open ? 90 : 0, 0.5);
	}
end
```

`promptkey` is another key than `E` (a letter or a digit) and `promptreach` how many meters away it works (3, at most 20). All three can be changed by scripts; an empty `prompt` takes it away. A client script can change what its own player sees, but the prompt only works when the part has one on the server too.

## Things in the hand

`part.attach3d(holder, x, y, z, turnx, turny, turnz, bone)` hangs a part on a player or on another part of the map. From then on it goes and turns with its holder, and its light, particles, sound, label and shadow go with it. The place and the turn are seen from the holder; what is left out is 0. In the view from the eyes a part in `right_hand` or `left_hand` is seen at the lower right or left, in front of walls the player stands at. A torch for a player who comes into the map, and a shot from the gun a player holds:

```gs2
function onPlayerEnters() {
  temp.torch = addcylinder3d(0, 0, 0, 0.08, 0.08, 0.7);
  temp.torch.color = "#805030";
  temp.torch.attach3d(player, 0, 0.1, 0.2, -20);
  temp.flame = addball3d(0, 0, 0, 0.15);
  temp.flame.color = "#ffb040";
  temp.flame.light = 8;
  temp.flame.particles = "fire";
  temp.flame.particlesize = 0.3;
  temp.flame.attach3d(temp.torch, 0, 0, 0.4);
}
```

```gs2
function onPlayerClicks3d() {
  temp.gun = find3d("gun_" @ player.account);
  if (temp.gun == null || temp.gun.holder3d != player) return;
  temp.aim = player.aim3d(60);
  if (temp.aim == null) return;
  burst3d("fire", temp.gun.x, temp.gun.y, temp.gun.z, 0.3);
  burst3d("sparks", temp.aim.x, temp.aim.y, temp.aim.z, 0.5);
}
```

- The bones of a player are `right_hand`, which it is when left out, `left_hand`, `head` and `chest`. X is to the right of the player, Y ahead and Z up while the arm hangs down; when the arm moves, the part moves and turns with it. `head` begins at the neck, about 0.33 below the middle of the head with its hair on the usual figure (0.15 on `*person.glb`), and `chest` at its lower end, 0.24 below its middle.
- The bones of an own model are found by their usual names, also with the prefixes modeling programs add. For other names the [character](../formats/a3d-maps.md#characters) says which node it is, with `hand=`, `lefthand=`, `head=` and `chest=`. Without the node the part is where the usual figure has the bone.
- A player who sees from the eyes of the character has what is in the hands before the view, on the right or on the left below the middle. What is on the head and the chest is not drawn then.
- While a part hangs on something it is not solid, does not fall, and `ray3d`, `aim3d` and clicks go through it. `solid` and `mass` keep their values and count again after `detach3d`. Its joints are taken away.
- A part with `grab=yes` that a player with a headset took by hand hangs the same way, with two differences: writing `x`, `y`, `z` or a turn, `move3d` and `turn3d` take it out of the hand, and it stays where it was last when the player goes. `onPlayerGrabs3d(hand)` and `onPlayerDrops3d(hand)` run in its script, see [Taking parts](vr-server.md#taking-parts).
- `x`, `y`, `z` and the turns give the place at this moment, on a player that of the standing figure. Writing them, `move3d` and `turn3d` change nothing; call `attach3d` again for another place.
- When the part that holds it is deleted, the part stays where it was, as after `detach3d`.
- When the player goes to another level or offline, a part that a script added is deleted, with all parts that hang on it. A part of the map file is back where it was before it was attached. To leave it behind instead, call `detach3d()` in `onPlayerLeaves`.
- The result is `false` for a holder in another map, an unknown bone, a circle of parts that hang on each other, and for a player who would hold the part the player sits on.
- To throw something: `part.detach3d();` and then `part.push3d(...)`, with a `mass`.

## Seats and vehicles

`player.sit3d(part)` puts a player on a part. The player goes wherever the part goes and stands up with `Space`.

```
box bench at=3,0,0.25 size=2,0.6,0.5 material=wood:
	function onClick3d() {
	  player.sit3d(this);
	}
end
```

A part with a mass and `drive=` is a vehicle: `drive` is its top speed in meters a second. The first player who sits on it drives with `W`, `S`, `A` and `D` or the arrow keys; players after that ride along.

```
box kart at=0,8,1 size=1.6,3,0.5 mass=600 drive=18 color=#d04030:
	function onClick3d() {
	  player.sit3d(this, 0, -0.3, 0.25);
	}
end
```

| Function | What it does |
| --- | --- |
| `player.sit3d(part, x, y, z)` | puts the player on a part; `x, y, z` is the place of the seat seen from the middle of the part. Without them it is the top of a shape, or the place of a model |
| `player.stand3d()` | lets the player stand up; `false` when the player did not sit |
| `player.seat3d()` | the part the player sits on, or `null` |

- **`onStand3d()`** runs on a part with a script when a player stands up with `Space`. `player` is the one who did.
- The front of a vehicle is its +Y side. It stands on four springs at its corners, 0.4 meters above the ground, so it needs no wheels to drive.
- Wheels, a roof or a trailer are parts of their own with a mass, held by [joints](map-land-and-physics.md#joints). Wheels only for looks are held with `weld`; keep their lowest point above the ground.
- Without a driver a vehicle brakes. In deep water it floats or sinks by its mass, and does not drive.

### Who moves a vehicle

From client 7.045 and the GameServer that belongs to it.

The `settings` line of a map says it for all vehicles with `driving=`, and a part for itself with `driving=` or, from a script at any time, with `part.driving`:

| Value | What it does |
| --- | --- |
| `driver` | the vehicle moves on the driver's own client at once. The server checks its speed and that it does not go through walls, takes it along in its own physics and shows it to everybody else. This is how it is without a value |
| `server` | the server moves it, and the driver feels the way to the server and back |
| `unchecked` | as `driver`, but the server takes every place the client says, for worlds with physics of their own. A changed client can then put the vehicle anywhere |

```
settings title="Race" driving=driver
box kart at=0,8,1 size=1.6,3,0.5 mass=600 drive=18
box tank at=9,8,1 size=3,5,1 mass=9000 drive=8 driving=server
```

- Scripts and events stay on the server in all three: `onCollide3d`, `onStand3d`, `steerx`, `speedx`, `push3d` and `warp3d` work the same, and vehicles push crates and hit each other.
- A script that changes the speed or the place of a driven vehicle now and then, as a boost or a ramp does, reaches the driver at once. While a script does that more than about once a second, the server moves the vehicle, until three seconds after the last time.
- A vehicle that a script moves by itself, with `move3d`, or with `speedx` in a timer from `steerx` and `steery`, is always moved by the server. To let the driver's client move it, give it `drive` and `drivepower` and leave the driving to them.
- The server also moves a vehicle that a joint holds to something without a mass, and the vehicles of players with a client older than 7.045.
- A client script can make vehicles for its own player alone, without the server: see [Vehicles of the client](map-clientside.md#vehicles-of-the-client).

### Who moves a loose part

From client 7.045 and the GameServer that belongs to it.

A part with a `mass` that falls, rolls or is pushed, such as a crate, a ball or a barrel, is moved by the client of the player who pushed it last or let it go with `detach3d`. That player sees it move at once. The `settings` line of a map says it for all of them with `movedby=`, and a part for itself with `movedby=` or, from a script at any time, with `part.movedby`:

| Value | What it does |
| --- | --- |
| `player` | the part moves on the client of the player at once. The server checks its speed and that it does not go through walls, takes it along in its own physics and shows it to everybody else. This is how it is without a value |
| `server` | the server moves it, and players feel the way to the server and back |
| `unchecked` | as `player`, but the server takes every place the client says. A changed client can then put the part anywhere |

```
settings title="Yard" movedby=player
ball ball at=0,6,1 size=1 mass=2
box safe at=4,6,1 size=1,1,1.4 mass=300 movedby=server
```

- **One player has a part.** Who has it keeps it while touching it and half a second longer. Another player who pushes it gets it after that; until then the server refuses, and the part goes on where the first player has it.
- The server moves it again when it lies still for half a second, when the player is more than 40 meters away, sits down, leaves the map or sends nothing for a second. A client moves at most 8 parts.
- `part.mover` is the player who has it. `part.give3d(player)` gives it to a player, also from another one, for a ball that is passed; `part.take3d()` lets the server have it.
- Scripts and events stay on the server: `onCollide3d`, `onPlayerTouchs3d`, `speedx`, `push3d` and `move3d` work the same. While a script changes a part more than about once a second, the server moves it.
- The server always moves a part that a joint holds, ragdolls, vehicles without a driver, and what players with an older client push.
- The client can lie about where a part is, within the limits. A goal, a price or damage is for the server to decide, and a part that decides one is safer with `movedby=server`.

## Building inside the game

`player.build3d(group)` lets a player change the parts of a [group](map-parts.md#group3dname) with the mouse. Without a group it is every part of the map.

| Hold | Handles | What they do |
| --- | --- | --- |
| nothing | arrows | move the part, in steps of 0.1 meters |
| `Alt` | rings | turn it, in steps of 15 degrees |
| `Shift` | knobs on its sides | change its size, in steps of 0.1 meters; a model grows as a whole |

A click chooses a part and `Delete` deletes it. On a touch screen a tap on the chosen part changes between arrows, rings and knobs. Walking and the camera work as always. While a player builds, clicks do not run `onClick3d`.

| Function | What it does |
| --- | --- |
| `player.build3d(group)` | begins building; `false` when the player is in no 3D map |
| `player.endbuild3d()` | ends it; `false` when the player did not build |
| `player.chosen3d()` | the part the player chose, or `null` |
| `player.chosen3d(part)` | chooses a part for the player, for example one that was just added |

In this map a click on the first box gives a player a new block to build with, and who runs into the second one ends building and keeps what was built:

```
box new_block at=2,0,0.5 color=#40a0ff:
	function onClick3d() {
	  temp.at = player.place3d();
	  temp.block = addbox3d(temp.at.x, temp.at.y + 3, temp.at.z + 1);
	  temp.block.group = "house_" @ player.account;
	  player.build3d(temp.block.group);
	  player.chosen3d(temp.block);
	}
end
box keep_house at=4,0,0.5 color=#40c060:
	function onPlayerTouchs3d() {
	  player.endbuild3d();
	  server.savestring("house_" @ player.account, save3d("house_" @ player.account));
	}
end
```

- The server checks every change: the part has to be in the group and at most 60 meters away, and no side can be longer than 200 meters.
- Nothing is saved by itself. [`save3d`](map-parts.md#save3dgroup) gives the text of a group.

## Bodies

From client 7.045 and the GameServer that belongs to it.

Any model can be the character of a player: a car, a dragon, a spider, a ball. What its body is like stands on its [`character` line](../formats/a3d-maps.md#bodies), and `player.character3d` gives it to a player like any other. The server uses the size of that body for what the player runs into, stands on and pushes, for parts that notice players, and for `aim3d`.

`player.body3d(name, value)` changes one value of the character for this player alone; everybody sees it, also who comes later. The names are those of the `character` line but `file`: the size and the eyes, `speed`, `jumpheight`, `flies`, `weight`, the names of animations and bones, `height` and the rest. `player.body3d(name)` gives the value that counts now, `player.body3d(name, "")` brings back that of the map, and another `player.character3d` ends all changes.

```gs2
function onPlayerTouchs3d() {
  player.character3d = "slime";
  player.body3d("height", 3);
  player.body3d("speed", 9);
}
```

- The result is `false` for a name that is none, for a value with `;`, `=` or a quotation mark in it, and when all changes together are longer than 1000 characters. Asking for a name that is none gives `null`.
- `player.walk3d(speed, jump, fallspeed)` counts more than the character.
- Feet that step, wheels, rolling and leaning follow from the way the player makes. Nothing of it is sent; every client works it out for the players it shows.
- `player.swing3d` needs an arm bone, and `player.animate3d` plays any animation of the model.

## Shots

From client 7.045 and the GameServer that belongs to it.

What a player sees is a little old: the messages of the server take time, and other players and parts are drawn on their way between two known places. When the player clicks, the target is somewhere else on the server. So the server keeps where all players and moving parts were during the last second, and tests a shot against the map as that player saw it.

| Function | Where it counts |
| --- | --- |
| `player.aim3d(reach)` | always where the player saw the target |
| `ray3d`, `sweepball3d`, `sweepbox3d` | in `onPlayerClicks3d`, `onClick3d` and `onPrompt3d`, where the player of the event saw the target; everywhere else as the map is now |
| `player.shoot3d(x, y, z, tox, toy, toz, radius, group)` | always where this player saw the target, for weapons of your own that shoot from a timer or a `triggerserver` |

`player.shoot3d` gives the first thing on the way, or `null`: an object with `part` or `player`, and with the values of [`sweepball3d`](map-parts.md#sweepball3dx-y-z-tox-toy-toz-radius-group). Without a `radius` it is a thin line. With a `group` it goes through the parts and players [that group goes through](map-land-and-physics.md#groups-that-go-through-each-other). A way is at most 200 meters long.

```gs2
function onPlayerClicks3d() {
  temp.aim = player.aim3d(1);
  if (temp.aim == null) return;
  temp.hit = player.shoot3d(temp.aim.fromx, temp.aim.fromy, temp.aim.fromz,
    temp.aim.fromx + (temp.aim.x - temp.aim.fromx) * 80, temp.aim.fromy + (temp.aim.y - temp.aim.fromy) * 80, temp.aim.fromz + (temp.aim.z - temp.aim.fromz) * 80, 0.1);
  if (temp.hit != null && temp.hit.player != null) temp.hit.player.push3d(0, 0, 8);
}
```

- The server measures the delay itself and takes nothing the client says about it. It goes back at most 0.25 seconds; `rewind=0.4` in the `settings` of the map allows more, up to 1, and `rewind=0` lets every hit count where the target is now.
- With a long way back a player can be hit just after going behind a wall. A smaller `rewind` makes that rarer, but then players far away have to aim ahead.
- A player who was put somewhere, as by `warp3d`, is never hit at the old place. What stands still and what the player's own client moves count where they are.
- `hits3d` only tells which groups stop each other, so it has no time. A click names the part itself, and the server checks that the place clicked is near the player.
- A thing that flies for a while, such as a thrown ball, is tested piece by piece with `sweepball3d` in a timer, as the map is then; use `player.shoot3d` for its first piece.

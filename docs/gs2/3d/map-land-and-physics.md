# Land and physics of 3D maps (server)

Land that scripts dig and build on, parts that fall and roll, joints between parts, and figures that fall over. Needs client 7.043 or newer and a GameServer that has it; see [versions](README.md#versions). Everything here is **server side**.

## Contents

- [Blocks and land](#blocks-and-land)
- [Physics](#physics)
- [Groups that go through each other](#groups-that-go-through-each-other)
- [Joints](#joints)
- [Ragdolls](#ragdolls)

## Blocks and land

A map can have land made of cells that players dig and build on, as blocks or as smooth ground. It needs no models. One line for each kind of block, then one `blocks` line for the land:

```
block grass picture=grass_side.png top=grass_top.png
block stone color=#8c8f96
block glass color=#c8ecff70 seethrough=yes
blocks land at=0,0,0 size=160,160,56 ground=17 rise=26 hill=52 caves=0.45 seed=11 layers=grass,dirt,dirt,stone
```

| Value of `block` | What it does |
| --- | --- |
| `color=`, `picture=` | look of the block; small pictures (16 x 16) stay sharp |
| `top=`, `topcolor=` | another look for the upper side; on smooth land for what lies flat |
| `glow=`, `metal=`, `rough=`, `tile=` | as in `materials=`; `tile` is how many meters the picture covers |
| `seethrough=yes` | glass, leaves: the blocks behind stay visible |

| Value of `blocks` | What it does |
| --- | --- |
| `at=`, `size=` | middle of the floor, and the size in meters (64,64,32 when left out) |
| `cell=` | size of a block in meters, 1 when left out |
| `smooth=yes` | a smooth surface in place of blocks |
| `ground=` | height of the lowest ground in meters; 0 leaves the land empty for a script to fill |
| `rise=`, `hill=` | how high hills go above that, and how wide they are |
| `caves=` | 0 to 1, how many caves |
| `layers=` | kinds from the top down; the last one fills the rest |
| `seed=` | another number gives another land; the same one always the same |

A map takes 127 kinds of blocks and as many that are see-through, and lands of up to 33,554,432 cells. The lowest layer cannot be dug away.

| Function | What it does |
| --- | --- |
| `getblock3d(blocks, x, y, z)` | the kind at a place, empty for air |
| `setblock3d(blocks, x, y, z, kind)` | puts a block, or takes it away with `""`; returns whether something changed |
| `fillblocks3d(blocks, x, y, z, tox, toy, toz, kind)` | the same for all blocks between two corners; returns how many changed, -1 for a kind the map does not have |
| `shapeblocks3d(blocks, x, y, z, radius, amount, kind)` | digs (`amount` below 0) or raises (above 0) in a ball; -1 and 1 do it at once, on smooth land smaller ones little by little |
| `blockground3d(blocks, x, y)` | height of the highest block there, or `null` |
| `saveblocks3d(blocks)`, `loadblocks3d(blocks, text)` | what scripts changed, as a text, and back |
| `noise3d(x, y, z, seed)` | smooth noise from 0 to 1 for land of your own, always the same for the same numbers |

`blocks` is the name of the `blocks` line, places are meters of the map. A click that breaks a block, or puts one against it with `0.5` in place of `-0.5`:

```gs2
function onPlayerClicks3d() {
  temp.aim = player.aim3d(7);
  if (temp.aim == null || temp.aim.part == null || temp.aim.part.group != "land") return;
  temp.way = -0.5;
  setblock3d("land", temp.aim.x + temp.aim.normalx * temp.way, temp.aim.y + temp.aim.normaly * temp.way, temp.aim.z + temp.aim.normalz * temp.way, "");
}
```

`normalx`, `normaly` and `normalz` say which way the side that was hit faces; they are 0 for players and for nothing. The land is sent in pieces of 16 x 16 x 16 cells, and only pieces that change are sent again. They are parts of the group with the land's name; change them with these functions only. `save3d` leaves them out. Changes are gone when the server starts again unless a script saves them: `server.savestring("land", saveblocks3d("land"))`. A loop over a large land should `sleep()` now and then.

## Physics

A part with a `mass` falls, rolls, tips over and pushes others with a mass. All solid parts without one stand still and stop it. In the map file it is one word:

```
box floor size=40,40,1 at=0,0,-0.5
ball ball at=0,6,4 size=1 mass=2 color=#e04040:
	function onCollide3d(other, speed) {
	  if (speed > 3) this.push3d(0, 0, 2);
	}
end
```

- In a box or cylinder with `material=water` that is not solid, parts with a mass float when they are lighter than water, which weighs 1000 kilograms a cubic meter: a crate of 1 meter with `mass=500` lies half in it, one with `mass=2000` sinks.
- `push3d` adds to the speed and the `speed` properties set it: `part.push3d(0, 0, 6)` lets it jump. The fastest speed is 200 meters a second.
- A part that scripts move with `move3d` or `turn3d` pushes parts with a mass away and carries what stands on it. When such a part has a mass itself, it falls on after the movement.
- **`onCollide3d(other, speed)`** runs on a part with a script when it begins to touch another part and one of the two has a mass. `speed` is how fast they met, in meters a second.
- Only solid parts take part. With `solid = false` a part with a mass stands still.
- `gravity=` in the `settings` of the map is how fast falling gets faster: 9.81 without it, 1.6 as on the moon, 0 for none.
- The server knows where everything is, so all players see the same. What a player pushes or drops moves on their own client at once, see [Who moves a loose part](map-players.md#who-moves-a-loose-part); all others get new places ten times a second and draw the way between.
- It waits while nobody is in the map. A part that falls below a height of -1000 is deleted. At most 2000 parts with a mass move in a map.
- Models need a `.glb` file. With a mass the model is as if wrapped tightly in cloth, without its hollows; without one all of its triangles count. A model with `col_` meshes uses only these.

## Groups that go through each other

From client 7.045 and the GameServer that belongs to it.

Every solid part and every player is in a group for collisions: parts in `parts` and players in `players` until something else is said. All groups stop each other, also themselves, except the pairs that a script or the map names.

| Name | What it does |
| --- | --- |
| `part.hitgroup` | the group of the part, read and write |
| `player.hitgroup3d` | the group of the player, read and write, until the player leaves the map; an empty text is `players` again |
| `hits3d(one, other, false)` | lets two groups go through each other, for everybody; `true` lets them stop each other again. It gives `false` for a name that is none, or beyond 256 pairs |
| `hits3d(one, other)` | whether they stop each other |

```gs2
function onCreated() {
  hits3d("red", "reddoor", false);
  find3d("gate").hitgroup = "reddoor";
}
function onPlayerEnters() {
  if (player.clientr.team == "red") player.hitgroup3d = "red";
}
```

In the map file it is a line for each pair, and a word on the parts:

```
nohit red reddoor
box gate at=0,8,1.5 size=3,0.3,3 hitgroup=reddoor
```

- A name has up to 32 letters, digits, `_`, `.` and `-`, in any case. It has nothing to do with `group`, by which scripts find parts.
- A rule counts at once for parts with a mass, for players and for vehicles, which are in the group of their part. What lies on something it goes through now falls. Players never stop each other.
- `player.shoot3d` with a group goes through the parts and players that the group goes through.
- `ray3d`, `ground3d`, `aim3d`, clicks and the ways of `walk3d` and `path3d` do not look at groups.
- The land of `blocks` is always in `parts`.
- A player walks on their own computer, so a door for one team keeps out honest players; what is behind it is still for the server to check.

## Joints

A joint holds two solid parts together. One of them needs a mass; the other can stand still, as the frame of a door does.

| Kind | What it does |
| --- | --- |
| `weld` | the parts stay as they are to each other |
| `hinge` | they turn around an axis through a point: doors, wheels, mills |
| `ball` | they turn in every direction around a point: chains, lamps |
| `rope` | two points get no farther from each other than they were |
| `spring` | two points swing back to the distance they had |

In a map, a door that players push open and a mill that turns by itself:

```
box frame at=0,0,1.25 size=0.2,0.2,2.5
box door at=0.6,0,1.25 size=1,0.1,2.4 mass=20 material=wood
joint doorhinge kind=hinge one=frame other=door at=0,0,1.25 axis=0,0,1
box post at=8,0,2 size=0.4,0.4,4
box wings at=8,-0.4,4 size=4,0.1,0.4 mass=10
joint mill kind=hinge one=post other=wings at=8,-0.4,4 axis=0,1,0 motor=45 force=1000
```

| Function | What it does |
| --- | --- |
| `joint3d(kind, one, other, x, y, z, tox, toy, toz)` | joins two parts where they are now and returns the joint's number, `0` when that is not possible. `x, y, z` is where it holds, the middle of `one` when left out. The last three are the axis of a hinge, or the other end of a rope or spring |
| `unjoint3d(joint)` | takes a joint away, given by its number or its name in the map |
| `motor3d(joint, speed, force)` | drives a hinge: degrees a second, and how strong (`1000` when left out). `motor3d(joint, 0)` brakes it, `motor3d(joint, 0, 0)` lets it turn freely |

- Two parts with a joint between them go through each other, so a door does not get stuck in its frame.
- When one of the parts is deleted, its joints are gone too. `save3d` does not write joints.

## Ragdolls

A ragdoll is a figure of eleven parts with ball joints that falls over like a body.

| Function | What it does |
| --- | --- |
| `player.ragdoll3d()` | the player falls over and lies until `player.stand3d()`. Returns the chest of the figure, or `null` |
| `ragdoll3d(x, y, z, turn, group, character)` | puts a figure with its feet at a place and returns the list of its parts, the chest first. `character` is the name of a `character` line of the map, its first one when left out |

```gs2
function knockOut(player) {
  temp.chest = player.ragdoll3d();
  if (temp.chest != null) temp.chest.push3d(0, 6, 4);
  sleep(4);
  player.stand3d();
}
```

- The figure of a player goes away when the player stands up or leaves the map. Figures of `ragdoll3d(x, y, z)` stay until a script deletes them.
- The figure looks like the character of the player, with its size. The model needs bones with the usual names for hips or chest, and for upper arms and upper legs (`upperarm_l`, `LeftUpLeg`, `thigh.R` and the like); elbows, knees and head bend when they have bones too. Without them the figure is made of simple shapes. A character with a [body of its own](map-players.md#bodies) falls over in one piece then, with its `weight`; the list has one part.
- The parts are normal ones: scripts can push and join them. Their colors are only seen on a figure of simple shapes. Setting `visible` of the chest to `false` hides the whole figure.

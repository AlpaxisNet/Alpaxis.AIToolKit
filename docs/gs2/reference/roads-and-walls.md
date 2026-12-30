# Roads and walls in scripts

Roads and walls of `.apx` levels and `.apm` maps in scripts: surfaces at a height, bridges and ramps, and walls along a line. What they look like in the file is in [Roads and walls](../formats/apx-levels.md#roads-and-walls).

Client side these are there from client 7.045, server side from GameServer 1.0.179. In a level or on a map of an older format the names below are ordinary variables.

## Finding them

Both sides:

| Name | Gives |
| --- | --- |
| `level.findstructure(name)` | the road or wall of that name, in any case of its letters, or `null` |
| `level.structures` | an array of all of them |
| `level.structureat(x, y, z)` | the road or wall somebody stands on at a place, or `null` for the ground |
| `level.heightat(x, y, z)` | how high over the ground somebody stands there, 0 for the ground |
| `level.isblockedat(x, y, z)` | whether something stops somebody there: a road, wall, rail or pillar, and where no road is under the feet the tile |
| `player.structure` | the road or wall the player stands on, or `null` |

- `x` and `y` are the place of the feet in tiles, on a map in the tiles of the map. The feet of a player are at `player.x + 1.5` and `player.y + 2`.
- `z` is the height of the feet before. It decides between on and under: with `z` 4 a place on a bridge of height 4 gives the bridge, with 0 the ground below it. Up to 1 tile over `z` is stepped onto. Without `z` it is 0. A large one, such as 100, gives the highest road or wall.
- On a map its own roads and walls come first, then those of its levels: on the server of the loaded ones, on the client of those the player has been sent.

`player.z` and `this.z` of an NPC are the height of the feet, also on a road.

## A road or wall

| Name | Meaning |
| --- | --- |
| `name` | its name |
| `kind` | `road` or `wall` |
| `pointcount` | how many points its line has |
| `width`, `height` | as in the file, where a point has none of its own |
| `visible`, `solid` | as in the file |
| `getvalue(name)` | any value by its name in the file, such as `getvalue("rails")`; empty for one that is not set |
| `getpoint(index)` | a point as `{x, y, z}`, from 0; `null` beyond the last one |

The points are those of the file: a road of a level has them in tiles of that level, also when the level is on a map, and a road of a map in tiles of the map.

## Changing them

Server side only. A change reaches everyone in the level at once, and lasts until the level is loaded again. The file stays as it is until `savelevel`.

| Name | Does |
| --- | --- |
| `width`, `height`, `visible`, `solid` | can be written |
| `setvalue(name, value)` | changes a value by its name in the file; `false` when there is none of that name |
| `setpoint(index, x, y, z)` | moves a point; without `z` it keeps its height. `false` when there is no such point |
| `setpoints(points)` | another line in place of the whole one: the points as in the file, with a vertical bar between them, see the example below. Gives how many points it has |
| `level.addstructure(kind, name, points)` | adds a road or wall and gives it; `null` when the name is taken, or has other characters than letters, digits, `_` and `-` |
| `level.removestructure(structure)` | takes one away; `true` when it was there |

```gs2
function onCreated() {
  temp.road = level.addstructure("road", "path", "10 5|20 5 3 corner|30 9 3");
  temp.road.setvalue("top", "asphalt.png");
  temp.road.setpoints("10 5|30 5 3");
}
```

A drawbridge that opens for a while:

```gs2
function onOpenBridge() {
  temp.bridge = level.findstructure("drawbridge");
  if (temp.bridge == null) return;
  temp.bridge.visible = false;
  temp.bridge.solid = false;
  scheduleevent(10, "CloseBridge");
}

function onCloseBridge() {
  temp.bridge = level.findstructure("drawbridge");
  temp.bridge.visible = true;
  temp.bridge.solid = true;
}
```

- Every change sends all roads, walls and settings of the level or map again. Do not change one many times a second in a map with hundreds of them.
- Whoever stands on a road that is taken away falls. An NPC stays at its height until it moves or a script sets its `z`.

## Walking and shots

- NPCs that move with `move()` keep to what they stand on: up a ramp their `z` rises on both sides. An NPC whose position a script sets keeps its `z`; `this.z = level.heightat(this.x + 1.5, this.y + 2, this.z)` puts it on the road.
- `onwall`, `onwall2` and `onwallpath` ask at the height of the NPC that asks, and on the client at the height of the own player in a player's scripts. A level's own function (`level.onwall`) asks at the ground on the server.
- NPCs and players more than 2 tiles higher or lower are in nobody's way where a road is above the ground.
- `onwater` on the server asks for the tile on the ground. On the client the own player is not in water on a bridge over it.
- Shots end at walls at their own height, and on the road they come down on.
- `findpathinarray` works on your own array. Fill it with `level.isblockedat(x, y, z)`, and it leads over or under a bridge.

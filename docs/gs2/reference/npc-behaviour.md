# NPCs that walk by themselves (server)

> From the GameServer that belongs to client 7.045. A server can run an older one; ask before you use these names.

NPCs that patrol, wander, follow, flee and notice players by themselves, on the server. The same functions work for NPCs of 2D levels and maps and for parts of 3D maps. Places and speeds are in tiles in 2D and in meters on a 3D map.

```gs2
function onCreated() {
  this.walkingspeed = 4;
  this.sightrange = 8;
  watchplayers();
  patrolpath({{20, 30}, {40, 30, 3}, {40, 45}}, "back");
}
function onPlayerNoticed(pl) {
  this.chat = "Stop!";
  followtarget(pl);
}
function onTargetLost(target) {
  this.chat = "";
  patrolpath({{20, 30}, {40, 30, 3}, {40, 45}}, "back");
}
```

## Functions

| Function | What it does |
| --- | --- |
| `patrolpath(points, mode)` | walks from point to point; `mode` is `loop` (when left out), `back` for back and forth, or `once`. A third number of a point is the wait there in seconds; on a 3D map points are `{x, y, z}` and the wait is the fourth |
| `wanderaround(radius)` | walks around the place where it is now, with pauses |
| `followtarget(target)` | goes after a player or an NPC |
| `fleefrom(target)` | keeps away from a player or an NPC |
| `walktoplace(x, y)` | walks to a place; `walktoplace(x, y, z)` on a 3D map |
| `stopwalking()` | ends any of these where the NPC is |
| `watchplayers()`, `stopwatching()` | begins and ends noticing players, also while the NPC walks |

- A new call replaces what the NPC did before. All but `stopwatching` return `true` when they were accepted, `stopwalking` when there was something to end.
- The NPC goes around walls, chests and NPCs that block. Players are not in its way, and water is no wall in 2D.
- A search looks at up to 4000 tiles; send the NPC from point to point for longer ways. On a 3D map the rules of [walk3d](../3d/map-parts.md#walking) count, and `onWalkEnds3d` runs too.

## Settings

Variables of the NPC, read while it walks, so they can change at any time. One that is not set has the usual value.

| Setting | Usual value | What it is |
| --- | --- | --- |
| `this.walkingspeed` | `5`, on a 3D map `2` | the speed a second, from the next way on |
| `this.walkingpause` | `1` | seconds at each point of a patrol and between the ways of `wanderaround` |
| `this.walkingani`, `this.standingani` | `walk`, `idle` | the animations; NPCs without a character's look, and models without these animations, keep theirs |
| `this.followdistance` | `3` | how close `followtarget` goes |
| `this.followrange` | `20` | beyond this `followtarget` gives up |
| `this.fleedistance` | `10` | how far `fleefrom` goes away |
| `this.sightrange` | `10` | how far it notices players |
| `this.sightangle` | `120` | how wide it looks, in degrees; `360` is all around |
| `this.walksalone` | `false` | whether it goes on when no player is near |

## Events

| Event | When |
| --- | --- |
| `onWalkArrives(x, y)` | it is at the place, at a point of its patrol, at its next place of wandering, close enough to its target or far enough away; with `z` on a 3D map |
| `onWalkStuck(x, y)` | there is no way to that place. `walktoplace` ends; the others try again every 2 seconds, and the event comes again only after it walked |
| `onTargetLost(target)` | the target left the level or is beyond `followrange`; following or fleeing ends |
| `onPlayerNoticed(player)` | `watchplayers`: a player is in range and angle, without a wall between |
| `onPlayerLost(player)` | a player it noticed is out of sight for 1.5 seconds, or gone |

Up to 4 ways are searched in one pass of the server; other NPCs wait for their turn. NPCs that call none of these functions cost nothing.

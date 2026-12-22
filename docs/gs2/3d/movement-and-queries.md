# Movement, collision and world queries

What the engine gives a script for moving objects and asking the world questions. The query functions are registered and compile, but no script has been seen calling them: treat their results as unconfirmed.

## movetype

`movetype` is a write-only property of a `GameObject` (see [objects](objects-and-events.md#gameobject)). It chooses the engine's movement for the object:

| Value | Engine class | Notes |
| --- | --- | --- |
| `interpolate` | `GameMovementInterpolate` | An object whose steps are drawn smoothly and whose received states are blended in. |
| `list` | `GameMovementList` | Moves the object along a **list of straight stretches** (each with a start, the way still to go, the time left, and an option to turn the object into the direction of travel). |
| `rigid` | `GameMovementRigid` (over `TMovementRigid`) | A **rigid body** with convex collision shapes (contacts, motion state). |
| anything else, `""` | none | The movement is removed. |

Setting a value removes the previous movement and makes the new one. The three classes are the engine's own and **have no script members**: a script can choose the movement but cannot add stretches to a `list`, set a rigid body's mass or forces, or read the gravity and liquid values the movements keep. The game server sends no movement type for the scene's objects, and an empty one (`""`, no movement) for other players, so these movements matter mostly for objects a script gives a `movetype`.

If you place an object yourself every frame, set `movetype = ""` first so the engine does not move it as well.

## Doing your own movement

The engine does not simulate a character for a script. A script that moves one (the player, an NPC) does it on a timer:

- Run the timer faster than the simulation step and simulate in **fixed steps** (for example `0.05` seconds), so speed does not depend on the frame rate.
- Draw between the last two steps (interpolate), or the character visibly jumps.
- Cap the elapsed time of one frame so a stall does not teleport the character.

This is a general technique, not something the engine documents. The query functions below can replace a hand-made ground table.

## World queries

Global functions. A position is `"x y z"`; a box is the text the engine reads as a box. `types` is a comma list of `static`, `environment`, `terrain`, `interior`, `water`, `trigger`, `marker`, `decalmanager`, `gamebase`, `shapebase`; an unknown name is ignored.

| Function | Returns | Meaning |
| --- | --- | --- |
| `get3DScreenPosition(position, clipped)` | text `"x y z"` | The screen place of a world position. `clipped` leaves out what is not in view. |
| `get3DObjectAt(x, y, box)` | object | The object under a screen place. `box` tests the boxes of the objects instead of their shapes. |
| `get3DObjectAtMouse(box)` | object | The same under the pointer. |
| `get3DObjectByRay(start, end)` | object | The first object a ray meets. |
| `get3Dobjectsbyradius(position, radius, types)` | array | The objects within a radius. |
| `get3Dobjectsbybox(box, types)` | array | The objects within a box. |
| `castRay(start, end, types)` | array `[object, point, normal, t]` | The first hit, or nothing. The controlled object does not count. |
| `getdropz(position)` | number | The height of the ground below a position; `0` when there is none. |

The object queries give the object with the members `collision.t`, `collision.point`, `collision.normal` and `collision.face` set.

```gs2
// A camera wall check and a label over an object
temp.hit = castRay(temp.cameraPos, temp.targetPos, "static,interior,terrain");
temp.screen = get3DScreenPosition(temp.shape.position, true);
```

Use `get3DScreenPosition` for labels over objects, `castRay` for line-of-sight and camera collision, and `getdropz` to put something on the ground.

## Collision, mounts and liquid: events

Raised on the object (see the [event table](objects-and-events.md#events)). The arguments are:

| Event | Raised when | Arguments |
| --- | --- | --- |
| `onCollision` | An object touched another (from a scene object) | the other object, the offset, its length |
| `onCollision` | A movement hit something | an empty object, the change of velocity, the speed |
| `onImpact` | A movement hit something hard | an empty object, the change of velocity, the speed |
| `onEnterLiquid` | The object came into a liquid | the share of it that is in the liquid (a number), the kind of liquid (an integer) |
| `onLeaveLiquid` | It left the liquid | the kind of liquid |
| `onMount`, `onUnmount` | The object was mounted on, or taken off, another | the object, the node |

These are raised by the engine's movement classes, so they matter for objects with a `movetype`. **Not run** in a live world.

# Objects and events

The objects a client script can reach in a 3D world, their members, and the events the engine raises.

## The object tree

Class chain (a member of a base class works on every derived class):

```
TScriptVar > SimObject > SceneObject > GameObject > Camera
                      > SimGroup > GameConnection
                      > Sun
            SceneObject > Sky
```

| Variable | What it is |
| --- | --- |
| `ServerConnection` | The connection (`GameConnection`). It is a script variable, not an object you create; check it with `isobject("ServerConnection")`. |
| `ServerConnection.camera` | The connection's camera. Empty until the server assigns one. |
| `MissionGroup` | The mission's objects (`SimGroup`). Iterable: `for (temp.object : MissionGroup)`. Check with `isobject("MissionGroup")`. |

An engine object's script variable carries the object's name, also one assigned after the object was made.

### Finding an object by name

The server's own objects are named `Sun`, `Sky` and `TestCamera`, plus the scene's model and any `Objects` of the manifest ([Scenes and assets](scenes-and-assets.md#what-the-server-sends-at-login)). Other players' objects are `G3DPlayer_...` ([Multiplayer](multiplayer.md)).

```gs2
function findMissionObject(temp.wanted) {
  if (!isobject("MissionGroup")) return NULL;
  for (temp.object : MissionGroup) {
    if (temp.object.name == temp.wanted) return temp.object;
  }
  return NULL;
}
```

## SceneObject

| Member | Type | Access | Meaning |
| --- | --- | --- | --- |
| `position` | text `"x y z"` | read, write | Place in the world. |
| `forwardvector` | text | read | Direction the object faces. |

## GameObject

A `GameObject` is a `SceneObject` with a shape.

| Member | Type | Access | Meaning |
| --- | --- | --- | --- |
| `eulerrotation` | text `"pitch 0 yaw"` | read, write | Rotation around the axes, in radians. |
| `scale` | text `"x y z"` | read, write | Scale per axis. |
| `shape` | text | read, write | Shape file (`.dts`, `.dif`). |
| `shadow` | boolean | read, write | Whether the shape casts a shadow. |
| `movetype` | text | **write only** | `interpolate`, `list` or `rigid`; any other text removes the movement. See [Movement](movement-and-queries.md#movetype). |
| `vertexshader` | text | read, write | GLSL vertex shader of the shape. See [Sky, sun, fog and shaders](sky-sun-and-shaders.md#shaders-on-shapes). |
| `pixelshader` | text | read, write | GLSL fragment shader of the shape. |
| `findimg(index)` | function | | The object's show image with that index; made if there is none. |
| `hideimg(index)` | function | | Removes the show image with that index. |
| `hideimgs(first, last)` | function | | Removes the show images in that index range. |

```gs2
temp.shape = findMissionObject("Well");
temp.shape.scale = "2 2 2";
temp.shape.eulerrotation = "0 0 1.57";
temp.shape.shadow = !temp.shape.shadow;
```

`GameObject` is also what a remote player is.

## Show images on 3D objects

`findimg(index)` on a `GameObject` gives a show image with the members of a 2D show image (see [client objects](../reference/client-objects.md)) and these two:

| Member | Type | Meaning |
| --- | --- | --- |
| `attachnode` | text | The node of the shape the image is attached to. |
| `is3dlight` | boolean | Whether the image is a light. |

```gs2
// A warm light on the shape's first mount node
with (temp.shape.findimg(200)) {
  is3dlight = true;
  attachnode = "mount0";
  red = 1; green = 0.7; blue = 0.3;
}
temp.shape.hideimg(200);   // removes it
```

Limits: text images ignore the blend mode, and an image cannot show another 3D object's picture. Showing images on 3D objects is connected but **not seen on screen**.

## Events

| Event | Raised on | Parameters |
| --- | --- | --- |
| `onGame3DLoginStep` | the script universe | the step (phase): 2 when the ghost download begins; 6 is the useful 3D-view-entry hook |
| `on3DEnabled` | the client weapons, the NPCs around the player and the script universe | (client 7.043) |
| `on3DDisabled` | the same | the reason, empty after `disable3d()` (client 7.043) |
| `onGhostAlwaysStarted` | the server connection | the object count |
| `onGhostAlwaysObjectReceived` | the server connection and the script universe | |
| `onRCChat` | the script universe | message |
| `onRPGMessage` | the script universe | message |
| `onAdd`, `onRemove` | a game object | |
| `onMount`, `onUnmount` | a game object | the object mounted on, the node |
| `onCollision` | a game object | the other object (empty for the world), offset or velocity change, length or speed |
| `onImpact` | a game object | empty, velocity change, speed |
| `onEnterLiquid` | a game object | coverage, liquid type |
| `onLeaveLiquid` | a game object | liquid type |
| `onEndAnimation` | a shape | thread name |
| `onInputEvent` | a `GuiInputCtrl` | device, key or action |

The events were **not run**.

## Not reachable from scripts

Water blocks, terrain, foliage, trees and sun flares are drawn by the engine but have **no script members** of their own. The engine library has no vehicle classes.

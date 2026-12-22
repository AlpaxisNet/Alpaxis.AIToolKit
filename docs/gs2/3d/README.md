# Alpaxis 3D development

What client-side GS2 can do on an Alpaxis 3D server of the Alpaxis network, and how the server describes a 3D scene to the client.

## Pages

- [Scenes and assets](scenes-and-assets.md) - The server option `g3dscene`, the scene manifest (`.json`), what the server preloads, limits, joining a 3D server.
- [Objects and events](objects-and-events.md) - The object tree (`ServerConnection`, `MissionGroup`), `SceneObject`, `GameObject`, show images on shapes, the engine events.
- [Camera and input](camera-and-input.md) - The connection's camera, camera modes, angles, keyboard and mouse, `ActionMap`.
- [Movement, collision and world queries](movement-and-queries.md) - `movetype`, collision and liquid events, ray casts, picking, ground height.
- [Sky, sun, fog and shaders](sky-sun-and-shaders.md) - `Sky` and `Sun` members, storms and fog volumes, GLSL on shapes, the world clock.
- [3D controls and editors](controls-and-editors.md) - `GuiShapeNameHud`, `GuiPlayerView`, `GuiMapOverviewCtrl`, `GuiGraal3DCtrl`, `GuiInputCtrl`, `Terraformer`, `TerrainEditor`, `WorldEditor`.
- [Multiplayer](multiplayer.md) - Reporting the player's pose, remote players as objects, the pose atlas.
- [3D API reference](api-reference.md) - Every name in one place, and what has no script members.

What was checked, and what was not:

| Mark | Meaning |
| --- | --- |
| (no mark) | The name, type and access are confirmed. |
| **Not run** | The feature is connected and compiles, but nobody has seen it run in a live 3D world (the editors, the world queries, the example scripts). Treat what it does as unconfirmed. |
| **Convention** | Not enforced by the engine: a habit of the world's scripts (for example the clock flag). |

**No page here was run against a live 3D client.**

## Which clients have it

State of the 3D build per platform:

| Build | 3D |
| --- | --- |
| Windows | Joins a 3D server, draws sky and shapes. |
| Linux | Loads and runs. Needs `libGL`, `libGLU` and `xmessage`. |
| Web | Runs, through a translated OpenGL on a canvas of its own. |
| Android | The engine loads and draws through an OpenGL translation library and was seen rendering on an emulator. Treat it as experimental. |

Mission editing (`TerrainEditor`, `WorldEditor`) and `GuiMapOverviewCtrl` are desktop builds only. Scripts that use a 3D class on a client without the 3D engine fail, so check [`isgraal3d`](scenes-and-assets.md#joining-a-3d-server) first.

## Mental model

- A 3D server describes **one scene**. The server sends a few objects at login (a sun, the scene's model, a camera, a sky); the client then holds them under `MissionGroup`.
- The client is a Torque-style object tree: `ServerConnection` (the connection), its `camera`, and `MissionGroup`.
- Visuals are changed by **client-side GS2**: you assign text properties such as `position` and `cameramode`.
- The server does not simulate characters. A client reports its own pose; see [Multiplayer](multiplayer.md).

## Conventions

| Topic | Convention |
| --- | --- |
| Vectors | Text `"x y z"`, numbers separated by spaces. A missing or unreadable number is `0`. |
| Colors | Text `"r g b a"`, each `0` to `1`; the alpha is `1` when left out. |
| Angles | Radians. `eulerrotation` is `"pitch 0 yaw"`: a positive pitch looks down, and the yaw turns +Y towards +X. |
| Time | `timevar2` (seconds with decimals). |

## Waiting for the world

The mission arrives after a weapon starts, so poll on a timer and check both objects before every use:

```gs2
//#CLIENTSIDE
function onCreated() {
  setTimer(0.25);
}

function onTimeout() {
  setTimer(0.25);
  if (!isobject("ServerConnection") || !isobject("MissionGroup")) return;
  temp.camera = ServerConnection.camera;
  if (temp.camera == NULL) return;   // empty until the server assigns one
  // work with the scene here
}
```

Objects can be replaced (a reconnect, a resource reload): do not keep a reference for good, find the object again by name.

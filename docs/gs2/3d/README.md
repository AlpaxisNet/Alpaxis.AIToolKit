# Alpaxis 3D development

Worlds in 3D: maps that server scripts build and change, scenes, and what client scripts can do in them.

There are two ways to work in 3D:

| | [3D maps](maps-in-short.md) (`.a3d`) | Scenes and engine objects |
| --- | --- | --- |
| What it is | A text file with parts, land, lights, characters and scripts. Server scripts move and change the parts for everybody. | A `.json` scene, and client scripts that change the objects of the engine (`Sky`, `Sun`, `Camera`, `GameObject`) |
| Players | Walk, jump, swim, crouch, fly, sit, drive and build without a script | Report their own pose; see [Multiplayer](multiplayer.md) |
| Where | Every server: `player.enable3d("harbor.a3d")` | A 3D server, or `enable3d()` with a scene |
| Angles, places | Degrees; `x`, `y`, `z` as numbers in meters | Radians; one text `"x y z"` |

**Begin with 3D maps** for anything new. The two do not mix: `find3d` finds parts of a map, `MissionGroup` holds the objects of a scene.

## Pages

3D maps:

- [3D maps on one page](maps-in-short.md) - The file, all functions, properties and events in short, usual mistakes, a complete example. Read this first.
- [The .a3d format](../formats/a3d-maps.md) - Every element of the file and its values.
- [Parts (server)](map-parts.md) - Which map a script works in; add, find, move, turn and change parts; light and weather; walking; scripts on parts.
- [Players (server)](map-players.md) - Moving, crouching, flying, falling, cameras, characters and their bodies, clicks and prompts, things in the hand, seats and vehicles, who moves them, building, shots.
- [Land and physics (server)](map-land-and-physics.md) - Blocks and smooth land, mass, groups that go through each other, joints, ragdolls.
- [Meshes made by scripts](map-meshes.md) - Shapes that scripts build, dig, cut and break, on the server and on the client.
- [Client scripts in 3D maps](map-clientside.md) - Effects, markers and parts that only one player sees, layers of animations, own vehicles.
- [The own character, other players and shared values (client)](map-client-character.md) - `body3d()`, `camera3d()`, `players3d()`, `share3d` and `signal3d`.
- [Screens, videos and cameras (client)](map-client-screens.md) - `showgui3d`, videos and web pages in the map, `addcamera3d`, mirrors and portals.
- VR: [players with a headset (client)](vr-client.md), [what others see and taking parts (server)](vr-server.md) - Head, hands, buttons, panels in the room, `grab=yes`; no script is needed to play a map in a headset.
- [Camera shots](../reference/camera-shots.md#on-3d-maps) and [NPCs that walk by themselves](../reference/npc-behaviour.md) work on 3D maps too.
- [Shaders on parts](../reference/client-shaders.md#parts-of-3d-maps) and [mouse capture](../reference/mouse-capture.md).

Scenes and engine objects:

- [Scenes and assets](scenes-and-assets.md) - The server option `g3dscene`, the scene manifest (`.json`), what the server preloads, limits, joining a 3D server.
- [Objects and events](objects-and-events.md) - The object tree (`ServerConnection`, `MissionGroup`), `SceneObject`, `GameObject`, show images on shapes, the engine events.
- [Camera and input](camera-and-input.md) - The connection's camera, camera modes, angles, keyboard and mouse, `ActionMap`.
- [Movement, collision and world queries](movement-and-queries.md) - `movetype`, collision and liquid events, ray casts, picking, ground height.
- [Sky, sun, fog and shaders](sky-sun-and-shaders.md) - `Sky` and `Sun` members, storms and fog volumes, GLSL on shapes, the world clock.
- [3D controls and editors](controls-and-editors.md) - `GuiShapeNameHud`, `GuiPlayerView`, `GuiMapOverviewCtrl`, `GuiGame3DCtrl`, `GuiInputCtrl`, `Terraformer`, `TerrainEditor`, `WorldEditor`.
- [Multiplayer](multiplayer.md) - Reporting the player's pose, remote players as objects, the pose atlas.
- [3D API reference](api-reference.md) - Every name in one place, and what has no script members.

## Versions

3D maps came with client 7.043. A name works when the server **and** the client of the player have it.

| Needs | What |
| --- | --- |
| Client 7.043 | All of 3D maps, [mouse capture](../reference/mouse-capture.md), the 3D [preferences](../reference/client-globals-variables.md#video-and-window) |
| GameServer 1.0.143 or older | `trail`, `trailcolor`; the exact first version is not known |
| GameServer 1.0.160 | `part.steerx`, `part.steery` |
| GameServer 1.0.165 | `part.lookat3d`, `part.clone3d` |
| GameServer 1.0.166 | The course (`"in"`, `"out"`, `"smooth"`, `"bounce"`, `"spring"`) of `move3d`, `turn3d` and `lookat3d` |
| GameServer 1.0.167 | Crouching, decals and `adddecal3d`; the weather: `rain`, `snow`, `wind`, `windturn`, `lightning` |
| GameServer 1.0.168 | Flying, `onPlayerJumps3d`, `onPlayerLands3d`; `lightcone`, `lightshadows`, `shadows=yes` on spot lights; `saturation`, `contrast`, `brightness`, `tint`, `fov` and `sky` in `look3d` |
| GameServer 1.0.173 and client 7.045 | [Meshes made by scripts](map-meshes.md), `player.check3d`; others see the direction that `body3d().up3d` sets |
| Client 7.045 and the GameServer that belongs to it | `body3d()`, `camera3d()`, `players3d()`, shared values and signals, layers of animations, `reach3d`, `gaze3d`, screens, cameras, mirrors and portals, vehicles of the client; `player.shoot3d`, `player.delay3d`, `driving`, `movedby`, `hitgroup`, `hits3d`, `sweepball3d`, `sweepbox3d`, `hide3d`, `show3d`, `player.body3d` and [bodies](../formats/a3d-maps.md#bodies) of characters, sprinting, `reflections`, cloth and hair that swing, [shader files](../formats/apshader-files.md) |
| Client 7.048 and the GameServer that belongs to it | [VR](vr-client.md), `grab`, `gripat`, `gripturn`, `player.vrteleport3d`; the shapes `prism` and `corner`, [`my.` values](../formats/a3d-maps.md#values-of-your-own) of parts; players stay in a map whose file is uploaded again |

**A server can run an older one**: ask which version it has before you use the names above. In client scripts, check `if (gameversion > 7.0425)` before you use a name of 7.043 and `if (gameversion > 7.0445)` for one of 7.045 and `if (gameversion > 7.0475)` for one of 7.048; comparing with `== 7.043` or `>= 7.043` can fail, because the number is not exact.

In the events of 7.045 the first parameter of `onShareLimit3d`, and the second one of `onShared3d` and `onSignal3d`, is called `key`, and so is the first of `onPlayerShares3d` and `onPlayerSignals3d`. A parameter called `name` would read the name of the object the script belongs to.

## What was checked

For 3D maps, every name of client 7.043 on these pages was compared with the names that the server and the client register, and the example scripts were run through the compiler. The names of client 7.045 and 7.048 follow the documentation of those clients; they have not been compared yet.

Marks on the pages about scenes:

| Mark | Meaning |
| --- | --- |
| (no mark) | The name, type and access are confirmed. |
| **Not run** | The feature is connected and compiles, but nobody has seen it run in a live 3D world (the editors, the world queries, the example scripts). Treat what it does as unconfirmed. |
| **Convention** | Not enforced by the engine: a habit of the world's scripts (for example the clock flag). |

**No page about scenes was run against a live 3D client.**

## Which clients have scenes

Scenes run on computers, and in the browser through a translated OpenGL. On phones they are experimental.

Mission editing (`TerrainEditor`, `WorldEditor`) and `GuiMapOverviewCtrl` are missing on phones and in the browser. Scripts that use a 3D class on a client without the 3D engine fail, so check [`isgame3d`](scenes-and-assets.md#joining-a-3d-server) first.

## Mental model of a scene

- A 3D server describes **one scene**. The server sends a few objects at login (a sun, the scene's model, a camera, a sky); the client then holds them under `MissionGroup`.
- The client is a Torque-style object tree: `ServerConnection` (the connection), its `camera`, and `MissionGroup`.
- Visuals are changed by **client-side GS2**: you assign text properties such as `position` and `cameramode`.
- The server does not simulate characters. A client reports its own pose; see [Multiplayer](multiplayer.md).

## Conventions of scenes

| Topic | Convention |
| --- | --- |
| Vectors | Text `"x y z"`, numbers separated by spaces. A missing or unreadable number is `0`. |
| Colors | Text `"r g b a"`, each `0` to `1`; the alpha is `1` when left out. |
| Angles | Radians. `eulerrotation` is `"pitch 0 yaw"`: a positive pitch looks down, and the yaw turns +Y towards +X. |
| Time | `timevar2` (seconds with decimals). |

## Waiting for the world of a scene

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

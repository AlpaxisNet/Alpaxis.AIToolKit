# 3D API reference

Every name a client script can use for the **objects of the engine**, with the page that explains it. The names of 3D maps (`find3d`, `addbox3d`, `part.move3d`...) are on [3D maps on one page](maps-in-short.md).

## Variables and global functions

| Name | Kind | Page |
| --- | --- | --- |
| `isgame3d` | boolean | [Scenes and assets](scenes-and-assets.md#joining-a-3d-server) |
| `enable3d()`, `disable3d()` | functions, client 7.043 | [Scenes and assets](scenes-and-assets.md#switching-to-the-3d-view) |
| `ServerConnection`, `ServerConnection.camera` | object variables | [Objects and events](objects-and-events.md#the-object-tree), [Camera and input](camera-and-input.md#the-camera) |
| `MissionGroup` | iterable object | [Objects and events](objects-and-events.md#the-object-tree) |
| `GlobalActionMap` | object | [Camera and input](camera-and-input.md#actionmap) |
| `keydown2(code, true)`, `rightmousebutton`, `mousescreenx`, `mousescreeny` | input | [Camera and input](camera-and-input.md#keyboard-and-mouse) |
| `play3d(filename, looped, position, velocity)` | function | [Camera and input](camera-and-input.md#other-things-in-this-area) |
| `get3DScreenPosition`, `get3DObjectAt`, `get3DObjectAtMouse`, `get3DObjectByRay`, `get3Dobjectsbyradius`, `get3Dobjectsbybox`, `castRay`, `getdropz` | functions | [Movement, collision and world queries](movement-and-queries.md#world-queries) |
| `serverr.g3dclock` | server flag (convention) | [Sky, sun, fog and shaders](sky-sun-and-shaders.md#the-world-clock) |

## Classes

| Class | Parent | Members | Page |
| --- | --- | --- | --- |
| `SimObject` | `TScriptVar` | | [Objects and events](objects-and-events.md#the-object-tree) |
| `SimGroup` | `SimObject` | the objects of a group, iterable | same |
| `GameConnection` | `SimGroup` | `camera` | same |
| `SceneObject` | `SimObject` | `position`, `forwardvector` | [SceneObject](objects-and-events.md#sceneobject) |
| `GameObject` | `SceneObject` | `eulerrotation`, `scale`, `shape`, `shadow`, `movetype`, `vertexshader`, `pixelshader`, `findimg()`, `hideimg()`, `hideimgs()` | [GameObject](objects-and-events.md#gameobject) |
| `Camera` | `GameObject` | `cameramode`, `updateposition()` | [Camera](camera-and-input.md#the-camera) |
| `Sky` | `SceneObject` | fog, cloud, wind, storm members and functions | [Sky](sky-sun-and-shaders.md#sky) |
| `Sun` | `SimObject` | `direction`, `color`, `ambient` | [Sun](sky-sun-and-shaders.md#sun) |
| `ActionMap` | | `bind`, `unbind`, `getbinding`, `getcommand`, `push`, `pop`, `save`, `load` | [ActionMap](camera-and-input.md#actionmap) |
| `Terraformer` | | `loadgreyscale`, `savegreyscale`, `setterrain` | [Terraformer](controls-and-editors.md#terraformer) |
| `GuiGame3DCtrl`, `GuiInputCtrl` | `GuiControl` | none of their own | [Controls](controls-and-editors.md) |
| `GuiShapeNameHud` | `GuiControl` | label and damage-text settings | [GuiShapeNameHud](controls-and-editors.md#guishapenamehud) |
| `GuiPlayerView` | `GuiControl` | `shape`, `shapeobject`, `modelrotx`, `modelrotz`, `cameraz`, light colors | [GuiPlayerView](controls-and-editors.md#guiplayerview) |
| `GuiMapOverviewCtrl` | `GuiBitmapCtrl` | `mapalpha`, `pointsize` | [GuiMapOverviewCtrl](controls-and-editors.md#guimapoverviewctrl) |
| `TerrainEditor`, `WorldEditor` | `GuiControl` | brush, selection and display settings | [Editors](controls-and-editors.md#terraineditor) |
| `EditManager` | `GuiControl` | named by the engine, no script members listed | |
| `DynamicShapeReplicator` | `GameObject` | named by the engine, no script members listed | |

The classes `GameMovementInterpolate`, `GameMovementList`, `GameMovementRigid` and `TMovementRigid` (all `TScriptVar`) are what [`movetype`](movement-and-queries.md#movetype) makes; they have no members a script can call.

## Events

All in [Objects and events](objects-and-events.md#events): `onGame3DLoginStep`, `onGhostAlwaysStarted`, `onGhostAlwaysObjectReceived`, `onRCChat`, `onRPGMessage`, `onAdd`, `onRemove`, `onMount`, `onUnmount`, `onCollision`, `onImpact`, `onEnterLiquid`, `onLeaveLiquid`, `onEndAnimation`, `onInputEvent`, plus the editors' `onGuiUpdate`, `onClick`, `onDblClick` and `onRightClick`.

## Value formats

| Value | Text form |
| --- | --- |
| Position, direction, scale, euler rotation | `"x y z"` |
| Color | `"r g b a"`, each 0 to 1; alpha 1 when left out |
| Editor colors | `"r,g,b[,a]"`, each 0 to 255 |
| Fog volume | `"visibledistance minheight maxheight"` |
| Player state | `"sequence,x,y,z,heading,pose"` |

Missing or unreadable numbers are `0`.

## Not available to scripts

- Water blocks, terrain, foliage, trees and sun flares have no script members of their own.
- No vehicle classes in the engine library.
- Show images of text ignore the blend mode; a show image cannot show another 3D object's picture.
- Several engine interfaces have no implementation behind them in the client; script namespaces are not modelled, so an object reports an empty namespace.
- The 2D `showpoly2` and the 2D particle engine's 3D polygons ([functions reference](../reference/functions-reference.md), [particle engine](../reference/particle-engine.md)) belong to the 2D client, not to the 3D engine.

# Scenes and assets

How a client joins a 3D world, and how a `.json` scene describes one. New worlds are better made as [3D maps](maps-in-short.md).

## Joining a 3D server

| Name | Kind | Meaning |
| --- | --- | --- |
| `isgame3d` | boolean, read only | Whether the client shows the 3D view: on a 3D server, or after `enable3d()`. A server whose host starts with `"3 "` is joined as a 3D server. |

- The 3D connection is **UDP on the port after the 2D one** (the 2D game port + 1).
- A new login of an account disconnects the account's earlier session.
- A 3D client asks for the weapons its account owns by name, and receives their client scripts. The request is limited: a batch of script requests over 65,536 bytes is rejected, and so is one with more than 256 records.

## Switching to the 3D view

Any server can show 3D, not only a 3D server. Client 7.043 or newer. The connection is UDP on the port after the server's own, which has to be reachable.

| Name | Kind | Meaning |
| --- | --- | --- |
| `enable3d()` | client function | Switches to the 3D view of the server the player is on; the player stays logged in. Gives `true` when the switch begins; the answer comes as an event. In a 3D view it began, it leaves and comes back, with `on3DDisabled("")` and `on3DEnabled()`. The map is the one the server chose for the player with `player.enable3d(scene)`, else the one of `g3dscene`; without either the player is back in 2D with `on3DDisabled("No 3D map is open for you here.")`. |
| `disable3d()` | client function | Switches back to the 2D view. Gives `false` on a 3D server, which has no 2D view. |
| `player.enable3d(scene)` | server function | Has a player's client switch to the 3D view of a scene, such as `"levels/arena.json"`; without a scene to the one of `g3dscene`. A player who is in the 3D view already goes to the other scene. Gives `false` for a scene that cannot be read, without a scene when `g3dscene` is empty, on a 3D server and with `disable3d=true`. |
| `player.disable3d()` | server function | Has the player's client switch back. The player returns to the level and place they left. |

The client weapons, the NPCs around the player and the script universe get `on3DEnabled()` and `on3DDisabled(reason)`; the reason is empty after `disable3d()`. The server option `disable3d` turns the 3D view off for everybody.

```gs2
//#CLIENTSIDE
function onCreated() {
  if (!enable3d()) player.chat = "3D is not possible here";
}
function on3DEnabled() {
  player.chat = "Welcome to 3D";
}
function on3DDisabled(reason) {
  if (reason != "") player.chat = reason;
}
```

## The server option `g3dscene`

`g3dscene` in `config/serveroptions.txt` (group "content and files", administrative) names the [3D map](../formats/a3d-maps.md) (`.a3d`) or the older scene manifest (`.json`) that the server applies to **every new 3D connection**. Empty means no scene: the client joins with no preloaded world.

```
g3dscene = levels/g3d/kokiri/scene.json
```

- It must be a **relative** content path. A path that is rooted, starts with `\`, contains `:`, or has a `.` or `..` part is refused.
- The manifest is read again at each connection, so a changed manifest applies to the next client that joins. The level keeps its identity (and its NPCs) across rereads.
- A level whose name ends in `.json` is a 3D scene, and scenes keep their directory.

## The scene manifest

A JSON file. The server reads it with the property names below, spelled as shown. The names are case-sensitive: write the names exactly as shown.

```json
{
  "Name": "Village",
  "Model": "village.3ds",
  "Collision": "village_collision.3ds",
  "SkyMaterials": "sky_up.png,sky_n.png,sky_e.png,sky_s.png,sky_w.png",
  "ScriptFogVolumeCount": 1,
  "CameraFieldOfView": 70,
  "PlayerModel": "player_atlas.3ds",
  "PlayerPoseCount": 16,
  "Objects": [
    { "Name": "Well", "Model": "well.3ds", "X": 4.5, "Y": -2, "Z": 0, "Scale": 1 }
  ]
}
```

| Property | Type | Default | Rule |
| --- | --- | --- | --- |
| `Name` | text | | Required. The level's name in the server. |
| `Model` | text | | Required, a `.3ds` file (the extension is checked, case-insensitive). The scene's static model. |
| `Collision` | text | empty | A collision model name. It is part of the manifest class, but **nothing in the game server reads it** (not checked, not sent to the client). Whatever made the manifest may use it. |
| `SkyMaterials` | text | empty | **Five or six** picture file names separated by commas, none empty. Empty means no textured sky. With six, the sixth is the bottom picture (the server sets the sky's bottom flag from the count). |
| `ScriptFogVolumeCount` | integer | `0` | `0` to `3`. Reserves that many fog volume slots, initially off, that client scripts switch on (`fogVolume1`..`3`). Needs a textured sky: a count above `0` with no `SkyMaterials` is refused. |
| `CameraFieldOfView` | integer | none | Optional fixed field of view of the scene camera, `1` to `179` degrees. |
| `PlayerModel` | text | empty | Optional shared **pose atlas** for the other players: a `.3ds` file, at most 255 characters. See [Multiplayer](multiplayer.md). |
| `PlayerPoseCount` | integer | `1` | The poses in the atlas, `1` to `128`. Only checked when `PlayerModel` is set. |
| `Objects` | array | empty | Extra static objects, at most **32**. |

An object of `Objects`:

| Property | Rule |
| --- | --- |
| `Name` | Required, unique. It may not be `Sun`, `KokiriForest`, `TestCamera` or `Sky` (without regard to case), nor repeat another object's name. |
| `Model` | Required, a `.3ds` file. |
| `X`, `Y`, `Z` | Finite numbers, the position. |
| `Scale` | A finite number above `0`; default `1`. |

Every file named (the model, the collision model, the sky pictures, the player atlas, each object's model) must be **indexed by the server**: the server looks for it in its game files folder first and then in its file index, and refuses the scene (the client is not given a world) when one is missing. Put the files where the server indexes its files; see the server's file documentation.

## What the server sends at login

Before the client may play, the server preloads these objects ("ghost always" objects, counted in the client's `onGhostAlwaysStarted`):

| Order | Object | Notes |
| --- | --- | --- |
| 0 | `Sun` | Direction `0 0.707 -0.707`, color `0.7 0.7 0.7`, ambient `0.3 0.3 0.3`. |
| 1 | The scene's model | A `GameObject` named **`KokiriForest`** whatever `Name` says (that name is fixed in the server code), at the origin with scale `1 1 1`, with `Model` as its shape. |
| 2 | `TestCamera` | The connection's camera, at position `-3 4 2.8`. |
| 3 | `Sky` | Only when `SkyMaterials` is set. Fog color `0.78 0.79 0.63`; the fog volume slots of `ScriptFogVolumeCount`. |
| next | Each of `Objects` | A static instance of its model. |

The number of preloaded objects is 3 without a sky, 4 with one, plus `Objects`. The queue of events the server may hold for a client is bounded, and a scene whose preload does not fit is refused.

These names are why a script finds `Sun` and `Sky` in `MissionGroup` by name, and why `Name` in the manifest does not appear there.

## Daily use

- A scene is **static**: the server does not move these objects. Anything that moves is moved by client scripts, or is another player's object ([Multiplayer](multiplayer.md)).
- Changing `g3dscene` or the manifest does not change clients already connected.
- 3D scripts are ordinary weapons with `//#CLIENTSIDE`; see [Objects and events](objects-and-events.md).

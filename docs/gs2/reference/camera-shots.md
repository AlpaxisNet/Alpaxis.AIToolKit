# Camera shots (client)

A client script gives the camera a list of shots. It moves from one to the next, follows players and NPCs, zooms, and goes back to the player at the end. Client 7.045 or newer.

```gs2
//#CLIENTSIDE
// In an NPC that the camera shows.
function onPlayerTouchsMe() {
  setcamerabars(0.12, 0.5);
  playcamerashots({
    {{30, 20}, 2, 3, "smooth", 1},
    {this, 3, 2, "out", -1},
    {player, 0, 1.5}
  });
}

function onCameraShot(number) {
  if (number == 1) player.chat = "Who is that?";
}

function onKeyPressed(code, key, down) {
  if (down && key == " ") skipcamerashot();
}

function onCameraShotsEnd(finished) {
  player.chat = "";
}
```

## A shot

`{place, zoom, seconds, easing, hold}`; what stands at the end can be left out.

| Value | Meaning |
| --- | --- |
| place | `{x, y}` in tiles, the same place as with `setfocus(x, y)`; or a player or an NPC to follow. When what it follows goes away, the camera stays at its last place |
| zoom | `1` to `16`; `0` is the zoom the player has |
| seconds | how long the camera takes to get there; `0` is at once |
| easing | `smooth` (without a name), `none`, `in`, `out`, `bounce` or `spring` |
| hold | how many seconds it stays there; below `0` until `skipcamerashot()` |

A list has up to 256 shots.

## Functions

| Function | What it does |
| --- | --- |
| `playcamerashots(shots)` | plays a list; one that plays already ends, and the camera goes on from where it is |
| `skipcamerashot()` | goes on with the next shot, or back to the player after the last one |
| `holdcamerashots(on)` | `true` stops the time of the shots, `false` lets it go on |
| `stopcamerashots()` | ends the shots; the camera goes back to the player within a second |
| `getcamerashot()` | the number of the shot, from `0`; `-1` when none plays and on the way back |
| `setcamerabars(height, seconds)` | moves black bars in at the top and bottom. `height` is the share of the view each one covers, up to `0.5`; `0` moves them out. They go by themselves when shots end |
| `shakecamera(power, seconds)` | shakes the view, less and less until the time is over; `1` is strong, `5` the most. Works without shots too |

## Events

They come to the script that called `playcamerashots`.

| Event | When |
| --- | --- |
| `onCameraShot(number)` | a shot begins, counted from `0` |
| `onCameraShotsEnd(finished)` | the camera is back at the player; `finished` is `false` when the shots were stopped, replaced by others or ended by a change of level |

- `setfocus` and `player.zoomfactor` keep their values while shots play, and count again afterwards.
- The camera is free again at once when the player changes the level or leaves the server, or when the object of the script is deleted. Walking from level to level on one map does not end the shots.
- The player can still walk. `disabledefmovement()` stops that, `enabledefmovement()` in `onCameraShotsEnd` allows it again.

## From the server

The server chooses the players and tells a weapon of theirs, which plays the shots:

```gs2
function onActionServerSide(cmd) {
  if (cmd != "openGate") return;
  for (temp.pl : players) {
    if (pl.level == player.level) pl.triggerclient("gui", this.name, "gate", 30, 20);
  }
}

//#CLIENTSIDE
function onActionClientSide(cmd, x, y) {
  if (cmd == "gate") {
    playcamerashots({{{x, y}, 2, 2, "smooth", 2}});
    shakecamera(0.5, 3);
  }
}
```

## On 3D maps

The same functions lead the camera of [`camera3d()`](../3d/map-client-character.md#camera3d), on maps with characters. Only the place differs:

| Place | Meaning |
| --- | --- |
| `{x, y, z, tox, toy, toz}` | the camera is at the first place, in meters, and looks at the second one |
| `{x, y, z}` | the camera looks at the place from as far away as it is from the player |
| a part, a player of `players3d()`, `body3d()` or `player` | follows it in the same way |

The zoom makes the field of view narrower. While `player.camera3d` of the server leads the camera, that one counts.

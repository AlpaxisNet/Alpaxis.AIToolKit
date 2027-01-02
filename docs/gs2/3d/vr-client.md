# VR: 3D maps in a headset (client)

A player with a headset sees a 3D map in virtual reality: the head looks around, the hands point, click and hold things, and every window of the game is on a panel in the room. A map needs no script for it. This page is the client side, from client 7.048; [VR on the server](vr-server.md) has what others see and the server scripts.

## Contents

- [Turning it on](#turning-it-on)
- [Controls](#controls)
- [Outside of 3D maps](#outside-of-3d-maps)
- [Getting around](#getting-around)
- [Functions](#functions)
- [Events](#events)
- [Things in the hands](#things-in-the-hands)
- [Windows in the room](#windows-in-the-room)

## Turning it on

| Preference | What it does |
| --- | --- |
| `$pref::video::vr` | `true` shows the game in the headset, `false` (the default) only in the window |
| `$pref::video::vrturn` | by how many degrees the stick turns the player: 30 by default, 0 turns smoothly, 180 at most |
| `$pref::video::vrmove` | how the player gets around: `smooth`, `teleport` or `seated`; empty (the default) is what the map says |

They count at once and are saved with the player's settings. VR starts when `$pref::video::vr` is on and a headset is ready. Inside a 3D map the player sees the map itself; everywhere else the headset shows the [window on a big screen](#outside-of-3d-maps). When it does not start, the F2 window says why.

A script can turn VR off, but only ask to turn it on: the client then shows the player a question. Until the player says yes, `$pref::video::vr` stays `false`. The question comes once until the game is closed, and never again after a yes that was saved.

```gs2
//#CLIENTSIDE
function onCreated() {
  if (vravailable && !$pref::video::vr) $pref::video::vr = true;
}
```

When the game runs on the headset itself, it asks by itself: the question comes with the first 3D map the player enters while `$pref::video::vr` is `false`, once until the game is closed. No script is needed for it.

VR works on every server that does not turn it off ([disablevr](../reference/server-options.md)).

## Controls

| Control | What it does |
| --- | --- |
| Left stick | walks to where the head looks; on a seat it steers the vehicle |
| Left stick pressed | runs, until the stick is let go |
| Right stick left and right | turns |
| Right stick up and down | goes up and down while flying or swimming; for scripts it is the mouse wheel too, one notch for each push: `onMouseWheelUp` and `onMouseWheelDown` |
| A | jumps, and stands up from a seat |
| B, Menu | the same as Escape |
| X | does what the prompt at a part says |
| Y | hides and shows the panel with the windows |
| Trigger | takes a part with `grab=yes` the hand touches, until it is let go; else it clicks what the hand points at: a part, a prompt, a screen in the map or a window |
| Grip | takes a part with `grab=yes` the hand touches or points at, until it is let go; on a window it is the right mouse button |
| Stick of the hand that points | scrolls a window or a screen in the map: up moves up, down moves down |

The hand whose trigger was pulled last is the one that points. A click on a part raises the same events as one with the mouse, and `mouse3d()` gives what that hand points at.

Scripts that were made for the mouse and the keyboard work with the hands as well: `leftmousebutton` is the trigger and `rightmousebutton` the grip, and X is the key `E` while no prompt is near.

## Outside of 3D maps

The login, the server list, 2D levels, loading and maps with VR turned off are on a flat screen in a dark room, 2 meters in front of the player. A script sees no difference to the window: clicks, the wheel and keys raise the usual events, and `vractive` is `false`.

| Control | What it does |
| --- | --- |
| Trigger | the left mouse button where the hand points |
| Grip | the right mouse button |
| Stick of the hand that points | scrolls a window of the game: up moves up, down moves down |
| Left stick | the arrow keys, while the game has the keyboard |
| B, Menu | the same as Escape |
| Y, `recentervr()` | puts the screen in front of the player again |

Text is typed on the real keyboard. Standalone headsets show the game on a flat screen of their own instead, with their own pointer and keyboard; the same goes for a browser that runs on the headset.

## Getting around

Steps in the real room move the character, and walls stop it. Who goes down in the real room crouches, where the map allows it. The view is always the one from the eyes, whatever the camera of the map is; only scenes and a camera that a script put somewhere (`camera3d()`, [camera shots](../reference/camera-shots.md)) move it away.

| Way | What it is |
| --- | --- |
| `smooth` | the left stick walks |
| `teleport` | the left stick pushed ahead shows an arc; let go, it puts the player where the arc ends. It is green where the character can stand. The next jump waits as long as the walk would have taken. Where the server, the map or a script [forbids it](vr-server.md#jumping-from-place-to-place), the player walks with the stick instead |
| `seated` | as `smooth`, with the eyes as high as those of the character, for who sits on a chair |

## Functions

`hand` is `"left"` or 0, or `"right"` or 1. Without a headset the functions do nothing and give `null` or `false`. Places and sizes that are left out are 0, unless the table says otherwise.

| Script | What it does |
| --- | --- |
| `vravailable` | whether the software of a headset is installed. It does not say that the headset is switched on. Read only |
| `vractive` | whether the player sees the map in a headset now. Read only. On the client it is a name of its own, for this player; `player.vractive` is for [server scripts](vr-server.md) |
| `vrhead()` | where the head is: an object with `x`, `y`, `z`, `turnx`, `turny`, `turnz`, and its direction `aheadx`, `aheady`, `aheadz` |
| `vrhand(hand)` | the same for a hand, with `trigger` and `grip` from 0 to 1, `stickx` and `sticky` from -1 to 1, `buttons`, and the speed of the hand in meters a second, `speedx`, `speedy` and `speedz`, smoothed over about a tenth of a second and without the walking of the character; `null` while the headset does not know where it is |
| `setvrhand(hand, model, closed)` | draws a hand with a `.glb` file, see [Hands of your own](#hands-of-your-own). `closed` is the file while the grip is held, and can be left out. `""` is the usual hand, `"none"` draws nothing. `false` for a name that is no hand |
| `vrpointer(hand)` | what the hand points at, as `mouse3d()` gives it: an object with `part`, `x`, `y`, `z` and `distance` from the hand, or `null` |
| `vibratehand(hand, strength, seconds)` | lets a controller vibrate: strength 0 to 1, 5 seconds at most |
| `recentervr()` | makes the place and direction of the player the middle of the room; outside of 3D maps it puts the screen in front of the player |
| `setvrscale(scale)` | how many meters of the map one meter of the room is, 0.05 to 50. With 10 the player is a giant, with 0.1 a mouse. 1 in every new map |
| `setvrmove(way)` | how players get around in this map: `"smooth"`, `"teleport"` or `"seated"`. What the player chose in `$pref::video::vrmove` counts more |
| `attachtohand(part, hand, x, y, z)` | lets a hand hold a part this client added. Without a place it stays as it is to the hand now; of a place that is given in part, the missing numbers are 0. `false` for other parts |
| `releasehand(hand)` | lets go of these parts; they stay where they are. `false` when there were none |
| `showvrpanel(control, x, y, z, width, turn)` | shows a control on a panel of its own in the map, 1 meter wide without `width`. `turn` is in degrees around up; with 0 it is read by who looks along Y |
| `showvrpanel(control, hand, x, y, z, width, turn)` | the same at a hand, 0.3 meters wide without `width`; `hand` is `"left"` or `"right"` here |
| `hidevrpanel(control)` | puts the control back into the window |

`buttons` has one bit for each button that is held:

| Bit | Button | Name in `onVRButton` |
| --- | --- | --- |
| 1 | trigger | `trigger` |
| 2 | grip | `grip` |
| 4 | A on the right, X on the left | `lower` |
| 8 | B on the right, Y on the left | `upper` |
| 16 | stick pressed | `stick` |
| 32 | menu | `menu` |

Places are in the map, in meters, and turns in degrees.

```gs2
//#CLIENTSIDE
// A lamp that shines where the left hand points.
function onCamera3d(seconds) {
  temp.h = vrhand("left");
  if (temp.h == null) return;
  temp.at = ray3d(temp.h.x, temp.h.y, temp.h.z, temp.h.x + temp.h.aheadx * 20, temp.h.y + temp.h.aheady * 20, temp.h.z + temp.h.aheadz * 20);
  if (temp.at == null) return;
  if (this.lamp == null || !this.lamp.exists) {
    this.lamp = addball3d(0, 0, 0, 0.05);
    this.lamp.light = 4;
    this.lamp.solid = false;
  }
  this.lamp.move3d(temp.at.x, temp.at.y, temp.at.z + 0.2, 0);
}
```

## Events

| Event | When |
| --- | --- |
| `onVRStart()` | the player sees the map in the headset now |
| `onVREnd()` | not any more |
| `onVRButton(hand, button, down)` | a button goes down (`down` is 1) or up (0); `hand` is 0 for left and 1 for right, `button` a name from the table above |
| `onVRGrab(hand, part)` | a grip closes at a part, or while the hand points at one within 3 meters |
| `onVRRelease(hand, part)` | that grip opens |

They run in weapons and NPCs at once. `hand` is always the number here, which every function above takes as it is. `part` is the part itself, not its name; in `onVRRelease` it is `null` when the part is gone.

```gs2
//#CLIENTSIDE
function onVRButton(hand, button, down) {
  if (button == "trigger" && down) vibratehand(hand, 0.5, 0.05);
}
```

## Things in the hands

What a player holds on `right_hand` or `left_hand` ([attach3d](map-players.md#things-in-the-hand)) is where the controller is, so swords and torches need no change.

The grip, and the trigger while the hand touches it, takes every part of the map that has `grab=yes` ([taking parts](vr-server.md#taking-parts)), without a script, and everybody sees it in that hand. `onVRGrab` and `onVRRelease` run for these parts too, so a script can let the controller vibrate. When such a part and another one are within reach, the hand takes the one with `grab=yes`.

For all other parts grabbing only raises the events, and the script decides what comes of it. This cube of the client can be picked up and put down:

```gs2
//#CLIENTSIDE
function onVRStart() {
  if (this.cube != null && this.cube.exists) return;
  temp.own = place3d();
  this.cube = addbox3d(temp.own.x, temp.own.y + 0.6, temp.own.z + 1, 0.15);
}
function onVRGrab(hand, part) {
  if (part == this.cube) attachtohand(part, hand);
}
function onVRRelease(hand, part) {
  if (part == this.cube) releasehand(hand);
}
```

The cube exists for this player alone. What everybody is to see is a part of the map with `grab=yes`.

A part with a `mass` is thrown with the fastest speed the hand had in the last 0.15 seconds, so it also flies when the fingers open a little late; above 1 meter a second the part gets 1.4 times that speed. For parts of your own, keep the speeds of `vrhand(hand)` of the last pictures and use the fastest one.

### Hands of your own

`setvrhand()` gives a hand another model: a glove, a claw, or a whole arm. It counts in this map until it is called again, also when the player puts the headset away and comes back.

- The grip of the controller is the origin of the model. The fingers go along +Y and up is +Z, in meters, as the map has them; an arm may reach back along -Y. Inside the `.glb`, whose own axes have Y up, that is the fingers along +Z and up +Y.
- Each hand needs a file of its own, because a left hand is not turned around from a right one.
- A file the player does not have yet is fetched; the usual hand is there until it arrives.
- `closed` is shown while the grip is held, also when the hand takes nothing.
- The model grows with `setvrscale()`. It is seen by this player alone; others see the arms of the character.

```gs2
//#CLIENTSIDE
function onCreated() {
  setvrhand("left", "glove_left.glb", "glove_left_closed.glb");
  setvrhand("right", "glove_right.glb", "glove_right_closed.glb");
}
```

## Windows in the room

All windows are on one panel in front of the player, which comes along when the player turns away. `showvrpanel()` takes a single control out of it, up to 8 at the same time, and `hidevrpanel()` or the end of VR puts it back.

```gs2
//#CLIENTSIDE
// The map on the back of the left hand.
function onVRStart() {
  showvrpanel(MapWindow, "left", 0, 0.05, 0.12, 0.25);
}
```

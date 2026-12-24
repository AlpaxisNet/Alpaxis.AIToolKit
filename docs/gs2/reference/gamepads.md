# Gamepads

> Alpaxis engine addition.

Gamepads drive the game and its GUIs with no script, and scripts read their buttons, sticks, triggers and motion sensors. It is our own addition, listed with the [client objects](client-objects.md#alpaxis-additions); a [GuiHtmlCtrl](gui-html-ctrl.md) and its menus are moved through with the pad.

## Contents

- [Buttons](#buttons), [Keys](#keys)
- [Functions](#functions): [gamepadcount](#gamepadcount), [gamepadbutton](#gamepadbuttonpad-button), [gamepadaxis](#gamepadaxispad-axis), [gamepadhasmotion](#gamepadhasmotionpad), [gamepadgyro](#gamepadgyropad-axis), [gamepadaccel](#gamepadaccelpad-axis), [setgamepadkeys](#setgamepadkeysenabled)
- [Events](#events): [onGamepadButton](#ongamepadbuttonpad-button-down), [onGamepadAxis](#ongamepadaxispad-axis-value), [onGamepadMotion](#ongamepadmotionpad-x-y-z), [onGamepadConnected](#ongamepadconnectedpad-connected)

---

Up to four gamepads are read every frame: through SDL on Windows (built in) and Linux (the system's SDL3), which knows most pads and reads their motion sensors, falling back to XInput controllers on Windows and the joystick devices (`/dev/input/js0` to `js3`) on Linux when SDL does not start; the browser's gamepads on the web (a pad shows up once one of its buttons is pressed on the page), any SDL gamepad in the SDL client, and the buttons and direction pad of a gamepad on Android (its left stick counts as the directions; the sticks' values are not read there; before client 7.029 its direction pad and left stick came as arrow keys, not as buttons). Pads are numbered 0 to 3.

The player can turn gamepads off with "Use controllers" in the options (F3), on the page with the keys (`$pref::game::gamepads`, [preferences](client-globals-variables.md#alpaxis-and-chat)): every pad then counts as not connected on every platform. What was held is let go, `onGamepadConnected(pad, 0)` is raised and `gamepadcount()` is 0 until it is on again.

## Buttons

Buttons use one numbering on every platform:

| Number | Button | Number | Button |
| --- | --- | --- | --- |
| 0 | A (bottom) | 9 | Start |
| 1 | B (right) | 10 | Left stick press |
| 2 | X (left) | 11 | Right stick press |
| 3 | Y (top) | 12 | Up |
| 4 | Left shoulder | 13 | Down |
| 5 | Right shoulder | 14 | Left |
| 6 | Left trigger | 15 | Right |
| 7 | Right trigger | 16 | Guide |
| 8 | Back / Select | | |

The left stick also counts as the directions 12 to 15 once pushed past halfway, and a trigger as its button once pressed past halfway.

## Keys

Unless a script turns it off with `setgamepadkeys(false)`, the buttons also act as keys, so the game and the GUI work with a pad without any script:

| Button | While the game has the keyboard | While a GUI control has it |
| --- | --- | --- |
| Directions, left stick | arrow keys (walking) | arrow keys (moves between the elements of a [GuiHtmlCtrl](gui-html-ctrl.md) and its menus) |
| A | S (attack) | Enter (clicks) |
| B | A (grab) | Escape (closes a popup, lets go of a text field) |
| X | D (use the selected weapon) | |
| Y | Q (item list) | |
| Back | M (map) | |
| Start | Escape | Escape |

These go through the player's key bindings, so a rebound action follows its key.

## Functions

### gamepadcount()

The number of gamepads connected.

### gamepadbutton(pad, button)

Whether a button of a pad is held, by the numbers above.

### gamepadaxis(pad, axis)

A stick or trigger of a pad: 0 left stick x, 1 left stick y, 2 right stick x, 3 right stick y, from -1 to 1 (left and up are negative, with a small dead zone in the middle); 4 left trigger and 5 right trigger, from 0 to 1.

```gs2
//#CLIENTSIDE
function onCreated() { setTimer(0.05); }
function onTimer() {
  if (gamepadcount() > 0) {
    temp.aimx = gamepadaxis(0, 2);
    temp.aimy = gamepadaxis(0, 3);
    if (gamepadbutton(0, 7)) echo("firing at " @ aimx @ ", " @ aimy);
  }
  setTimer(0.05);
}
```

### gamepadhasmotion(pad)

Whether the pad's gyroscope and accelerometer are read. Pads with motion sensors (DualShock 4, DualSense, Switch Pro and Joy-Con) report them on Windows, on Linux with SDL3 installed, and in the SDL client; Xbox pads, browsers and Android give none.

### gamepadgyro(pad, axis)

How fast the pad turns around x (0), y (1) or z (2), in radians per second; 0 without motion sensors.

### gamepadaccel(pad, axis)

The pad's acceleration along x (0), y (1) or z (2) in metres per second squared, gravity included, so a pad lying still reads about 9.8 on one axis; 0 without motion sensors.

### setgamepadkeys(enabled)

Whether the buttons also act as keys (the table above). On by default; a script that reads the pad itself turns it off.

## Events

### onGamepadButton(pad, button, down)

A button of a pad was pressed (`down` 1) or let go (0). Every client script gets it, whether the buttons act as keys or not.

```gs2
//#CLIENTSIDE
function onGamepadButton(pad, button, down) {
  if (button == 9 && down) MyMenu.popup(screenwidth / 2, screenheight / 2);
}
```

### onGamepadAxis(pad, axis, value)

A stick or trigger moved, by the numbers of `gamepadaxis`: raised when the value changes by 0.02 or more, and when it goes back to 0 in the dead zone.

```gs2
//#CLIENTSIDE
function onGamepadAxis(pad, axis, value) {
  if (axis == 5) this.charge = value;
}
```

### onGamepadMotion(pad, x, y, z)

A pad with motion sensors turned: the speeds around x, y and z in radians per second, raised when they change by 0.05 or more together.

```gs2
//#CLIENTSIDE
function onGamepadMotion(pad, x, y, z) {
  this.aim += y * 0.05;
}
```

### onGamepadConnected(pad, connected)

A pad was connected (`connected` 1) or disconnected (0).

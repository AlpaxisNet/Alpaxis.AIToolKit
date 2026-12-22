# Camera and input

The connection's camera, the angles it uses, and how a 3D script reads the keyboard and the mouse.

## The camera

`ServerConnection.camera` is a `Camera`, a `GameObject`, so it has `position`, `eulerrotation` and the other [GameObject](objects-and-events.md#gameobject) members. It is **empty until the server assigns one**; check it before use. The server's preloaded camera is named `TestCamera`.

| Member | Type | Access | Meaning |
| --- | --- | --- | --- |
| `cameramode` | text | read, write | `free` or `lookat`, without regard to case; an unknown name selects `free`. |
| `updateposition()` | function | | Recalculates the camera's orientation from its current position. In `free` it is built from `eulerrotation` (pitch from x, yaw from z); in `lookat` the rotation is computed from the position towards the camera's look-at point. |
| `position` | text | read, write | `"x y z"`. |
| `eulerrotation` | text | read, write | `"pitch 0 yaw"` in radians. |

Rules:

- Set `cameramode = "free"` **before** placing the camera yourself.
- Call `updateposition()` after changing `position` or `eulerrotation`.
- Angles are radians in `"pitch 0 yaw"`: positive pitch looks down, and yaw turns +Y towards +X. (In `free` the engine builds the orientation from the x and z parts of `eulerrotation`; the y part is not used.)
- `lookat` follows a look-at point and an attached object inside the engine. **There is no script member for either**, so a script can pick the mode but not the point.
- The engine registers the name `updateposition`; GS2 function names are not case sensitive, so `updatePosition()` works too.

A forward step from a yaw and a pitch (this compiles but was **not run** in a live world):

```gs2
temp.step = temp.ahead * 0.25;
temp.camera.cameramode = "free";
temp.camera.position = format("%f %f %f",
  temp.position[0] + sin(this.yaw) * cos(this.pitch) * temp.step,
  temp.position[1] + cos(this.yaw) * cos(this.pitch) * temp.step,
  temp.position[2] - sin(this.pitch) * temp.step);
temp.camera.eulerrotation = format("%f 0 %f", this.pitch, this.yaw);
temp.camera.updateposition();
```

A scene may fix the camera's field of view (`CameraFieldOfView` in the [manifest](scenes-and-assets.md#the-scene-manifest)); there is no script member for it.

## Keyboard and mouse

| Name | Meaning |
| --- | --- |
| `keydown2(key, anyModifier)` | Whether a key is held. `key` is the virtual key code plus modifier bits: `0x100` shift, `0x200` control, `0x400` alt. With `anyModifier` `true` the modifiers do not matter; with `false` shift, control and alt must be exactly as the bits say. It is never true while the game is paused. Common key codes: arrows 37 to 40, Shift 16, Escape 27, Page Up 33, Page Down 34, F8 120. |
| `rightmousebutton` | Whether the right button is held (for the control that has the focus; `rightmousebuttonglobal` ignores the focus). |
| `mousescreenx`, `mousescreeny` | The pointer's screen place (integers, readable and writable), for mouse look. |

`keydown2` needs the 3D view (`GuiGraal3DCtrl`, see [controls](controls-and-editors.md#guigraal3dctrl)) to hold the keyboard focus. Keys, both mouse buttons, pointer movement and the wheel reach the world through that view.

Mouse look: keep the last pointer place while the right button is held, add the difference times a small factor to yaw and pitch, and clamp the pitch (for example `±1.4` and `0.003` per pixel).

## ActionMap

`new ActionMap(name)` makes a map of bindings from keys to commands. `GlobalActionMap` stands for the first active map, the one the engine makes at its start.

| Function | Returns | Meaning |
| --- | --- | --- |
| `bind(device, key, command)` | | Binds a key to a command. |
| `unbind(device, key)` | | Removes a binding. |
| `getbinding(command)` | text | The key bound to a command. |
| `getcommand(device, key)` | text | The command bound to a key. |
| `push()` | | Makes the map active. |
| `pop()` | | Makes the map inactive. |
| `save()` | | Saves the bindings in the user folder. |
| `load()` | boolean | Loads the bindings from the user folder. |

```gs2
new ActionMap("MyKeys");
MyKeys.bind("keyboard", "ctrl m", "toggleconsole");
MyKeys.push();
echo(MyKeys.getbinding("toggleconsole"));
echo(MyKeys.getcommand("keyboard", "ctrl m"));
MyKeys.pop();
```

**A command is one of the engine's own names.** When a bound key is pressed the engine runs the built-in action of that command name (without regard to case); a name it does not know does **nothing** (no script function is called). So `bind` is for remapping the engine's controls, not for making a key call your script. To react to keys in a script, read them (`keydown2`) or use `onInputEvent` of a [`GuiInputCtrl`](controls-and-editors.md#guiinputctrl).

The built-in commands, as the engine has them (a command marked "plain" only works when no shift, control or alt modifier is part of the binding):

| Command | Effect |
| --- | --- |
| `moveup2d`, `moveforward2` / `moveforward` (plain) | The game's up key |
| `moveleft2d`, `moveleft2` / `moveleft` (plain) | Left |
| `movedown2d`, `movebackward2` / `movebackward` (plain) | Down |
| `moveright2d`, `moveright2` / `moveright` (plain) | Right |
| `dos2` / `dos` (plain) | The game's S key (attack) |
| `dod` (plain), `doa` (plain), `dom` (plain), `doq` (plain), `dop` (plain) | The game's D, A, M, Q and P keys |
| `domicro` (plain) | The push-to-talk key of voice chat |
| `contexthelp`, `toggleconsole`, `bringupoptions`, `showloadlevel`, `showplayerlist`, `showserverlist`, `escapefromgame` (all plain) | Open the help, the log window, the options, the player position window, the player list, the server list and the quit dialog |
| `yaw`, `pitch` | Mouse look: add the scaled value to the engine's mouse yaw and pitch |
| `alttrigger` | Holds the alternate trigger while pressed |
| `togglefullscreen` | Toggles full screen when pressed |
| `moveup`, `movedown` (plain), `turnleft`, `turnright`, `panup`, `pandown`, `mousefire`, `jump` | Accepted and ignored |

Several of these actions open windows the client does not have yet (only `showserverlist` has a counterpart), so they may do nothing visible.

## Input control

`GuiInputCtrl` raises `onInputEvent` on the control with the device and the key or action. It has no members of its own. See [3D controls](controls-and-editors.md#guiinputctrl).

## Other things in this area

- `play3d(filename, looped, position, velocity)` plays a sound at a place. `filename` is text, `looped` a boolean, and `position` and `velocity` are **text** in the form `{x,y,z}`.
- A 3D client logs in as a guest with the guest password and uses its own connection class name; this is the client's doing and needs no script.

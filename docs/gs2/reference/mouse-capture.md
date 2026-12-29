# Mouse capture (client)

Client scripts can hide the mouse pointer and capture the mouse, so that a first-person view can turn without end. Needs client 7.043.

| Function | Result |
|---|---|
| `capturemouse()` | Hides the pointer, keeps it in the window and sends its moves to the object whose script calls this. Gives `false` when the mouse cannot be captured: on touch screens and while the window is not the active one. |
| `releasemouse()` | Ends the capture. The pointer comes back. |
| `ismousecaptured()` | Whether the mouse is captured now. |
| `hidemouse()` | Hides the pointer over the window and changes nothing else. |
| `showmouse()` | Shows it again. A disconnect does the same. |

| Event | When |
|---|---|
| `onMouseCaptureMove(dx, dy)` | The captured mouse moved: pixels since the last frame, `dx` to the right and `dy` down. It comes at most once per frame. |
| `onMouseCaptureEnds()` | The capture ended without `releasemouse()`. |

- **Escape** always ends the capture. No window, control or key event gets that press, so open a pause menu in `onMouseCaptureEnds()`.
- The capture also ends when the window loses the focus, on a disconnect, when the object that asked is destroyed, and when the client shows a message box, the question before a link or the F3 window.
- Mouse buttons and the wheel work as always and go to the control under the place where the pointer was captured. Controls get no `onMouseMove` meanwhile.
- **Web:** a browser captures the mouse only after a click. `capturemouse()` gives `true`, and the capture starts at once or with the next click. Use `ismousecaptured()` to see whether it has started.
- Only one object has the capture. When another one calls `capturemouse()`, the events go to that one. In a 3D map with `view=first` the view has the mouse by itself, and a script does not need this. For a window there call `releasemouse()`, and `lookmouse3d()` when it closes.

```gs2
//#CLIENTSIDE
function onCreated() {
  this.yaw = 0;
  this.pitch = 0;
  capturemouse();
}

function onMouseCaptureMove(dx, dy) {
  this.yaw += dx * 0.003;
  this.pitch = min(max(this.pitch - dy * 0.003, -1.5), 1.5);
}

function onMouseCaptureEnds() {
  player.chat = "Paused";
}
```

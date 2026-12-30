# Client globals: input, screen, text measuring, GUI and screenshots

Global functions and variables of client-side GS2 for the keyboard, the mouse, the window, text measuring, the GUI canvas and screenshots. Checked against the client's script machine. Index, argument rules and traps: [client globals](client-globals.md). The members of GUI controls (`GuiWindowCtrl`, `GuiTextEditCtrl`...) are in [GUI controls](gui-controls.md).

## Keyboard

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `keydown(action)` | Is a **game action** key held. `action`: 0 up, 1 left, 2 down, 3 right, 4 item, 5 attack, 6 action, 7 map, 8 switch to chat, 9 item list, 10 pause. `false` without a main player, while the pause menu blocks keys, or while another control has the keyboard focus (for action 8 the chat bar counts as the game). | boolean |
| `keydownglobal(action)` | Like `keydown`, but ignores which control has the focus (still `false` while the pause blocks keys). | boolean |
| `keydown2(key, anyModifier)` | Is the key with virtual-key code `key` held. `key` carries modifier bits: `0x100` shift, `0x200` control, `0x400` alt. When `anyModifier` is `false`, shift, control and alt must match the bits exactly (a held modifier whose bit is not set makes it `false`). `false` while another control has the focus or the pause blocks keys. | boolean |
| `keydown2global(key, anyModifier)` | Like `keydown2`, ignoring the focus. | boolean |
| `keyname(action)` | Name of the key bound to the default action (0..10); empty if none. | text |
| `keyname2(vk)` | Name of the key with virtual-key code `vk`. | text |
| `getkeycode(name)` | Key code of a key name; `0` when there is no such key. | integer |
| `gamecontrolhasfocus(chatBarCounts)` | Is the focus on the game (not on another GUI control). With `true` the chat bar also counts as the game. | boolean |

`getascii("a")` (code of the first character) gives the key code for letters: `keydown2(getascii("A"), true)`.

### The game view: GameControl

`GameControl` is the control that shows the game, on a 3D server `GameControl3D`. It is the parent for your own controls (`GameControl.addcontrol(MyWindow)`) and gets the keys while the game has the focus:

```gs2
//#CLIENTSIDE
function GameControl.onKeyDown(keycode) {
  if (keycode == getkeycode("p")) player.chat = "P";
}
```

A script can give it a second name. From client 7.023 handlers written for that name are called too:

```gs2
//#CLIENTSIDE
function onCreated() {
  with (GameControl) { makevar("MyView") = this; }
}
```

In any other client script:

```gs2
//#CLIENTSIDE
function MyView.onKeyDown(keycode) {
  if (keycode == getkeycode("p")) player.chat = "P";
}
```

- This works for every global object with a name, not only for the game view, and for `catchevent` too.
- The script with the handlers may load before or after the name is set, and its handlers still work after the control is made anew.
- When one script has a handler for both names, only the one for the real name (`GameControl`) runs.

### On-screen keyboard (Android)

A script on a phone or tablet can take text in two ways. Prefer a text field; use `TouchScreenKeyboard` when there is no field to type into.

| | `GuiTextEditCtrl` with `inputtype` | `TouchScreenKeyboard` |
| --- | --- | --- |
| Where it exists | Every client; only Android changes the keyboard | Android only |
| Opens | When the field gets the focus | When a script calls `TouchScreenKeyboard::open(text)` |
| Kind of keyboard | `default`, `password`, `numbers`, `email` or `url`; any other value is plain text | Always plain text |
| Where the text goes | Into the field; Enter calls its `onAction` | Into the `text` of the object that `open` returned |
| Closes | When the focus leaves the text fields | On Enter or Back |

`inputtype = "numbers"` only chooses the keyboard; set `numbersonly` in the profile to refuse other characters.

| Name | Meaning |
| --- | --- |
| `TouchScreenKeyboard::issupported` | `true` on Android. Elsewhere the class does not exist and this is empty. |
| `TouchScreenKeyboard::visible` | `true` while a script holds the keyboard open. It then takes every key, also when a text field has the focus. |
| `TouchScreenKeyboard::open(text)` | Opens it with a starting text. Takes only the text; there is no `TouchScreenKeyboardType`. |

No event tells that the player finished typing, so check `visible`:

```gs2
//#CLIENTSIDE
function askTitle() {
  if (!TouchScreenKeyboard::issupported) return;
  this.keyboard = TouchScreenKeyboard::open("");
  scheduleevent(0.1, "CheckKeyboard");
}

function onCheckKeyboard() {
  if (TouchScreenKeyboard::visible) scheduleevent(0.1, "CheckKeyboard");
  else echo(this.keyboard.text);
}
```

### Key and mouse events

`onKeyPressed`, `onMouseDown`, `onMouseUp`, `onMouseWheel` are raised for the main player and its weapons and NPCs; see [client events](client-globals-events.md). `onControlKeyDown/Up` (Escape, F-keys) are universe events of the same page.

## Mouse variables

Read-only unless the table says otherwise. "Game" variants (`mousebuttons`, `leftmousebutton`, `middlemousebutton`, `rightmousebutton`) are `0`/`false` while another GUI control has the focus; the `...global` variants ignore the focus.

| Variable | Type | Meaning |
| --- | --- | --- |
| `mousex`, `mousey` | number, **read and write** | Mouse position in **world tiles** (level origin included). Assigning moves the OS pointer to the screen point showing that world tile; the other coordinate is kept. Nothing happens without a main player in a level or without a canvas. |
| `mousescreenx`, `mousescreeny` | integer, **read and write** | Mouse position in **screen pixels** relative to the game view (the view's offset is subtracted when reading and added when writing). |
| `mousebuttons`, `mousebuttonsglobal` | integer | Bits of the held buttons: `1` left, `2` middle, `4` right. |
| `leftmousebutton`, `middlemousebutton`, `rightmousebutton` (+ `...global`) | boolean | One button held. |
| `mousewheeldelta` | integer | Wheel steps of the last wheel event. |
| `selectedweapon`, `selectedsword` | integer, read and write | Position in the weapon list of the weapon in the first and second slot; `-1` when none. Writing an out-of-range position changes nothing. |

To turn a view with the mouse, or to hide the pointer, see [mouse capture](mouse-capture.md) (client 7.043).

## Screen and window

| Name | Behaviour |
| --- | --- |
| `screenwidth`, `screenheight` (variables) | Size in pixels of the main window's screen. |
| `screenpixelscale` (variable) | Always `1`. |
| `screendpi` (variable) | Since client 7.035. Pixels per inch of the screen, in the pixels of `screenwidth`: `screendpi * 0.4` is about a centimeter. 96 on a computer, or more when the desktop is scaled (on Windows since client 7.037); an estimate in a browser (160 on a touch screen, else 96). |
| `safeleft`, `safetop`, `saferight`, `safebottom` (variables) | Since client 7.035. Pixels at each edge that a notch or a system bar covers, in the pixels of `screenwidth`; 0 on computers and in the browser. `GameControl.onResize` is raised when they change, also at the same size. |
| `isfullscreenmode()` | Is the window full screen. |
| `getresolutionlist()` | Array of text entries, the full-screen resolutions of the main window; `0` without a window. |
| `getrefreshrates()` | Since client 7.043. Array of the refresh rates of the monitor, lowest first (before client 7.045 only those at the size of `$pref::video::fullscreenmode`); empty where the rate cannot be chosen. See [`$pref::video::refreshrate`](client-globals-variables.md#video-and-window). |
| `getdisplaydevicelist()` | Always returns no list (`0`) in this client. |
| `getdesktopresolution()` | Desktop resolution as text. |
| `supportsopenglshader()` | Can OpenGL shaders be used. `1` on the web and Android too since client 7.029 (before that `0`, although shaders ran). |
| `isapplicationactive`, `isopengl`, `isgame3d`, `isgameplugin` (variables) | Window active / OpenGL window / showing the 3D view / running inside a parent window. |
| `getmemoryusage()` | Working set of the process in bytes. |
| `getplayerlisticons()` | Array of the names of the status icons of the player list. |
| `setcursor2(image)` | Picture of the mouse cursor of the main canvas. |
| `cursoron()`, `cursoroff()`, `iscursoron()` | Show / hide / ask the cursor of the main canvas. |
| `openurl(url)` | Opens the web address in the system browser. Since client 7.038 the player is asked first; see [restrictions](client-restrictions.md#links). |
| `openurl2(url, a, b)` | Same as `openurl`; the two extra numbers are ignored. |
| `opengameurl(url)` | Opens an Alpaxis link (`alpaxis://...`) in the game. Since client 7.038 the player is asked first, as for `openurl`. |
| `toggledebugger()` | Opens or hides the debug window: frame and tick rates, slow frames, script times, network, sockets, level, light and error pages (the light page logs every light that goes on or off, and why), and a GUI page that lists the controls, those in external windows too, and the `showimg`/`showtext` images with their properties. No key opens it by itself; see [below](#a-key-for-the-debug-window). |

### A key for the debug window

Held modifiers are part of the key code of a control's `onKeyDown` (Shift adds 256, Ctrl 512), so Ctrl+Shift+] is `989`:

```gs2
//#CLIENTSIDE
function GameControl.onKeyDown(keycode) {
  if (keycode == 989) toggledebugger();
}
```

## Text measuring and wrapping

A text may start with `font@style@` fields: `"Arial@b@Hello"`. The font is the first field (empty means the default font), the style the second. When only a style is given the font name is still empty (`"@b@..."`).

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `gettextwidth(size, font, style, text)` | Width in pixels of `text` drawn in `font`/`style`. `size` is a **factor** of the base size 24, truncated: `1.0` is size 24, `0.5` is 12. | integer |
| `gettextheight(size, font, style)` | Height in pixels of one line. Note: **no text argument**. | integer |
| `wraptext(width, breaks, text)` | Breaks `text` into lines of at most `width` **characters**. `breaks` lists characters after which a line may break (for example `" "`). | array of lines |
| `wraptext2(width, size, breaks, text)` | Same, but `width` is in **pixels** and `size` the factor of the base size 24 (the font fields are read from the start of `text`). | array of lines |

## GUI canvas

| Function | Behaviour |
| --- | --- |
| `addcontrol(ctrl)` | Adds a control that has **no parent yet** to the game view (or, for an external window, to the main canvas). From client 7.045 that is the view that is shown, 2D or 3D; before, a script on a 3D map has to call `GameControl3D.addcontrol(ctrl)`, which still works. A control with a modal profile takes the keyboard focus. Ignored for anything that is not an unattached GUI control. |
| `pushdialog(ctrl)` | Shows the control as a dialog on its canvas (the main canvas if it has none). Raises `onDialogPush` on it. |
| `popdialog()` | Removes the top dialog of **every** canvas. Raises `onDialogPop`. |
| `setcontentcontrol(ctrl)` | Replaces the main GUI control of the control's canvas (the main canvas if it has none). |
| `loadtranslation(domain)` | Loads the `.po` file of a domain for the language in use, once per domain name, and asks the server for it when the client does not have it. See [translations](translations.md). |

Variables for GUI styles: `$pref::video::defaultguistyle` and `$pref::video::externalguistyle`; assigning a new value raises `onDefaultStyleChanges(style)` / `onExternalStyleChanges(style)`. See [preferences](client-globals-variables.md).

## Screenshots

All three need the output name to end in `.png`, `.jpg` or `.jpeg`; the file goes into the script file area (see [files](client-globals-files-sound-net.md#where-script-files-live)). A name that resolves to nothing, or no main player (for the two game variants), takes no picture and gives no error.

| Function | Parameters |
| --- | --- |
| `makescreenshotfull(file, width, height)` | Whole window including the GUI. `width` or `height` of `0` or less (the help says `-1`) use the captured size. |
| `makescreenshotgame(file, mask, width, height)` | The game view at the player's position, without the GUI, at `width` x `height` pixels. |
| `makescreenshot2(file, mask, x, y, z, width, height)` | Draws the world around (x, y) with height offset `z` (taken off the y position) at `width` x `height` pixels. |

`mask` selects what is drawn: `1` local player, `2` other players, `4` NPCs, `8` particles of removed objects, `0x10` weapon showimgs, `0x20` day/night effect; `0x3F` is everything (`allrenderobjecttypes` reads `0x3F`).

## Video recording

| Name | Behaviour |
| --- | --- |
| `startrecordvideo()` | Starts recording only if `adventure_setallowrecordbyscript(true)` was called by a privileged script; otherwise returns `false`. |
| `stoprecordvideo()` | Stops recording under the same rule. |
| `setstreamingmode("rtmp")` | Switches to streaming mode 2 (returns `true`). `"rtp"` only returns whether the program is already in mode 1; any other text returns `false`. |
| `isrecordingvideo` | `true` while recording. |
| `isstreamingvideo` | `"rtp"`, `"rtmp"` or empty. |

The `$pref::capture::*` settings are in [preferences](client-globals-variables.md#preferences-pref).

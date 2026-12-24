# GUI Controls Reference

GuiControl is the base GUI control. **All GUI controls inherit from GuiControl**, so the variables, functions, and events listed in the GuiControl section are available to ALL other GUI controls.

**Inheritance Hierarchy:**
```
TScriptVar
  └── GuiControl (base class)
        ├── GuiTextCtrl
        │     ├── GuiWindowCtrl
        │     ├── GuiTextEditCtrl
        │     │     └── GuiTextEditSliderCtrl
        │     ├── GuiPopUpMenuCtrl
        │     └── GuiPopUpEditCtrl
        ├── GuiMLTextCtrl
        │     ├── GuiMLTextEditCtrl
        │     │     └── GuiPMEditCtrl
        │     ├── GuiPMCtrl
        │     └── GuiPMHistoryCtrl
        ├── GuiButtonBaseCtrl
        │     ├── GuiButtonCtrl
        │     ├── GuiBitmapButtonCtrl
        │     └── GuiCheckBoxCtrl
        │           └── GuiRadioCtrl
        ├── GuiArrayCtrl
        │     ├── GuiTextListCtrl
        │     └── GuiTreeViewCtrl
        ├── GuiAnimationCtrl
        │     ├── GuiSlideShowCtrl
        │     └── GuiAccordionCtrl
        ├── GuiContextMenuCtrl
        │     └── GuiStartMenuCtrl
        ├── GuiScrollCtrl
        ├── GuiFrameSetCtrl
        ├── GuiStretchCtrl
        ├── GuiTabCtrl
        ├── GuiMenuCtrl
        ├── GuiSliderCtrl
        ├── GuiProgressCtrl
        ├── GuiBitmapCtrl
        ├── GuiBitmapBorderCtrl
        ├── GuiShowImgCtrl
        ├── GuiDrawingPanel
        ├── GuiHtmlCtrl
        ├── GuiTilesCtrl
        └── GuiGameCtrl
```

**Important:** Every GUI control inherits the common variables, functions, and events from GuiControl. Only control-specific additions are documented for each control type.

## Creating GUI Controls

```gs2
new GuiControl("ControlName") {
    profile = "GuiDefaultProfile";
    x = 100;
    y = 100;
    width = 200;
    height = 100;
}
```

## Common Variables

Every control has these.

### Place and size

| Name | Type | Description |
|------|------|-------------|
| `x`, `y` | int | Position in the parent |
| `width`, `height` | int | Size in pixels, at least 1 |
| `position` | string | `x` and `y` together, as `"x y"` or `{x, y}` |
| `extent` | string | `width` and `height` together (e.g. `"200 100"`) |
| `bounds` | string | `{x, y, width, height}` |
| `clientwidth`, `clientheight`, `clientextent` | int, string | Size of the area for the child controls. Writing it resizes the whole control so that this area gets the size |
| `minextent`, `minsize` | string | Smallest size as "width height" (default `8 8`) |
| `horizsizing` | string | What happens when the parent is resized: "right", "left", "center", "width", "relative" |
| `vertsizing` | string | The same vertically: "bottom", "top", "center", "height", "relative" |
| `canmove` | boolean | The user can move the control with the mouse |
| `canresize`, `resizewidth`, `resizeheight` | boolean | The user can resize the control, or only its width or height |
| `clipmove` | boolean | The user cannot move the control outside its parent (default true) |

### Look

| Name | Type | Description |
|------|------|-------------|
| `visible` | boolean | Whether the control is shown |
| `profile` | object | The [profile](gui-profiles.md) with the colors, font and skin. A value that is no profile is ignored |
| `useownprofile` | boolean | Set to true before changing `profile`, so that other controls keep theirs |
| `red`, `green`, `blue`, `alpha` | float | Color and opacity, `0` to `1` |
| `color` | string | The color as `{red, green, blue, alpha}`, `0` to `255` |
| `mode` | int | How it is drawn: `0` add, `1` transparent (default), `2` subtract, `3` day/night |
| `rotation` | float | Rotation in radians |
| `rotationcenter` | string | Point it turns around, default `{0, 0}` |
| `style` | string | Style file of the control |
| `shader` | object | [Shader](client-shaders.md) the control and its children are drawn with (Alpaxis addition) |
| `clipchildren` | boolean | Children are cut at the edges of the control (default true) |
| `cliptobounds` | boolean | The control is cut at its own edges (default true). No effect when the parent has `clipchildren = false` |
| `bitmapcache` | boolean | Keeps the drawn control and its children as one picture. Faster with many small parts that rarely change |
| `fastchildrender` | boolean | Draws many `GuiBitmapCtrl` children faster. They must have no children, no colors, no `tile` and no `bitmaprectangle` |
| `flickering` | boolean | The control shows and hides itself by turns |
| `flickertime` | float | Length of a flicker period in seconds (default 1) |
| `flickerbasetime` | float | Time shift, so that controls with the same period do not flicker together, e.g. `random(0, 1)` |

### Input and hints

| Name | Type | Description |
|------|------|-------------|
| `active` | boolean | Whether the control can be used |
| `awake` | boolean (read only) | Whether the control is on the screen |
| `cursor` | string | Mouse cursor over the control: `default`, `hand` or `pointer`, `text`, `crosshair`, `drag`, `col-resize`, `row-resize`, `wait`, `progress`, `help` |
| `hint` | string | Text shown when the mouse rests on the control |
| `hinttime` | float | Seconds until the hint is shown (default 0.5) |
| `showhint` | boolean | Whether the hint is shown |
| `firstresponder` | object | The child that has the keyboard |
| `lockmousedown` | boolean | A click keeps the mouse with the control until the button is released, as on a button |
| `areaclickpriority` | int | On phones: `2` can be hit by a touch near it (buttons), `1` gives way to buttons near it (text fields), `0` only a direct touch |
| `acceptdropfiles` | boolean | Files dropped on the window reach `onDropFiles` |
| `scrolllinex`, `scrollliney` | int | For the first control in a `GuiScrollCtrl`: how many pixels one click on a scroll arrow moves |
| `editing` | boolean | Whether the control is in editing mode |

### Tree and animation

| Name | Type | Description |
|------|------|-------------|
| `parent` | object (read only) | The control it is in |
| `controls` | array (read only) | Its child controls |
| `isinanimation` | boolean | An [animation](#animations) is running. Setting it to `false` stops all of them |
| `isininoutanimation` | boolean | An animation that shows or hides the control is running. Setting it to `false` stops those |

## Common Functions

| Function | Description |
|----------|-------------|
| `addcontrol(control)` | Puts a control inside this one |
| `clearcontrols()` | Removes all child controls |
| `destroy()` | Deletes the control and its children |
| `getparent()` | The control it is in |
| `show()`, `hide()` | Shows or hides the control and stops its in and out animations |
| `showtop()` | `show()`, `tabfirst()` and `bringtofront()` in one |
| `bringtofront()`, `pushtoback()` | Moves the control over or under its neighbours |
| `isactuallyvisible()` | Whether the control and everything it is in are visible |
| `resize(x, y, width, height)` | Moves and resizes the control |
| `sortcontrols()` | Orders the children by their `y`, then by their `x` |
| `makefirstresponder(bool)` | Takes the keyboard (true) or gives it up (false) |
| `isfirstresponder()` | Whether the control has the keyboard |
| `tabfirst()` | Gives the keyboard to the first control inside that the Tab key stops at |
| `globaltolocalcoord({x, y})` | Turns a point of the screen into a point of the control |
| `localtoglobalcoord({x, y})` | The other way round |
| `findcontrol({x, y})` | The control inside at a point |
| `startdrag()` | Starts moving the control with the mouse; call it while the left button is down |
| `mouselock(mouse)` | Keeps `onMouseDragged` and `onMouseUp` coming when the mouse leaves the control. `mouse` is the fifth parameter of the mouse events, usually `0` |
| `mouseunlock(mouse)`, `mouseunlockall()` | Ends that for one mouse or all |
| `ismouselocked(mouse)` | Whether the mouse is locked to the control |
| `createanimation()` | Makes an [animation](#animations) of the control |
| `stopanimations()` | Stops all its animations |
| `stopinoutanimations()` | Stops those that show or hide it |
| `repaint()` | Draws the whole control again. Only needed for windows outside the game |

A function a control does not have is a script error. The array functions `add` and `clear` are the exception: calling them on a control does nothing and reports nothing. Use `addrow` and `clearrows`.

## Common Events

| Event | Description |
|-------|-------------|
| `onAdd()`, `onRemove()` | The control was put into another one, or taken out |
| `onWake()`, `onSleep()` | The control came on the screen, or left it |
| `onShow()`, `onHide()` | The control was shown or hidden |
| `onMove(newx, newy)` | The control was moved |
| `onResize(newwidth, newheight)` | The control was resized |
| `onAction()` | Button pressed, Enter in a text field, slider moved |
| `onDialogPush()`, `onDialogPop()` | A dialog was opened (pushDialog) or closed (popDialog) |
| `onStyleChanges()` | The style of the control changed |
| `onAnimationFinished(transition)` | The last [animation](#animations) ended |
| `onBecomeFirstResponder()`, `onLoseFirstResponder()` | The control got or lost the keyboard |
| `onKeyDown(keycode, keystr, scancode)`, `onKeyUp(...)` | Key pressed or released while the control has the keyboard |
| `onMouseDown(mod, x, y, clicks, mouse)`, `onMouseUp(...)` | Left button pressed or released |
| `onMouseEnter(...)`, `onMouseLeave(...)`, `onMouseMove(...)` | The mouse came in, left, or moved |
| `onMouseDragged(...)` | The mouse moved with the left button down |
| `onRightMouseDown(...)`, `onRightMouseUp(...)`, `onRightMouseDragged(...)` | The same for the right button |
| `onMouseWheelUp(...)`, `onMouseWheelDown(...)` | Mouse wheel turned |
| `onMouseYawPitch(xaxis, yaxis)` | Mouse event in Alpaxis 3D when the mouse is turned off |
| `onStartDrag()`, `onStopDrag()` | The user started or stopped moving the control |
| `onDropFiles(x, y, files)` | Files were dropped on the control; `files` is an array of names. Needs `acceptdropfiles` |

All mouse events have the same five parameters: the modifier keys, `x` and `y` on the screen, the number of clicks, and the number of the mouse or finger.

## Animations

`createanimation()` returns an animation object. Give it a `transition` and it plays by itself.

```gs2
function showPanel() {
  temp.anim = Info_Panel.createanimation();
  temp.anim.transition = "fadein";
  temp.anim.duration = 0.3;
}

// Slide to another place and become half transparent.
function movePanel() {
  temp.anim = Info_Panel.createanimation();
  temp.anim.transition = "transform";
  temp.anim.bounds = {200, 10, 100, 50};
  temp.anim.alpha = 0.5;
  temp.anim.duration = 0.5;
  temp.anim.timing = "sinus";
}

function Info_Panel.onAnimationFinished(transition) {
  echo("done: " @ transition);
}
```

| Member | Type | Description |
|--------|------|-------------|
| `transition` | string | What it does, see below |
| `duration` | float | Seconds it lasts (default 1) |
| `delay` | float | Seconds before it starts (default 0) |
| `timing` | string | `linear` (default) or `sinus`, which starts and ends softly |
| `bounds`, `alpha`, `rotation` | | For `transform`: what the control changes to. What is not set stays |
| `amplitude` | float | Size of the swing of `moveupdown`, `moveleftright` and `zoominout` (default 32) |
| `interval` | float | Seconds of one swing of those (default 1) |
| `sound` | string | Sound played when it starts |
| `tabfirstonshow` | boolean | After showing the control, give the keyboard to its first field (default true) |
| `currenttime` | float | Seconds played so far |

| Kind | Transitions |
|------|-------------|
| Change to new values | `transform` |
| Show the control | `fadein`, `moveinleft`, `moveinright`, `moveintop`, `moveinbottom`, `flipinleft`, `flipinright`, `rotateinleft`, `rotateinright`, `zoomin`, `growin`, `shrinkin` |
| Hide it at the end | `fadeout`, `moveoutleft`, `moveoutright`, `moveouttop`, `moveoutbottom`, `flipoutleft`, `flipoutright`, `rotateoutleft`, `rotateoutright`, `zoomout`, `growout`, `shrinkout` |
| Swing | `moveupdown`, `moveleftright`, `zoominout` |

Several animations can run on one control; `onAnimationFinished` comes after the last one.

---

## GuiWindowCtrl

A window control with title bar and optional close button.

```gs2
new GuiWindowCtrl("MyWindow") {
    profile = "GuiBlueWindowProfile";
    clientrelative = true;
    canmove = true;
    canresize = true;
    canclose = true;
    closequery = true;
    text = "Window Title";
}

function MyWindow.onCloseQuery() {
    MyWindow.hide();
}
```

**Additional Variables:**

| Name | Type | Description |
|------|------|-------------|
| `text` | string | Window title |
| `canclose`, `canminimize`, `canmaximize` | boolean | Show the button (default true) |
| `minimized`, `maximized` | boolean | State of the window; can be set |
| `clientrelative` | boolean | Child controls are placed inside the title bar and borders. `clientwidth` and `clientheight` give the room there is (default false) |
| `closequery` | boolean | The close button calls `onCloseQuery` instead of hiding the window (default false) |
| `destroyonhide` | boolean | The window is deleted when it is hidden, also by its close button (default false) |
| `tile` | boolean | The skin is repeated instead of stretched (default true) |
| `dockable` | boolean | Whether the window can be docked |
| `isexternal` | boolean | Shows the window as its own window outside the game |
| `istoolwindow` | boolean | The outside window has a small title bar |
| `ispopup` | boolean | The outside window is a [popup](#popup-windows) without a title bar (default false) |
| `showontaskbar` | boolean | The outside window has a taskbar button (Windows) |
| `externalwindow` | object (read only) | The outside window: `x`, `y`, `width`, `height`, `position`, `extent`, `bounds`, and read only `screenwidth`, `screenheight`, `screenbounds` |

| Function | Description |
|----------|-------------|
| `isactivewindow()` | Whether it is the top window |
| `openatmouse()` | Shows an external window at the mouse pointer; see [popup windows](#popup-windows) |

| Event | Description |
|-------|-------------|
| `onCloseQuery()` | The close button was pressed and `closequery` is set |
| `onTextChanged(text)` | The title changed |

Without `closequery` the close button hides the window, which calls `onHide`.

### Popup windows

From client 7.026. A window with `isexternal` and `ispopup` set to `true` is a window of its own without a title bar, for menus that may reach past the window they belong to. It stays on top, has no taskbar button, and hides on Escape or when another window is clicked. Set `ispopup` before the window is shown.

`openatmouse()` shows an external window at the mouse pointer. Where it would stick out of the screen the pointer is on, it opens to the left of the pointer or above it. It returns `false` and shows nothing where windows stay inside the game (full screen, browser, phone); open the menu inside the game there, for example with [popup](gui-html-ctrl.md#popupx-y).

```gs2
//#CLIENTSIDE
function onCreated() {
  new GuiWindowCtrl("Menu_Window") {
    profile = "GuiBlueWindowProfile";
    isexternal = true;
    ispopup = true;
    width = 160;
    height = 60;
    visible = false;
    new GuiHtmlCtrl("Menu_Page") {
      width = 160;
      height = 60;
      html = "<div id='pm'>Open PM</div><div id='profile'>View Profile</div>";
    }
  }
}

function List_Page.onHtmlRightClick(id, x, y) {
  if (!Menu_Window.openatmouse()) echo("windows stay inside the game");
}

function Menu_Page.onHtmlClick(id) {
  Menu_Window.hide();
  echo(id);
}
```

---

## GuiButtonCtrl

A clickable button.

```gs2
new GuiButtonCtrl("MyButton") {
    profile = "GuiBlueButtonProfile";
    text = "Click Me";
    width = 100;
    height = 30;
}

function MyButton.onAction() {
    echo("Button clicked!");
}
```

**Additional Variables**, also on check boxes, radio buttons and bitmap buttons:

| Name | Type | Description |
|------|------|-------------|
| `text` | string | Button text. The letter after a `&` is its shortcut key |
| `buttontype` | string | `PushButton` (default), `ToggleButton` stays pressed until the next click, `RadioButton` is released by another one of its group |
| `checked` | boolean | State of a toggle or radio button |
| `groupnum` | int | Group of a radio button; `-1` for none (default) |

The functions `gettext()` and `settext(text)` do the same as `text`.

Only on `GuiButtonCtrl`:

| Member | Description |
|--------|-------------|
| `stylesection` | Section of the style file the button is drawn from |
| `seticonsize(width, height)` | Gives the button an icon, 0 to 64 pixels. `icon` is then a [drawing panel](#guidrawingpanel) to draw it on; a size of 0 removes it |

---

## GuiCheckBoxCtrl

A checkbox control for boolean options. It has the members of a [button](#guibuttonctrl); `checked` is its state.

```gs2
new GuiCheckBoxCtrl("MyCheckbox") {
    profile = "GuiBlueCheckBoxProfile";
    text = "Enable Option";
    checked = true;
}

function MyCheckbox.onAction() {
    if (MyCheckbox.checked) {
        echo("Checked!");
    }
}
```

---

## GuiRadioCtrl

Radio button for mutually exclusive options. Only one button of a `groupnum` in the same parent can be `checked`.

```gs2
new GuiRadioCtrl("Option1") {
    profile = "GuiBlueRadioProfile";
    text = "Option 1";
    groupnum = 1;
    checked = true;
}

new GuiRadioCtrl("Option2") {
    profile = "GuiBlueRadioProfile";
    text = "Option 2";
    groupnum = 1;
}
```

---

## GuiTextEditCtrl

Text input field.

```gs2
new GuiTextEditCtrl("MyInput") {
    profile = "GuiBlueTextEditProfile";
    width = 200;
    height = 20;
    maxchars = 100;
}

function MyInput.onAction(text) {
    echo("Entered: " @ text);
    MyInput.text = "";
}
```

**Additional Variables:**

| Name | Type | Description |
|------|------|-------------|
| `text` | string | Current text |
| `maxchars` | int | Longest text (default 255; `0` for no limit) |
| `password` | boolean | Shows stars instead of the text |
| `inputtype` | string | `password` shows stars, on every client. On Android it also chooses the [on-screen keyboard](client-globals-screen-input-gui.md#on-screen-keyboard-android): `default`, `password`, `numbers`, `email` or `url` |
| `historysize` | int | How many entered texts the arrow keys bring back (default 0) |
| `tabcomplete` | boolean | The Tab key calls `onTabComplete` |
| `showcursor` | boolean | Whether the cursor is shown |
| `deniedsound` | string | Sound for a key that is refused |

To accept only numbers, set `numbersonly = true` in the control's [profile](gui-profiles.md#behavior).

| Function | Description |
|----------|-------------|
| `gettext()`, `settext(text)` | The same as `text` |
| `setselection(start, end)` | Selects a part of the text |
| `undo()` | Takes the last change back |

| Event | Description |
|-------|-------------|
| `onAction(text)` | Enter was pressed |
| `onTextChanged(text)` | The text changed |
| `onTabComplete(shift)` | Tab was pressed; needs `tabcomplete` |

---

## GuiMLTextEditCtrl

Multi-line text edit control.

```gs2
new GuiMLTextEditCtrl("MyMultiInput") {
    profile = "GuiBlueMLTextEditProfile";
    width = 300;
    height = 150;
}
```

It has every member of [GuiMLTextCtrl](#guimltextctrl) (finding, selecting, lines, `syntaxhighlighting`) plus:

| Variable | Type | Description |
|----------|------|-------------|
| `tabspaces` | int | Spaces a Tab stands for. When set, Tab moves the selected lines to the right; Shift+Tab moves them, or the cursor's line, back |
| `autoindenting` | boolean | A new line starts with the indent of the line before it |
| `undostacksize` | int | Number of changes that can be undone (default 16) |
| `showcursor` | boolean | Whether the cursor is shown (default true) |

| Function | Description |
|----------|-------------|
| `replaceselection(text)` | Replaces the selected text, or inserts at the cursor without a selection. One undo takes it back |

A small script editor. `GuiBlueMLTextEditProfile` must exist when the script runs, see [Built-in Blue Profiles](gui-profiles.md#built-in-blue-profiles):

```gs2
//#CLIENTSIDE
function onCreated() {
  new GuiBlueMLTextEditProfile("MyCodeProfile") {
    fontcolorcomment = {125, 118, 155};
  }
  new GuiMLTextEditCtrl("Code_Edit") {
    profile = "MyCodeProfile";
    width = 400;
    height = 300;
    syntaxhighlighting = true;
    tabspaces = 2;
    autoindenting = true;
  }
}

// Replaces the next "old" from the start of the text.
function replaceNext(old, new_) {
  temp.pos = Code_Edit.findtext(old, 1);
  if (temp.pos < 0) return;
  Code_Edit.selecttext(temp.pos, old.length());
  Code_Edit.replaceselection(new_);
}
```

---

## GuiScrollCtrl

Scrollable container. Put one control with the content inside; when it is larger than the view, it can be scrolled.

```gs2
new GuiScrollCtrl("MyScroll") {
    profile = "GuiBlueScrollProfile";
    width = 200;
    height = 150;
    hscrollbar = "alwaysOff";
    vscrollbar = "dynamic";
}
```

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `hscrollbar`, `vscrollbar` | string | "alwaysOn", "alwaysOff" or "dynamic" (only when the content does not fit) |
| `scrollpos` | string | Position as `{x, y}`; can be set |
| `childmargin` | string | Space between the border and the content, as `"x y"` |
| `wheelscrolllines` | int | Lines per turn of the mouse wheel (default 6) |
| `constantthumbheight` | boolean | The slider of the bar always has its smallest size |
| `willfirstrespond` | boolean | The keyboard scrolls the control (default true) |
| `tile` | boolean | The background of the skin is repeated |

| Function | Description |
|----------|-------------|
| `scrollto(x, y)` | Scrolls to a position, kept within the content |
| `scrolldelta(x, y)` | Scrolls by an amount |
| `scrolltotop()`, `scrolltobottom()` | Scrolls to the start or the end |
| `scrollrectvisible(x, y, width, height)` | Scrolls until a part of the content is in view |

| Event | Description |
|-------|-------------|
| `onScrolled(x, y, dx, dy)` | New position and how far it moved |

---

## GuiTextCtrl

Simple text display.

```gs2
new GuiTextCtrl("MyLabel") {
    profile = "GuiBlueTextProfile";
    text = "Hello World";
}
```

| Member | Description |
|--------|-------------|
| `text`, `gettext()`, `settext(text)` | The text |
| `maxchars` | Longest text (default 255; `0` for no limit) |
| `stylesection` | Section of the style file it is drawn from; `Clock` for the look of the taskbar clock |
| `onTextChanged(text)` | Event: the text changed |

---

## GuiMLTextCtrl

Multi-line formatted text display.

```gs2
new GuiMLTextCtrl("MyText") {
    profile = "GuiBlueMLTextProfile";
    text = "<font size=18 color=#e0be75><b>Highlighted</b></font><br>Second line";
}
```

The markup can mix emphasis, font size and color, and line breaks in one control. Escape dynamic values before inserting them into markup so characters such as `<`, `>`, and `&` remain literal text.

**Functions:**

| Function | Description |
|----------|-------------|
| `gettext()`, `settext(text)` | Read or replace the text. `settext("")` empties it |
| `addtext(text, update)` | Adds text at the end. `update`: lay the text out again at once |
| `findtext(text, flags)` | Position of the first match, `-1` when there is none. `flags`: `1` go on from the start when the end is reached, `2` match the case; add them together |
| `findtextat(text, start, flags)` | The same, from position `start` |
| `replacetext(find, replacement, flags)` | Replaces the matches and returns how many |
| `selecttext(start, length)` | Selects a part of the text; returns whether it could |
| `deselecttext()` | Selects nothing |
| `getselectedposition()`, `getselectedlength()` | Start and length of the selection, `-1` when there is none |
| `getlines()`, `setlines(array)` | The whole text as an array of lines |
| `getline(index)`, `getlinecount()` | One line; the number of lines |
| `getcursorline()` | Line the cursor is in |
| `getcolumnandlineofposition(position)` | Column and line of a position, as one text |
| `setcursorcolumnandline(column, line)` | Moves the cursor |
| `scrolltotop()`, `scrolltobottom()`, `scrolltoline(line)`, `scrolltoposition(position)`, `scrolltotag(name)` | Scroll to a place in the text |
| `reflow()` | Lays the text out now instead of when it is next drawn, so that the control has its new size |
| `trimhorizontally()` | Removes the space left and right of centered text |

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `text` | string | The text with its markup |
| `plaintext` | string | The text as it is, without escaping characters. The markup stays in it |
| `syntaxhighlighting` | boolean | Shows the text as a coloured script instead of markup. The colours come from the [profile](gui-profiles.md#colors-of-a-highlighted-script). A tab character goes to the next multiple of four spaces |
| `wordwrap` | boolean | Wraps the text at the width of the control (default true) instead of growing with it |
| `parsetags` | boolean | Reads the markup (default true) |
| `allowedtags`, `disallowedtags` | string | Comma separated tags that are read, or not |
| `htmllinks` | boolean | A click on a link opens the browser, without an `onURL` of your own |
| `urlbase` | string | Address that relative links start from |
| `htmlcompatibility` | boolean | Reads the text more like a web page |
| `maxchars` | int | Limit of the text: one character less than this number fits. `-1` for none (default) |
| `cursorposition` | int | Position of the cursor in the text |
| `deniedsound` | string | Sound when the limit is reached |

| Event | Description |
|-------|-------------|
| `onURL(address)` | A link was clicked |
| `onSelectTag(alt)`, `onRightSelectTag(alt)` | A picture with an `alt` text was clicked, left or right |
| `onReflow(width, height)` | The text was laid out and has this size |
| `onCursorLineChanged(line)` | The cursor is in another line |

---

## GuiShowImgCtrl

Display an image or an animation.

```gs2
new GuiShowImgCtrl("MyImage") {
    image = "block.png";
    x = 100;
    y = 100;
}
```

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `image` | string | Image filename |
| `ani` | string | Animation to play instead of an image |
| `dir` | int | Direction of the animation, 0 to 3 |
| `offsetx`, `offsety` | int | Moves the image away from the corner of the control |
| `layer` | int | Layer of the image (default 4) |
| `red`, `green`, `blue` | float | Tint (0-1) |
| `alpha` | float | Opacity (0-1) |
| `rotation` | float | Rotation in radians |
| `zoom` | float | Zoom factor |

---

## GuiTreeViewCtrl

Tree view for hierarchical data.

```gs2
new GuiTreeViewCtrl("MyTree") {
    profile = "GuiBlueTreeViewProfile";
}

function fillTree() {
    MyTree.clearnodes();
    MyTree.addnodebypath("Weapons/Sword", "/");
    MyTree.addnodebypath("Weapons/Bow", "/");
    MyTree.getnodebypath("Weapons", "/").expanded = true;
}

function MyTree.onSelect(node, path) {
    echo(path);    // Weapons/Sword
}
```

`addnodebypath` makes the nodes of the path that are missing. The second parameter is the character between the names; empty means `/`.

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `nodes` | array (read only) | The top nodes |
| `expandondoubleclick` | boolean | A double click opens or closes a node (default true) |
| `firstlinevisible` | boolean | The top nodes have a line and box of their own (default true) |
| `boxwidth`, `statuswidth` | int | Width of the box that opens a node (default 12), and indent of each level (default 20) |
| `columns`, `clipcolumntext`, `fitparentwidth` | | As in [GuiTextListCtrl](#guitextlistctrl) |
| `sortmode`, `sortorder`, `groupsortorder` | string | As in [GuiTextListCtrl](#guitextlistctrl) |

**Functions:**

| Function | Description |
|----------|-------------|
| `addnode(name)` | Adds a top node and returns it |
| `addnodebypath(path, separator)` | Adds a node by its path and returns it |
| `getnode(name)`, `getnodebypath(path, separator)` | Finds a node; `null` when there is none |
| `getselectednode()` | The selected node |
| `getnodeat(x, y)` | The node at a point of the screen |
| `clearnodes()`, `clearrows()` | Removes all nodes |
| `addlines(array, recurse)` | Adds a node for every element of an array |
| `addvars(object, recurse)` | Adds a node for every member of an object. `recurse` adds what is inside each of them too |
| `sort()` | Sorts all levels by `sortmode` |
| `seticonsize(width, height)` | Gives every node an `icon` to draw on, 0 to 64 pixels |

**Events:** `onSelect`, `onDblClick`, `onOpenMenu` (right click), `onExpand`, `onFold` and `onMouseOverCell` have the parameters `(node, path, dottedpath)`: the node, its path with `/` and its path with `.` between the names. `onIconResized(width, height)` comes after `seticonsize`.

### Members of a node

A node also has the functions `addnode`, `addnodebypath`, `getnode`, `getnodebypath`, `addlines`, `addvars` and `clearnodes`, for what is below it.

| Member | Description |
|--------|-------------|
| `text`, `name` | Name of the node |
| `nodes` | Array of the nodes below it |
| `parent` | The node above it |
| `level` | Depth; a top node has `1` |
| `expanded` | Whether the nodes below are shown |
| `visible` | Whether the node is shown |
| `hint` | Hint of the node |
| `image`, `selectedimage`, `expandedimage`, `expandedselectedimage` | Number of the picture from the profile's bitmap, for each state |
| `profile`, `useownprofile` | Look of this node only |
| `sortvalue`, `sortgroup` | Numbers to sort by |
| `x`, `y`, `width`, `height`, `position`, `extent` | Where it was drawn (read only) |
| `select()` | Selects the node |
| `getfullname(separator)` | Path from the top |
| `destroy()` | Removes the node |

---

## GuiPopUpMenuCtrl

Dropdown menu control. `text` is the entry it shows.

```gs2
new GuiPopUpMenuCtrl("MyDropdown") {
    profile = "GuiBluePopUpMenuProfile";
    width = 120;
    height = 20;
    clearrows();
    addrow(1, "Option 1");
    addrow(2, "Option 2");
    setselected(1);
}

function MyDropdown.onSelect(id, text, index) {
    echo("Selected: " @ text);
}
```

**Functions:**

| Function | Description |
|----------|-------------|
| `addrow(id, text)` | Adds an entry. `addtext(text, id)` is the old form |
| `clearrows()` | Removes all entries |
| `setselected(id)`, `setselectedbytext(text)` | Selects an entry |
| `getselected()` | Id of the selected entry, `-1` for none |
| `getselectedtext()` | Its text |
| `findtext(text)` | Index of an entry, `-1` for none |
| `rowcount()` | Number of entries |
| `forceonaction()`, `forceclose()` | Opens or closes the list |

`rows` is the array of the entries; they have the [members of a list row](#members-of-a-row). The entries stay in the order they were added until `sort()` is called, which sorts them by name.

**Events:** `onSelect(id, text, index)`, and `onCancel()` when the list was closed without a choice. The text is empty after `onCancel`.

---

## GuiBitmapButtonCtrl

Button made of images. It has the members of a [button](#guibuttonctrl).

```gs2
new GuiBitmapButtonCtrl("MyBitmapBtn") {
    normalbitmap = "button_normal.png";
    mouseoverbitmap = "button_over.png";
    pressedbitmap = "button_down.png";
    width = 64;
    height = 24;
}
```

`setbitmap(image, state)` sets one of them: `0` normal, `1` mouse over, `2` pressed.

---

## GuiSliderCtrl

Slider/trackbar control. A control that is higher than wide is a vertical slider.

```gs2
new GuiSliderCtrl("MySlider") {
    profile = "GuiBlueSliderProfile";
    width = 150;
    height = 20;
    range = "0 100";
    value = 50;
}

function MySlider.onAction(value) {
    echo("Slider value: " @ int(value));
}
```

| Member | Description |
|--------|-------------|
| `range` | Smallest and largest value (default `"0 1"`) |
| `value` | The value (default 0.5) |
| `ticks` | Number of steps the slider keeps to while Shift or Ctrl is held (default 1000) |
| `onAction(value)` | Event: the slider was moved |
| `onReleaseSlider(value)` | Event: the slider was let go. Use it for work that is too slow for every move |

---

## GuiProgressCtrl

Progress bar display. `progress` goes from `0` to `1`.

```gs2
new GuiProgressCtrl("MyProgress") {
    profile = "GuiBlueProgressProfile";
    width = 150;
    height = 16;
    progress = 0.5; // 50%
}
```

---

## GuiDrawingPanel

Canvas for custom drawing. `GuiDrawingPanel` is an object type whose parent type is `GuiControl`. It inherits the common `GuiControl` variables, functions, and events.

```gs2
// Named panel used as a GUI control.
new GuiDrawingPanel("MyCanvas") {
    profile = "GuiDefaultProfile";
    x = 100;
    y = 100;
    width = 200;
    height = 200;
}

// An unnamed panel can be used as a temporary drawing surface and
// can also be created server-side.
temp.panel = new GuiDrawingPanel();
temp.panel.width = 200;
temp.panel.height = 200;
temp.panel.drawline(10, 10, 190, 190, 2);
temp.panel.drawtext(10, 30, "Hello");
```

**Additional Variables:**

| Name | Type | Description |
|------|------|-------------|
| `availablefilters` | object (read only) | Available filters for `filterrectangle()` |
| `enablecache` | boolean | Draws an image by itself once it has been downloaded (default true) |
| `parth` | integer (read only) | Height of the current image part |
| `partw` | integer (read only) | Width of the current image part |
| `partx` | integer (read only) | X position of the current image part |
| `party` | integer (read only) | Y position of the current image part |

**Functions:**

| Function | Description |
|----------|-------------|
| `clearall()` | Clear the entire drawing panel |
| `clearrectangle(x, y, width, height)` | Clear a rectangular area |
| `drawcurve(x1, y1, x2, y2, x3, y3, linewidth)` | Draw a curve with `profile.fontcolor`. The curve goes close to `x2, y2` but does not pass through it |
| `drawimage(x, y, sourceImage)` | Draw an image at the specified position |
| `drawimagerectangle(x, y, sourceImage, sourceX, sourceY, sourceWidth, sourceHeight)` | Draw a rectangular portion of an image at the specified destination position |
| `drawimagestretched(x, y, width, height, sourceImage, sourceX, sourceY, sourceWidth, sourceHeight)` | Draw an image portion stretched to the specified destination rectangle |
| `drawline(x1, y1, x2, y2, linewidth)` | Draw a line with `profile.fontcolor` |
| `drawobject(x, y, object)` | Draw an object at the specified position, such as `player` |
| `drawtext(x, y, text)` | Draw text using the current profile |
| `setdrawpalette(colors, transparent)` | Palette for what is drawn next: `{color0, color1, ...}` and the number of the transparent color |
| `filterrectangle(x, y, width, height, filterType)` | Returns a boolean after applying a filter. Supported filter types are `gray`, `nightgoggle`, `negative`, `updown`, `blackwhite`, and `lesscolors` |
| `maskimage(x, y, image, operation)` | Draw an image using the `add` or `multiply` mask operation |
| `saveimage(filename)` | Save the drawing panel under the specified filename |
| `saveimage2(filename, bitdepth)` | Save the drawing panel under the specified filename with a bit depth of `24` or `32` |

---

## GuiContextMenuCtrl

Menu that opens over the other controls, for example with the right mouse button.

```gs2
function onCreated() {
    new GuiContextMenuCtrl("MyContextMenu") {
        profile = "GuiBlueContextMenuProfile";
        width = 100;
        clearrows();
        addrow(1, "Copy");
        addrow(2, "Paste");
    }
}

function MyList.onOpenMenu(id, text, index) {
    MyContextMenu.openatmouse();
}

function MyContextMenu.onSelect(id, text, index) {
    echo("Chosen: " @ text);
}
```

| Member | Description |
|--------|-------------|
| `rows`, `addrow(id, text)`, `clearrows()`, `rowcount()` | The entries, as in [GuiTextListCtrl](#guitextlistctrl) |
| `openatmouse()` | Opens the menu at the mouse |
| `open(x, y)` | Opens it at a point of the screen |
| `close()`, `isopen()` | Closes it; whether it is open |
| `width` | Width of the list |
| `maxpopupheight` | Greatest height, then it scrolls (default 320) |
| `profile`, `scrollprofile` | Profile of the frame with the scroll bar |
| `textprofile` | Profile of the list |
| `onSelect(id, text, index)` | Event: an entry was chosen |
| `onCancel()` | Event: the menu was closed without a choice |

`GuiStartMenuCtrl`, the start menu of the taskbar, is a context menu with a `text` and the event `onTextChanged(text)`.

---

## GuiBitmapBorderCtrl

Displays a border made of a bitmap instead of simple lines. Look is defined by profile.

```gs2
new GuiBitmapBorderCtrl("MyBorder") {
    profile = "GuiBitmapBorderProfile";
    x = 10;
    y = 10;
    width = 160;
    height = 80;
}
```

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `tile` | boolean | Tile the border bitmap |

---

## GuiStretchCtrl

Stretches child controls to fit the control size. Useful for games inside GUI.

```gs2
new GuiStretchCtrl("MyStretch") {
    x = 10;
    y = 10;
    width = 160;
    height = 120;
    clientwidth = 176;   // Define the "virtual" area
    clientheight = 70;   // that gets stretched to actual size
}
```

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `clientwidth` | int | Width of area to stretch |
| `clientheight` | int | Height of area to stretch |
| `clientextent` | string | Combined as "{width,height}" |

Use `globalToLocalCoord()` and `localToGlobalCoord()` to translate between real mouse positions and scaled positions.

---

## GuiFrameSetCtrl

Divides its area into columns and rows. The child controls fill the frames from left to right and from top to bottom, and the user can move the lines between them.

```gs2
new GuiFrameSetCtrl("MyFrames") {
    profile = "GuiBlueFrameSetProfile";
    x = 10;
    y = 10;
    width = 300;
    height = 200;
    columncount = 2;
    rowcount = 1;

    new GuiControl("LeftSide") { }
    new GuiControl("RightSide") { }
}

function onCreated() {
    MyFrames.setcolumnoffset(1, 80);               // the second column starts at 80
    MyFrames.frames[0].minextent = "50 50";
}
```

| Member | Description |
|--------|-------------|
| `columncount`, `rowcount` | Number of columns and rows, also as `getcolumncount()`, `setcolumncount(n)`, `getrowcount()`, `setrowcount(n)`. A new number divides the area evenly |
| `getcolumnoffset(i)`, `setcolumnoffset(i, x)` | Left edge of a column. A value that is not between its neighbours is ignored |
| `getrowoffset(i)`, `setrowoffset(i, y)` | Top edge of a row |
| `autobalance` | Keeps all columns and rows the same size |
| `borderwidth` | Width of the lines (default 4) |
| `bordercolor` | Color of the lines |
| `borderenable` | Whether the lines are drawn: "alwaysOn", "alwaysOff" or "dynamic" |
| `bordermovable` | Whether the user can move them; the same values |
| `fudgefactor` | Space left free at both ends of a line |
| `frames` | Array of the frames. Each has `minextent` (default `20 20`), `borderwidth`, `bordercolor`, `borderenable` and `bordermovable` |

---

## GuiTextEditSliderCtrl

Number field with an up and a down button. Dragging the mouse up or down changes the value too.

```gs2
new GuiTextEditSliderCtrl("MySliderEdit") {
    profile = "GuiBlueTextEditSliderProfile";
    width = 100;
    height = 20;
    range = "0 100";
    increment = 5;
    value = 10;
}
```

| Name | Description |
|------|-------------|
| `value` | The number, kept within `range`. Set `range` first |
| `range` | Smallest and largest value (default `"0 100"`) |
| `increment` | Step of a button (default 1) |
| `format` | How the number is written: `%d` (default), or for example `%0.1f` for one decimal |
| `allowedit` | Lets the user type. Setting it to **any** value turns it on, `false` too, and it always reads as empty |

---

## GuiTabCtrl

Row of tabs. It only shows the tabs; show and hide the content in `onSelect`.

```gs2
new GuiTabCtrl("MyTabs") {
    profile = "GuiBlueTabProfile";
    width = 300;
    height = 24;
    tabwidth = 80;
    clearrows();
    addrow(0, "Tab 1");
    addrow(1, "Tab 2");
    setselectedrow(0);
}

function MyTabs.onSelect(id, text, index) {
    echo("Selected: " @ text);
}
```

There is no tab until rows are added. `add("Tab 1", 1)` adds none.

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `tabwidth` | int | Width of each tab (default 80) |
| `leveling` | int | Space above the tabs (default 5) |
| `overlapwidth` | int | Space before and between the tabs (default 3) |
| `rows` | array | The tabs. Each has `id`, `text` and `hint` |
| `selected` | object (read only) | The selected tab |
| `maxvisibletabs` | int (read only) | How many tabs fit |
| `iconwidth`, `iconheight` | int (read only) | Icon size, set with `seticonsize(width, height)` |

The functions are those of a [list](#guitextlistctrl) that work with one selected row: `addrow`, `insertrow`, `removerow`, `removerowbyid`, `clearrows`, `rowcount`, `findtext`, `findtextid`, `getrownumbyid`, `getselectedid`, `getselectedrow`, `getselectedtext`, `setselectedbyid`, `setselectedrow`, `clearselection`, `isidselected`, `isrowselected`, `getrowatpoint`, `getrowidatpoint`, `makevisible`, `makevisiblebyid` and `seticonsize`.

| Event | Description |
|-------|-------------|
| `onSelect(id, text, index)`, `onDeselect(id, text, index)` | A tab was selected, or left |
| `onMouseOverCell(id, text, index)` | The mouse is on another tab |
| `onOpenMenu(index, x, y)` | Right click on a tab |
| `onIconResized(width, height)` | The icon size changed |

---

## GuiMenuCtrl

Menu bar control. Each menu is a list of entries.

```gs2
new GuiMenuCtrl("MyMenu") {
    width = 400;
    height = 20;
}

function fillMenu() {
    MyMenu.clearmenus();
    temp.file = MyMenu.addmenu("File");
    temp.file.addrow(1, "Open");
    temp.file.addrow(2, "Save");
}

function MyMenu.onSelect(menu, id, text, index) {
    echo(menu @ ": " @ text);
}
```

| Member | Description |
|--------|-------------|
| `menus` | Array of the menus |
| `addmenu(name)` | Adds a menu and returns it. Fill it with `addrow(id, text)` |
| `findmenu(name)`, `removemenu(name)` | Finds or removes a menu |
| `clearmenus()` | Removes all menus |
| `seticonsize(width, height)`, `iconwidth`, `iconheight` | Size of the icons, 0 to 64 |
| `onSelect(menu, id, text, index)` | Event: an entry was chosen; `menu` is the name of its menu |
| `onCancel()` | Event: a menu was closed without a choice |
| `onIconResized(width, height)` | Event: the icon size changed |

---

## GuiPopUpEditCtrl

Text field with a dropdown list: the user can choose an entry or type.

```gs2
new GuiPopUpEditCtrl("MyComboEdit") {
    profile = "GuiBluePopUpMenuProfile";
    width = 150;
    height = 20;
    clearrows();
    addrow(1, "Option 1");
    addrow(2, "Option 2");
}
```

It has the functions and events of [GuiPopUpMenuCtrl](#guipopupmenuctrl). `text` is what the field shows. `getselected()` stays at the last chosen entry when the user types something else, so read `text`. `maxpopupheight` has no effect here.

---

## GuiTextListCtrl

List of text rows. Put it in a `GuiScrollCtrl`.

```gs2
new GuiScrollCtrl("ListScroll") {
    width = 200;
    height = 150;

    new GuiTextListCtrl("MyList") {
        profile = "GuiBlueTextListProfile";
        columns = "0 120";
        fitparentwidth = true;
        clearrows();
        addrow(1, "Sword" @ "\t" @ "25");
        addrow(2, "Bow" @ "\t" @ "40");
    }
}

function MyList.onSelect(id, text, index) {
    echo("Row " @ id);
}
```

**Variables:**

| Name | Type | Description |
|------|------|-------------|
| `rows` | array | The rows, see [below](#members-of-a-row) |
| `columns` | string | Column stop positions in pixels, separated by spaces; row text uses tabs to move between columns |
| `clipcolumntext` | boolean | Cuts the text at the end of its column (default false) |
| `fitparentwidth` | boolean | Makes the rows as wide as the scroll control (default true) |
| `resizecell` | boolean | Sizes the rows by their text (default true) |
| `enumerate` | boolean | Whether the rows are numbered (default false) |
| `selected` | object (read only) | The selected row |
| `selectedid`, `selectedrow` | int | Its id and index, `-1` for none; can be set |
| `allowmultipleselections` | boolean | Several rows can be selected (default false) |
| `sortmode` | string | What `sort()` compares: `"value"` (`sortvalue`), `"name"` (the text) or `"extension"` (of a file name). Empty by default, then `sort()` does nothing |
| `sortorder` | string | `"ascending"` (default) or `"descending"` |
| `sortcolumn` | int | Column to sort by, counted from 0. It reads back only as `0` or `1` |
| `groupsortorder` | string | Order of the `sortgroup` numbers, `"descending"` by default |
| `iconwidth`, `iconheight` | int (read only) | Icon size |

**Functions:** a row has an *id*, which you choose, and an *index*, its place in the list from `0`.

| Function | Description |
|----------|-------------|
| `addrow(id, text)` | Adds a row and returns it |
| `insertrow(index, id, text)` | Adds a row at a place and returns it |
| `setrowbyid(id, text)` | Changes the text of a row, or adds it when there is none with the id |
| `setrowactivebyid(id, bool)` | Whether the user can select the row |
| `removerow(index)`, `removerowbyid(id)` | Removes a row |
| `clearrows()` | Removes all rows |
| `rowcount()` | Number of rows |
| `findtext(text)`, `findtextid(text)` | Index or id of the row with exactly this text, `-1` for none |
| `getrownumbyid(id)` | Index of a row |
| `getselectedid()`, `getselectedrow()`, `getselectedtext()` | The selected row |
| `getselectedids()`, `getselectedrows()` | Arrays of all selected rows |
| `setselectedbyid(id)`, `setselectedrow(index)`, `setselectedbytext(text)` | Selects a row |
| `setselectedbyids(ids)`, `setselectedrows(indexes)` | Selects several; needs `allowmultipleselections = true` |
| `clearselection()` | Selects nothing |
| `isidselected(id)`, `isrowselected(index)` | Whether a row is selected |
| `getrowatpoint(x, y)`, `getrowidatpoint(x, y)` | The row at a point of the screen |
| `makevisible(index)`, `makevisiblebyid(id)` | Scrolls to a row |
| `sort()` | Sorts the rows. Call it again after adding some |
| `seticonsize(width, height)` | Gives every row an `icon`, a [drawing panel](#guidrawingpanel), 0 to 64 pixels |

**Events:**

| Event | Description |
|-------|-------------|
| `onSelect(id, text, index)` | A row was selected |
| `onDblClick(id, text, index)` | Double click on a row |
| `onOpenMenu(id, text, index)` | Right click on a row |
| `onDeleteKey(id, text, index)` | Delete was pressed; once for each selected row |
| `onMouseOverCell(id, text, index)` | The mouse is on another row |
| `onIconResized(width, height)` | The icon size changed |

### Members of a row

| Member | Description |
|--------|-------------|
| `id`, `text`, `hint` | Its id, text and hint. Also `gettext()` and `settext(text)` |
| `active` | Whether the user can select it |
| `profile`, `useownprofile` | Look of this row only |
| `image`, `selectedimage` | Number of the picture from the profile's bitmap behind the row, and when it is selected |
| `flickering`, `flickertime` | Lets the row flicker |
| `sortvalue`, `sortgroup` | Numbers to sort by; the groups come first |
| `x`, `y`, `width`, `height`, `position`, `extent` | Where it was drawn |

```gs2
function sortByPrice() {
    for (temp.row : MyList.rows)
        temp.row.sortvalue = temp.row.id;
    MyList.sortmode = "value";
    MyList.sortorder = "descending";
    MyList.sort();
}
```

---

## GuiBitmapCtrl

Simple bitmap/image display.

```gs2
new GuiBitmapCtrl("MyBitmap") {
    bitmap = "image.png";
    x = 100;
    y = 100;
}
```

| Member | Description |
|--------|-------------|
| `bitmap`, `setbitmap(image)` | Image filename |
| `tile` | Repeats the image instead of stretching it. `wrap` is the old name |
| `bitmaprectangle` | Shows only the part `{x, y, width, height}` of the image |
| `fullbitmap` | Whether the whole image is shown; `true` undoes `bitmaprectangle` |
| `setvalue(x, y)` | Moves the image inside the control |

---

## GuiSlideShowCtrl and GuiAccordionCtrl

Both show a set of images as pages and move from one to the next. A slide show moves whole pages; an accordion opens one page and leaves a strip of the others.

```gs2
new GuiSlideShowCtrl("MySlides") {
    width = 300;
    height = 120;
    animationtime = 0.5;
    isendless = true;
    temp.page = addrow(1);
    temp.page.image = "slide1.png";
    temp.page = addrow(2);
    temp.page.image = "slide2.png";
}

function nextSlide() {
    MySlides.selectedrow = (MySlides.selectedrow + 1) % MySlides.rowcount();
}
```

| Member | Description |
|--------|-------------|
| `rows` | The pages. Each has `id` and `image` |
| `addrow(id)`, `insertrow(index, id)` | Adds a page and returns it |
| `removerow(index)`, `removerowbyid(id)`, `clearrows()`, `rowcount()` | As in a list |
| `selectedrow`, `getselectedrow()`, `setselectedrow(index)` | The page shown |
| `animationtime` | Seconds a move takes (default 0.5; `0` for none) |
| `onAnimationStart(from, to)`, `onAnimationEnd(index)` | Events: a move started or ended |

Only the slide show has `isendless` (the first page follows the last), `overlayimage` (an image over the pages) and `scrollonvisible` (moves on when it is shown, default true). Only the accordion has `backgroundimage`.

---

## GuiTilesCtrl

Shows a tile map in the GUI.

| Member | Description |
|--------|-------------|
| `loadtilemap(level, datablocks)` | Loads a map with its datablocks and returns it |
| `loadtilemapxml(file)` | Loads a map in XML format and returns it |
| `tilemap` | The map (read only) |
| `cameraposition`, `camerasize`, `camerabounds` | The part of the map that is shown, in tiles. Set them after loading |

---

## Other controls

| Control | Use |
|---------|-----|
| `GuiHtmlCtrl` | Pages written in HTML and CSS, see [GuiHtmlCtrl](gui-html-ctrl.md) |
| `GuiArrayCtrl` | Base of the lists and trees. Events `onSelect(column, row)` and `onOpenMenu(column, row, x, y)` |
| `GuiGameCtrl` | The control that shows the game; its object is [`GameControl`](client-globals-screen-input-gui.md#the-game-view-gamecontrol), `GameControl3D` in 3D. `isrendering = false` leaves only the GUI |
| `GuiPMCtrl` | Shows private messages: `showpm(player)`, `addpm(player)`, `clear()` |
| `GuiPMEditCtrl` | Field to write one: `sendpm(player)`, `sendmasspm(players)`, `clear()` |
| `GuiPMHistoryCtrl` | Shows the history with a player: `showhistory(player)` |

## Finding Controls

```gs2
// By name
temp.ctrl = findObject("ControlName");

// By a name made at runtime
(temp.windowName @ "_Tabs").visible = true;

// The children of a control
for (temp.child : MyWindow.controls)
    temp.child.visible = false;
```

## Dialog Management

```gs2
// Open a window as a dialog over everything else
pushDialog(MyWindow);

// Close the top dialog
popDialog();
```

## Profile Modification

```gs2
// Use own profile to not affect others
profile = "GuiBlueButtonProfile";
useOwnProfile = true;
profile.fontColor = {255, 0, 0};
```

## Practical GUI Composition Patterns

GUI controls can be nested to build a complete screen: use an outer control as a frame, then place text, buttons, scroll areas, and detail panels inside it. Child positions are relative to their parent, so a reusable layout can be composed from smaller controls instead of relying on one large text block.

### Resizable windows and responsive children

Center a window from the available screen dimensions, keep it within the screen, and set a minimum size if users can resize it. Use `horizsizing` and `vertsizing` for children that should stretch or stay attached to an edge. Recalculate content such as table columns from the window's `onResize` event.

```gs2
new GuiBitmapBorderCtrl("RecordsWindow") {
    width = min(900, screenwidth - 24);
    height = min(620, screenheight - 24);
    x = (screenwidth - width) / 2;
    y = (screenheight - height) / 2;
    canresize = true;
    minextent = "640 420";

    new GuiTextCtrl("RecordsTitle") {
        text = "Records";
        x = 16;
        y = 12;
        width = RecordsWindow.width - 32;
        height = 28;
        horizsizing = "width";
    }

    new GuiScrollCtrl("RecordsScroll") {
        x = 12;
        y = 48;
        width = RecordsWindow.width - 24;
        height = RecordsWindow.height - 60;
        horizsizing = "width";
        vertsizing = "height";
        vscrollbar = "dynamic";
        hscrollbar = "alwaysOff";
    }
}

function RecordsWindow.onResize(width, height) {
    updateRecordsColumnWidths();    // your own function
}
```

### Tables and scrollable cards

Use `GuiTextListCtrl` inside a `GuiScrollCtrl` for compact rows with aligned columns. Set column stops through `columns`, add tab-separated row text, and use `fitparentwidth` when the list should follow the scroll area's width.

For richer rows, create a content `GuiControl` inside a scroll area and add child controls for each record. A row can be a `GuiButtonCtrl` with separate child labels, badges, and background controls. Calculate the content height as rows are added so the vertical scrollbar reflects the full list. Clear or destroy the old content before rebuilding it for a new result set.

### Tabs and selected views

Tabs can be made from ordinary buttons plus a small filled `GuiControl` used as an underline or marker. When a tab is selected, update its visual state and switch the corresponding content areas with `visible`:

```gs2
function showRecordsView(viewName) {
    RecentScroll.visible = (viewName == "recent");
    RankingScroll.visible = (viewName == "ranking");
    RecentTab.profile.fontcolor = (viewName == "recent" ? {255, 220, 150, 255} : {210, 210, 210, 255});
    RankingTab.profile.fontcolor = (viewName == "ranking" ? {255, 220, 150, 255} : {210, 210, 210, 255});
}
```

The active state can also move or resize the underline, change a button's fill, or update an adjacent summary label. `GuiPopUpMenuCtrl` can provide a filter, while previous/next buttons and a page label can provide pagination.

### Clickable rows and detail panels

Attach `onAction` to fixed buttons and `onSelect` to list controls. For buttons created dynamically, `catchevent` can route clicks to one handler while each control stores the record ID it represents. The handler can update a separate detail panel without rebuilding the whole window. Keep decorative child labels inactive when the parent row is intended to receive the click.

### Simple shapes, badges, and dividers

An ordinary `GuiControl` with an individual profile can render a solid rectangle. Thin controls work as divider lines, while small filled controls can serve as accent bars or badges. A record badge can change its fill and border colors according to a value such as rank or status. See [GUI Profiles](gui-profiles.md#styling-control-states-and-surfaces) for per-control colors, button states, and opacity.

### Loading, empty, error, and detail states

Reserve a summary or details control for short status messages. A list can show a loading row while data arrives, an empty-state message when there are no records, and an error message if loading fails. `GuiMLTextCtrl` is useful when the status needs a highlighted heading and quieter supporting text in the same panel.

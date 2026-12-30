# GuiHtmlCtrl: HTML and CSS pages

> Alpaxis addition.

`GuiHtmlCtrl` is a client-side GUI control that draws a page of HTML and CSS. Use it for interfaces written as markup and style sheets: inventories, shops, dialogs, panels. It is our own control, listed with the [client objects](client-objects.md#alpaxis-additions). It needs no browser and no extra files. The page is drawn with the client's own renderer, so it looks the same on Windows, Linux, Android and the web; only [web pages and videos](#web-pages-and-videos) (`iframe` and `video`) are shown by the system's own web engine.

The page is laid out in the control's area, and laid out again when the control is resized. There is no JavaScript: scripts change the page through the control's functions and get its clicks as events.

The control has no look of its own: only the page's elements are drawn, so a page can be a floating HUD rather than a box. Elements may stick out past the control's edges and still take clicks. The empty parts of the page let the mouse through to the game, so a control as large as the screen with absolutely positioned elements works as an overlay.

## Contents

- [Example](#example)
- [Properties](#properties): [html](#html), [css](#css)
- [Functions](#functions): [loadhtml](#loadhtmlfile), [loadcss](#loadcssfile), [clearcss](#clearcss), [setvar](#setvarname-value), [setdata](#setdataname-object), [bind](#bindobject), [clearvars](#clearvars), [settext](#settextid-text), [gettext](#gettextid), [sethtml](#sethtmlid-html), [setattr](#setattrid-name-value), [getattr](#getattrid-name), [addclass](#addclassid-class), [removeclass](#removeclassid-class), [toggleclass](#toggleclassid-class), [hasclass](#hasclassid-class), [setstyle](#setstyleid-property-value), [elementat](#elementatx-y)
- [Events](#events): [onHtmlClick](#onhtmlclickid-x-y), [onHtmlMouseOver](#onhtmlmouseoverid), [onHtmlItemClick](#onhtmlitemclicklist-index-x-y), [onHtmlItemOver](#onhtmlitemoverlist-index-x-y), [onHtmlItemRightClick](#onhtmlitemrightclicklist-index-x-y), [onHtmlItemDrop](#onhtmlitemdroplist-from-tolist-to), [onHtmlRightClick](#onhtmlrightclickid-x-y), [onHtmlInput](#onhtmlinputid-text), [onHtmlSubmit](#onhtmlsubmitid-text), [onHtmlPopupClosed](#onhtmlpopupclosed), [onHtmlTransitionEnd](#onhtmltransitionendid-property), [onHtmlAnimationEnd](#onhtmlanimationendid-name), [onHtmlLoaded](#onhtmlloadedfile)
- [Files from the server](#files-from-the-server)
- [Templates](#templates)
- [Animation](#animation)
- [3D transforms](#3d-transforms)
- [Moving and resizing the control](#moving-and-resizing-the-control)
- [Shaders](#shaders)
- [Web pages and videos](#web-pages-and-videos)
- [HTML](#html-1)
- [CSS](#css-1)
- [Form fields](#form-fields)
- [Images and fonts](#images-and-fonts)

---

## Example

```gs2
//#CLIENTSIDE
function onCreated() {
  new GuiHtmlCtrl("Shop") {
    x = 40; y = 40; width = 420; height = 220;
  }
  Shop.css = ".box{height:100%;box-sizing:border-box;padding:10px;background:#f3efe6;border:2px solid #222;border-radius:10px}"
    @ ".items{display:flex;flex-wrap:wrap;gap:6px}"
    @ ".item{width:40px;height:40px;background:#6b6f75;border:2px solid #222;border-radius:5px;cursor:pointer}"
    @ ".item:hover{border-color:#f5a623}.item.on{background:#c9a046}";
  Shop.html = "<div class='box'><b id='title'>Shop</b><div class='items'>"
    @ "<div class='item' id='sword'><img src='sword1.png'></div>"
    @ "<div class='item' id='shield'><img src='shield1.png'></div>"
    @ "</div></div>";
  GameControl.addcontrol(Shop);
}

function Shop.onHtmlClick(id, x, y) {
  if (id == "sword" || id == "shield") {
    Shop.toggleclass(id, "on");
    Shop.settext("title", "Picked: " @ id);
  }
}
```

## Properties

### html

The page's HTML. Setting it reads the page again, and its `<style>` elements become part of the style sheet. Reading it gives the text as it was set.

### css

A style sheet applied after the `<style>` elements of `html`. Setting it styles the page again.

## Functions

`loadhtml`, `loadcss`, `clearcss` and the template functions work on the whole page. Every other function finds its element by its `id` attribute. An id that is not on the page does nothing (or gives an empty result).

### loadhtml(file)

Loads the page from a file of the server in place of the `html` property. An empty name goes back to the `html` property. See [Files from the server](#files-from-the-server).

### loadcss(file)

Adds a style sheet file of the server. It applies after the page's own style sheets and before the `css` property; adding the same file twice does nothing.

### clearcss()

Removes every style sheet file `loadcss` added.

### setvar(name, value)

Sets the [template](#templates) variable `name` to a text or number and fills the page again.

### setdata(name, object)

Sets the template variable `name` to an object or array: its members and array elements, following references, so an array of objects stays one. The page is filled again.

### bind(object)

Makes every member of the object a template variable of its name, as `setdata` would, and fills the page again.

### clearvars()

Removes every template variable and fills the page again.

### settext(id, text)

Replaces everything in the element with plain text.

### gettext(id)

The text of the element and of everything in it.

### sethtml(id, html)

Replaces everything in the element with HTML. A `<style>` element in it is added to the style sheet.

### setattr(id, name, value)

Sets an attribute, such as `src`, `class` or `style`. An empty value removes it.

### getattr(id, name)

An attribute's value, or empty.

### addclass(id, class)

Adds a class to the element.

### removeclass(id, class)

Removes a class from the element.

### toggleclass(id, class)

Adds the class when the element lacks it, otherwise removes it.

### hasclass(id, class)

Whether the element has the class.

### setstyle(id, property, value)

Sets one CSS property in the element's `style` attribute, for example `setstyle("fill", "width", "74%")`. An empty value removes it.

### embedcommand(id, command)

Sends a command to the `iframe` (a YouTube player) or `video` with the id, which runs it without loading the page again. Returns false when the element shows no page yet.

| Command | |
| --- | --- |
| `mute`, `unmute` | the sound off and on; `unmute` also plays |
| `play`, `pause` | |
| `seek 90` | goes to a place, here 90 seconds from the start (client 7.045 or newer) |
| `sync 90` | plays and stays where a film is that is at 90 seconds now: the player goes there again when it is more than a second off, also after slow loading, and counts from the start again in a film that repeats (client 7.045 or newer). `pause` ends it |
| `sync off` | the player goes its own way again |

With `sync` everybody sees the same moment: the server keeps when the film began and tells each client how far it is, see [Screens in 3D](../3d/map-clientside.md). A command given while the page still loads counts once it is there.

 Use it for buttons of your own when the player's controls are hidden (`data-controls="0"`), instead of changing attributes, which loads the page again.

### embedposition(id), embedlength(id)

Where the player of the `iframe` (YouTube) or `video` with the id is and how long its film is, in seconds; 0 as long as the page has not told it. The page tells it twice a second (client 7.045 or newer). For a time line of your own, put both in an `<input type="range">` and send `seek` or `sync` when it is dragged:

```gs2
function onTimeout() {
  Player.setattr("line", "max", Player.embedlength("film"));
  Player.setattr("line", "value", Player.embedposition("film"));
  setTimer(0.5);
}
function Player.onHtmlInput(id, value) {
  if (id == "line") Player.embedcommand("film", "seek" SPC value);
}
```

### popup(x, y)

Opens the control as a popup at a point of the screen, such as `mousescreenx, mousescreeny`, kept inside its parent and in front of everything, with the keyboard. From client 7.045 a control that has no parent yet goes into the view of the game that is shown, 2D or 3D; before, it stayed invisible on a 3D map. A click outside it or Escape closes it. For a menu that may reach past its window, put the control in a [popup window](gui-controls.md#popup-windows).

An element of a popup with `data-submenu="Name"` opens the GuiHtmlCtrl called `Name` as a submenu beside it when the mouse or the arrow keys reach it (on the left when there is no room on the right), and closes it when they move to another element. A click outside every menu closes them all; a click on the menu that opened a submenu closes only the submenu. `closepopup()` on a menu also closes its submenus. Any control's `onRightMouseDown` can open one, which makes HTML context menus:

```
function onCreated() { catchevent(Inventory, "onRightMouseDown", "onMenu"); }
function onMenu(obj) {
  Menu.html = "<div class='menu'><div class='act' id='use'>Use</div><div class='act' id='drop'>Drop</div></div>";
  Menu.popup(mousescreenx, mousescreeny);
}
function Menu.onHtmlClick(id) { if (id != "") { echo(id); Menu.closepopup(); } }
```

```
<div class='act' data-submenu='SendMenu'>Send to</div>
```

### closepopup()

Closes the popup and raises `onHtmlPopupClosed`.

### focus(id)

Gives the keyboard to the `input` or `textarea` with the id, with the caret at the end.

### scrollto(id)

Scrolls the nearest scrollable element around the element with the id until the element is in sight, smoothly.

### getscroll(id), setscroll(id, y)

How far the scrollable element with the id is scrolled, in pixels; `setscroll` moves it at once.

### elementat(x, y)

The id of the element at a point of the control (control coordinates). When the topmost element there has no id, the id of the nearest element around it that has one.

## Events

### onHtmlClick(id, x, y)

A mouse button was pressed and released on the same element. `id` is the id of that element or of the nearest element around it that has one (empty when none has). `x` and `y` are the point in the control.

### onHtmlMouseOver(id)

The mouse moved onto another element. `id` follows the same rule as in `onHtmlClick` and is empty when the mouse leaves every element with an id.

### onHtmlItemClick(list, index, x, y)

An element made by `data-each`, or something inside it, was clicked. `list` is the `data-each` path and `index` the entry's number, so `this.(@list)[index]` is the clicked entry. It comes after `onHtmlClick`.

### onHtmlItemOver(list, index, x, y)

The mouse moved over a `data-each` entry; it is raised on every move, with the point in the control, so a tooltip can follow the mouse. It is raised once with `index` -1 when the mouse leaves every entry; `list` is then the path of the entry it left.

### onHtmlItemRightClick(list, index, x, y)

The right button went down on a `data-each` entry. It comes after `onHtmlRightClick`.

### onHtmlItemDrop(list, from, tolist, to)

An entry with `draggable="true"` was dragged and let go. A faded copy follows the mouse while it is dragged. `to` is the entry it was let go on, -1 for none; the script moves the data and sets it again.

### onHtmlRightClick(id, x, y)

The right button went down on the page. `id` follows the same rule as in `onHtmlClick`.

### onHtmlInput(id, text)

The text of an `input` or `textarea` changed while it was typed in, or another field was changed by the player: `text` is then 1 or 0 for a checkbox, the chosen radio button's or option's `value`, or a slider's number.

### onHtmlSubmit(id, text)

Enter was pressed in an `input`, or Ctrl+Enter in a `textarea`.

### onHtmlPopupClosed()

A control opened with [popup](#popupx-y) was closed by a click outside it, Escape or `closepopup()`.

### onHtmlTransitionEnd(id, property)

A transition reached its end. `id` follows the same rule as in `onHtmlClick`; `property` is the longhand that moved, such as `opacity` or `margin-left`.

### onHtmlAnimationEnd(id, name)

An animation played all its iterations. `name` is its `@keyframes` name in lower case. An `infinite` animation never ends.

### onHtmlLoaded(file)

The page and every file it uses are in. `file` is the `loadhtml` file, empty when the page is the `html` property. It is raised again each time a file changes and the page is read again.

### order, bringtofront(), pushtoback()

In a layer of the level, `order` says where the control is drawn among the scene passes ([Shaders](client-shaders.md)), [particle systems](particle-system.md) and other HTML controls of the layer, the lowest first; with the same `order`, passes come first, then systems, then controls. A control with an `order` below the lighting pass's is lit by it. `bringtofront()` and `pushtoback()` set it to draw the control over, or under, everything of the layer; in the GUI they move the control among its siblings as they do for any control. Only what the game draws is ordered: a web page or video (`iframe`, `video`) is a window of the platform's web engine and stays over the whole game.

### glow

In a layer of the level, how much the pages and videos the game draws (`data-ingame="1"`) shine through the lighting, from 0 to 1, like a backlit screen. The pictures are drawn again just after the control's `order` (one higher), so with the control under the lighting pass they show lit by the level plus that much of their own light.

### layer, levelx, levely

`layer = "world"` draws the control in the level instead of the GUI, with its top left corner at the level tile `levelx`, `levely` (counted like `player.x`: on a gmap over the whole map). It moves with the view and lies over the world, under the images of the screen layers; `"overlay"` lies over those, under the GUI. The control keeps its size in pixels whatever the zoom, takes the mouse and raises `onHtmlClick` like any other, and cannot be dragged. Add it to the canvas as usual; an empty `layer` puts it back in the GUI. It belongs to the level (or gmap) the player is in when `layer`, `levelx` or `levely` is set: in any other level it is not drawn, takes no clicks and its pages and videos are closed, and it shows again on return.

```gs2
new GuiHtmlCtrl("Sign") { x = 0; y = 0; width = 170; height = 64; }
Sign.html = "<div class='sign'>Campfire</div>";
Sign.layer = "world";
Sign.levelx = 16.5;
Sign.levely = 15.5;
GameControl.addcontrol(Sign);
```

A web page or video in such a control is still a window of the platform's web engine over the game, so it is not hidden by anything drawn in the level, and follows the control as it moves with the view.

## Files from the server

A page can come from files of the server: `loadhtml` and `loadcss`, `<link rel="stylesheet" href="...">` in the page (with an optional `media` attribute), and `@import "...";` or `@import url(...);` in any style sheet (with an optional media query, up to 8 deep). The server serves them as it serves any other file, so its folder configuration decides where they may be:

```
html    levels/html/*.html
css     levels/css/*.css
```

Files are found by name: the folders of a path are ignored, and of two files with one name the server's index decides which one comes. A file that is not on the client yet is downloaded while the page shows without it; it is drawn again when the file arrives. When a file the page uses changes on the server, every control using it reads it again, so a page or style sheet edited through RC changes in the game at once.

```
FileDemo.loadhtml("shop.html");
FileDemo.loadcss("shop-dark.css");
```

## Templates

A page with placeholders is filled from template variables each time one is set:

| In the page | Becomes |
| --- | --- |
| `{{path}}` in text or an attribute | the value as text; HTML in it stays text |
| `{{{path}}}` in text | the value read as HTML |
| `data-each="path"` | the element once for every entry of the array, none for anything else |
| `data-if="path"`, `data-if="!path"` | the element only when the value is set, or is not set |

A path is a variable's name, then member names or array indexes, each after a dot: `tip.title`, `items.0.icon`. `length` is the count of an array or the length of a text. Inside `data-each`, a path starting with a dot is in the entry (`.title`, `.stats.0.value`, `.` for the entry itself) and `index` is the entry's number from 0. A value is not set when it is missing, empty, `0`, `false` or an empty array. An object or array used as text is empty.

Every element made by `data-each` gets `data-list` (the path) and `data-index` (the entry's number) attributes, which CSS can select and which [onHtmlItemClick](#onhtmlitemclicklist-index-x-y) and [onHtmlItemOver](#onhtmlitemoverlist-index-x-y) report.

Filling the page again keeps the transitions, animations and hover state of every element that stays in its place, so a `setvar` does not restart them. `settext`, `sethtml` and the other id functions change the filled page; the next fill replaces their changes.

```
<div class="slot {{.rarity}}" data-each="items" id="slot{{index}}">{{.title}}<span data-if=".qty">{{.qty}}</span></div>
<div class="tip" data-if="tip" style="left: {{tipx}}px;">{{tip.title}}</div>
```

```
Inv.setdata("items", this.items);
Inv.setdata("tip", this.items[2]);
Inv.setvar("tipx", 120);
Inv.setvar("tip", "");
```

## Animation

Pages move with CSS transitions and `@keyframes` animations, as in a browser. The control redraws on every frame only while something moves; a page at rest costs nothing extra.

```gs2
Menu.css = ".card{padding:10px;background:#20242c;border-radius:8px;transition:transform .2s ease-out, box-shadow .2s}"
  @ ".card:hover{transform:translateY(-3px) scale(1.03);box-shadow:0 6px 14px rgba(0,0,0,.5)}"
  @ "@keyframes pulse{0%,100%{opacity:1}50%{opacity:.4}}"
  @ ".new{animation:pulse 1.2s ease-in-out infinite}"
  @ "@keyframes slidein{from{transform:translateX(-40px);opacity:0}}"
  @ ".panel{animation:slidein .35s ease-out both}";
```

- **Transitions** start when a value changes through `:hover`, `:active`, `addclass`, `removeclass`, `toggleclass`, `setattr` or `setstyle`. They run from the value shown at that moment, so a transition cut short turns back smoothly.
- **Animations** start when an element gets an `animation-name`, and stop when it loses it. A keyframe without a property takes the element's own value. To play an animation again, remove its class, let a frame be drawn, then add the class back; removing and adding it in the same frame leaves the running animation as it is.
- Numbers, lengths, percentages, colours and the functions of `transform`, `filter` and `box-shadow` move smoothly. `none` moves to and from a list of functions. Values that cannot be mixed, such as `display` or `auto`, switch half way.
- Moving `transform`, `opacity`, colours, `filter` or `box-shadow` only redraws the page. Moving sizes, margins or positions lays it out again on every frame.
- A hidden control's page does not move. When the control is shown again, its transitions and animations are where they would have been.

## 3D transforms

From client 7.026. Elements can turn out of the page with the CSS of a browser: `rotateX()`, `rotateY()`, `rotate3d()`, `translateZ()`, `scaleZ()`, `matrix3d()` and `perspective()`. Everything in a turned element (pictures, text, borders, form fields) turns with it, stays sharp, and takes clicks where it is drawn.

- **`perspective: 600px`** on the parent makes its children look nearer or farther. A smaller number is a stronger effect. Without it (or the function `perspective()` in the `transform` itself) a turned element only gets narrower. **`perspective-origin`** is the point the eye is in front of; its y moves the horizon.
- **`transform-style: preserve-3d`** keeps the children in the space of their parent, so that a turned parent turns them as one object, such as a cube or a card with two sides. The children are drawn from the farthest to the nearest.
- **`backface-visibility: hidden`** hides an element, for the mouse too, while its back faces the player.
- `transform-origin` takes a third value, the distance in front of the page.
- `transition` and `@keyframes` move all of them. Use the same functions in the same order on both ends (`rotateX(62deg) translateY(0px)` to `rotateX(75deg) translateY(-200px)`); different lists switch half way.

A map that lies in front of the player, under a sky. Moving `top` or `transform` flies over it:

```gs2
new GuiHtmlCtrl("WorldMap") { x = 0; y = 0; width = screenwidth; height = screenheight; }
WorldMap.css = ".sky{position:relative;height:100%;overflow:hidden;background:linear-gradient(to bottom,#4a90e2,#cfe8ff 40%);perspective:500px;perspective-origin:50% 20%}"
  @ ".map{position:absolute;left:-10%;top:-20%;width:120%;height:140%;transform-origin:50% 100%;transform:rotateX(62deg) translateY(0px);animation:fly 8s ease-in-out both}"
  @ "@keyframes fly{from{transform:rotateX(75deg) translateY(-200px)}}"
  @ ".town{position:absolute;padding:4px 10px;background:#a5563b;color:#fff;border-radius:6px}";
WorldMap.html = "<div class='sky'><div class='map' style='background:url(worldmap.png);background-size:100% 100%'>"
  @ "<div class='town' id='town' style='left:45%;top:60%'>Town</div></div></div>";
GameControl.addcontrol(WorldMap);
```

A card that turns over while the mouse is on it:

```css
.place{width:160px;height:220px;perspective:700px}
.card{position:relative;height:100%;transform-style:preserve-3d;transition:transform .5s}
.place:hover .card{transform:rotateY(180deg)}
.side{position:absolute;left:0;top:0;width:100%;height:100%;backface-visibility:hidden}
.back{transform:rotateY(180deg)}
```

```html
<div class="place"><div class="card"><div class="side">Front</div><div class="side back">Back</div></div></div>
```

- `overflow: hidden`, `opacity` below 1, or a `filter` with `blur()` or `drop-shadow()` on a `preserve-3d` element makes its children flat.
- Planes are ordered by their middle and do not cut through each other.
- `overflow: hidden` cuts to the box around the turned element, and `blur()` is not turned. Put the sky, not the map, in charge of cutting.

## Moving and resizing the control

- An element with the attribute `data-drag` is a handle: pressing on it, or on anything inside it, and dragging moves the whole control. Use it for a title bar: `<div class='title' data-drag>Pack &amp; Gear</div>`.
- Without any `data-drag` element on the page, `canmove = true` on the control lets it be dragged from anywhere.
- A press that moves no more than 3 pixels is still a click (`onHtmlClick`). The control raises `onStartDrag` and `onStopDrag` like other controls, and `clipmove` keeps it inside its parent.
- `canresize = true` lets the control be resized by its edges and corners, as a window can. `resizewidth` and `resizeheight` turn off one direction, and `minextent` is the smallest size.
- An element with the attribute `data-resize` is a resize handle. It names the edges it moves: `left`, `right`, `top`, `bottom`, or two of them for a corner: `<div class='grip' data-resize='right bottom'></div>`.
- With the word `window` the handles act on the `GuiWindowCtrl` the control is in: `data-drag='window'` moves it, `data-resize='window right bottom'` resizes it. The window's own `canmove`, `canresize` and `minextent` apply, and a maximized or external window stays as it is. A window without a skin can have its whole frame drawn in HTML this way.
- The mouse shows the matching arrows over an edge or a resize handle.

## Shaders

`shader` draws the whole page through a [Shader](client-shaders.md), like any GUI control.

## Web pages and videos

`<iframe src="...">` shows a web page and `<video src="...">` plays a video file, both from `http` or `https` addresses:

```gs2
Player.html = "<div class='box' data-drag>Music</div>"
  @ "<iframe src='https://www.youtube.com/watch?v=bD_nlDO09f4' width='480' height='270'></iframe>";
```

- A YouTube watch, `shorts` or `youtu.be` link in an `iframe` plays in YouTube's embedded player.
- A `video` takes the attributes `controls`, `autoplay`, `loop`, `muted` and `playsinline`. The source can also be a `<source src="...">` element inside it.
- The game keeps the keyboard: clicking a page or video does not move the keys to it, so the arrow keys still walk the player. `data-keys="page"` lets that element keep the keyboard instead (a page with a form, or a player whose shortcuts you want). Android's own web view is not changed by this.
- A YouTube link takes options as attributes of the `iframe`:

| Attribute | Effect |
|---|---|
| `data-controls="0"` | Hides the player's controls |
| `data-fs="0"` | Removes the full screen button |
| `data-autoplay="0"` | Does not start playing by itself (it does by default) |
| `data-mute="1"` | Starts muted |
| `data-loop="1"` | Plays again when it ends |
| `data-minimal="1"` | Less YouTube branding and no annotations |
| `data-keys="page"` | Keeps YouTube's keyboard shortcuts on; otherwise they are off |
| `data-cc="1"` | Lets the player show captions; otherwise they are switched off as the player starts, whatever the viewer's YouTube setting |
| `data-ingame="1"` | The game draws the page itself, in its place on the control (on the web only a `video` whose site allows it with `Access-Control-Allow-Origin`; anything else stays over the game there). It is then part of the level: what is drawn over the control covers it, and with `layer` and `order` it takes the level's lighting and lies under rain. It shows as a picture of the page, refreshed many times a second, and takes no mouse; use `embedcommand` to control it |
| `data-interactive="0"` | The page ignores the mouse, so the player's bar, buttons and hover title never show; for a screen that only plays (also works on a `video` and any other `iframe`) |
- The size is the `width` and `height` attributes, or the CSS `width` and `height`; without them it is 300 by 150 pixels.
- The system's own web engine shows them. On Windows that is WebView2, which comes with Windows; on the web it is the browser; on Android it is the system WebView; on Linux it is WebKitGTK, which has to be installed; on macOS it is WebKit, which comes with the system.
- They are drawn over the game in their place on the page, and move with the control. They are not drawn through the control's `shader`, and other controls cannot cover them.
- On a [screen of a 3D map](../3d/map-client-screens.md#videos-and-web-pages) they are part of the map, without `data-ingame`: the game draws them on the screen, they get quieter with the distance, and clicks reach them.
- The page lives only while its control is shown. Hiding or destroying the control, or changing the element's source, ends it; showing it again loads it again from the start.
- Players can turn them off in the options (`$pref::Scripting::webembeds`, on by default; only the login server's scripts can change it). Then an `iframe` or `video` is an empty dark box.

## HTML

- Elements with attributes (quoted, unquoted or bare), comments, the doctype, and `<style>` elements.
- Void elements: `img`, `br`, `hr`, `input`. The end tags of `li`, `dt`, `dd`, `option`, `optgroup`, `tr`, `td`, `th`, `thead`, `tbody` and `tfoot` may be left out.
- Tables: `table`, `caption`, `thead`, `tbody`, `tfoot`, `tr`, `td`, `th`, with `colspan` and `rowspan`.
- Form fields: `input`, `textarea`, `select` and `label` (see [Form fields](#form-fields)).
- Character references: `&amp;`, `&lt;`, `&gt;`, `&quot;`, `&apos;`, `&nbsp;`, `&copy;`, `&times;`, `&middot;`, `&bull;`, `&hellip;`, `&ndash;`, `&mdash;`, and numeric references such as `&#8226;`.
- `<script>` is skipped.
- Runs of white space become one space.
- `b`, `strong` and `h1`–`h4` are bold, `i` and `em` are italic, and `h1`–`h3` are larger.
- `div`, `p`, the headings, lists, `section` and the like are blocks. `img`, `iframe`, `video` and `button` are inline blocks. Everything else is inline.

## CSS

**Selectors**
- Types: `*`, tags, `#id`, `.class`, `[attr]`, `[attr=value]`, `[attr~=value]`, `[attr|=value]`, `[attr^=value]`, `[attr$=value]`, `[attr*=value]`.
- Pseudo-classes: `:hover`, `:active`, `:root`, `:empty`, `:first-child`, `:last-child`, `:only-child`, `:first-of-type`, `:last-of-type`, `:only-of-type`, `:nth-child()`, `:nth-last-child()`, `:nth-of-type()`, `:nth-last-of-type()` (a number, `odd`, `even` or `an+b`), `:not(simple)`, `:focus`, `:focus-within`, `:checked`, `:disabled`, `:enabled`.
- Pseudo-elements: `::before` and `::after`, with `content` made of strings, `attr(name)` and `url(...)`. A click on one counts for its element.
- Combinators: descendant (space), child (`>`), next sibling (`+`) and later sibling (`~`). Selector lists with `,`.

**At-rules**
- `@media` with `all`, `screen`, `only`, `not`, `and` and comma lists, and the features `width`, `height`, `min-width`, `max-width`, `min-height`, `max-height` (also the range form `(width >= 400px)`), `orientation`, `aspect-ratio` (with `min-` and `max-`) and `prefers-reduced-motion: no-preference`. They test the control's size, not the screen's, and are tested again when the control is resized.
- `@keyframes` (see [Animation](#animation)), `@font-face` (see [Images and fonts](#images-and-fonts)), and `@supports`, whose rules always apply. `@import` is described under [Files from the server](#files-from-the-server). Other at-rules are skipped.

**Cascade**
- Specificity, then source order, with `!important` on top. The `style` attribute comes after every rule.
- `inherit` works on `color`, `background-color`, `width`, `height`, `font-family`, `font-weight` and `text-align`.
- Custom properties (`--name: value`) are inherited and read with `var(--name)` or `var(--name, fallback)`, in any value and in keyframes. Set one on `:root` to theme the whole page, or change it with `setstyle(id, "--name", value)`.

**Values**
- **Lengths:** `px`, `%`, `em`, `rem` (`1rem` is 12px), `pt`, `vw`, `vh`, `vmin`, `vmax` (of the control's size), plain numbers, `auto`, and `calc()` with `+`, `-`, `*`, `/` and brackets, such as `calc(100% - 2em)`.
- **Colours:** `#rgb`, `#rgba`, `#rrggbb`, `#rrggbbaa`, `rgb()`, `rgba()`, `hsl()`, `hsla()`, `transparent`, and common colour names.
- **Angles:** `deg`, `rad`, `grad`, `turn`.
- **Times:** `s`, `ms`.

**Properties**

| Group | Properties |
|---|---|
| Box | `display` (`none`, `block`, `inline`, `inline-block`, `flex`, `inline-flex`, `grid`, `inline-grid`, `table`, `table-row`, `table-cell`), `width`, `height`, `min-width`, `min-height`, `max-width`, `max-height`, `box-sizing`, `margin` (with `auto`), `padding`, `overflow`, `overflow-x` and `overflow-y` (`hidden`, `auto`, `scroll`), `visibility`, `opacity` |
| Position | `position` (`static`, `relative`, `absolute`, `sticky`; `fixed` acts as `absolute`), `left`, `top`, `right`, `bottom`, `inset`, `z-index` |
| Flex | `flex-direction` (with `-reverse`), `flex-wrap`, `flex-flow`, `justify-content` (`flex-start`, `flex-end`, `center`, `space-between`, `space-around`, `space-evenly`), `align-items`, `align-self`, `align-content`, `flex`, `flex-grow`, `flex-shrink`, `flex-basis`, `gap`, `row-gap`, `column-gap` |
| Grid | `grid-template-columns`, `grid-template-rows` (lengths, `%`, `fr`, `auto`, `minmax()`, `repeat()` with a number, `auto-fill` or `auto-fit`), `grid-template-areas`, `grid-template`, `grid`, `grid-auto-rows`, `grid-auto-columns`, `grid-auto-flow`, `grid-column`, `grid-row` (line numbers, negative ones from the end, and `span`), `grid-area`, `justify-items`, `justify-self`, `place-items`, `place-self`, `place-content`, and the gaps and alignment of flex |
| Table | `border-collapse`, `border-spacing`, `table-layout: fixed`, `vertical-align` of cells |
| Border | `border` and its side, width, style and colour forms, `border-radius` (one radius per corner), `border-image` (a picture cut in nine, or a gradient; `fill`, `stretch`, `repeat`, `round`) |
| Background | `background`, `background-color`, `background-image` (`url(...)` or a gradient: `linear-gradient()` at any angle or towards a corner, `radial-gradient()`, `conic-gradient()` and their `repeating-` forms), `background-repeat`, `background-size` (`cover`, `contain`, `100% 100%`), `image-rendering: pixelated` (hard pixels when a picture is enlarged) |
| Text | `color`, `font`, `font-size`, `font-family`, `font-weight`, `font-style`, `line-height`, `text-align`, `white-space: nowrap`, `text-overflow: ellipsis` (with `overflow: hidden` and `white-space: nowrap`), `text-transform`, `text-shadow`, `text-decoration` (`underline`, `line-through`, `overline`; `u`, `s` and `del` have them) |
| Transform | `transform` (`translate`, `translateX`, `translateY`, `scale`, `scaleX`, `scaleY`, `rotate`, `skew`, `skewX`, `skewY`, `matrix`, and in 3D `translateZ`, `translate3d`, `scaleZ`, `scale3d`, `rotateX`, `rotateY`, `rotateZ`, `rotate3d`, `matrix3d`, `perspective`), `transform-origin`, the separate `translate`, `rotate` and `scale`, `perspective`, `perspective-origin`, `transform-style`, `backface-visibility` (see [3D transforms](#3d-transforms)) |
| Effects | `box-shadow` (several, with blur, spread and `inset`), `filter` (`brightness()`, `contrast()`, `grayscale()`, `sepia()`, `invert()`, `saturate()`, `hue-rotate()`, `drop-shadow()`, `opacity()` and `blur()`), `backdrop-filter: blur()` (frosted glass: the game behind the box is blurred; animatable) |
| Motion | `transition` and its `-property`, `-duration`, `-timing-function`, `-delay`; `animation` and its `-name`, `-duration`, `-timing-function`, `-delay`, `-iteration-count`, `-direction`, `-fill-mode`, `-play-state`. Easings: `linear`, `ease`, `ease-in`, `ease-out`, `ease-in-out`, `cubic-bezier()`, `steps()`, `step-start`, `step-end` |
| Mouse | `pointer-events: none` lets clicks through an element to what is under it; `cursor` takes the CSS names, such as `pointer`, `text`, `move`, `not-allowed`, `wait`, `crosshair` and the `-resize` ones |

A table header that stays in sight while the list scrolls sideways and down, and names that are cut off with "...":

```css
.list{height:200px;overflow:auto;scrollbar-width:thin}
th{position:sticky;top:0;background:#1d1930}
.name{width:140px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
```

**How some things are drawn**
- A line of 1px always covers one whole pixel, also when its element lies between two.
- A shadow's blur is drawn as a few layers that grow and fade, close to a browser's blur but not the same.
- `overflow: hidden` on a rotated or skewed element cuts its children to the box around the turned element.
- A transformed element takes clicks where it is drawn.
- Margins do not collapse.
- Items in a line of text are centred vertically on the line.

## Form fields

- `<input>` is a one-line text field and `<textarea>` a field of several lines (its text between the tags; `rows`, default 3). Both take `value`, `placeholder`, `maxlength`, `readonly`, `disabled`, `width` and `height`; an input also takes `type="password"`. A click gives it the keyboard and puts the caret there (`:focus` styles it); dragging or Shift+click selects. Keys: the arrows, Home and End (Ctrl for the whole text, or by words with the arrows, Backspace and Delete), Shift with any of them to select, Ctrl+A, Ctrl+C, Ctrl+X and Ctrl+V; Enter submits an input and starts a line in a textarea; Escape or Tab lets go; Ctrl+Z undoes, Ctrl+Y or Ctrl+Shift+Z does it again. `accent-color` sets the selection's colour. The text, caret and selection are kept when the page is filled again.
- `data-syntax="gs2"` on a `<textarea>` makes it a code field: the script in it is coloured, and Tab and Shift+Tab indent the selected lines. `--syntax-string`, `--syntax-number`, `--syntax-name`, `--syntax-keyword` and `--syntax-comment` set the colours.
- `<input type="checkbox">` and `<input type="radio">` are switched by a click on them or on their `<label>` (around the field, or with `for="id"`). Of the radio buttons with the same `name`, one is on. `checked` is the state: `getattr(id, "checked")`, `setattr(id, "checked", 1)`, `:checked`.
- `<input type="range">` is a slider with `min` (0), `max` (100), `step` (1) and `value`; it is dragged, or moved with the arrow keys once clicked.
- `<select>` shows its chosen `<option>` and opens the list on a click; the arrow keys and Enter choose, Escape closes it. An `option` takes `value`, `selected` and `disabled`.
- `getattr(id, "value")` is a field's value. Each change raises [onHtmlInput](#onhtmlinputid-text). `accent-color` sets the colour of ticks, sliders and the chosen entry.

```gs2
Options.html = "<label><input type='checkbox' id='music' checked> Music</label>"
  @ "<input type='range' id='volume' min='0' max='10' value='7'>"
  @ "<select id='size'><option value='s'>Small<option value='l' selected>Large</select>";

function Options.onHtmlInput(id, value) {
  if (id == "volume") echo("Volume " @ value);
}
```

## Images and fonts

- `<img src>` and `background-image: url(...)` take image names, like `showimg`, and are downloaded the same way. An `http://` or `https://` address is downloaded once per connection into the file cache and drawn when it arrives.
- While the control has the keyboard (a popup, or after `makefirstresponder(true)`) and no field has the focus, the arrow keys move the hover to the nearest element in that direction among `data-each` entries, links, buttons and elements with `tabindex` or `cursor: pointer`, scrolling it into sight and raising the same events as the mouse (`onHtmlMouseOver`, `onHtmlItemOver` at the element's middle); Enter clicks it and opens its submenu. A gamepad's directions, A and B act as the arrows, Enter and Escape here (see [Gamepads](gamepads.md#keys)).
- On Android a finger dragged on a scrollable element scrolls it, and a finger held still for half a second raises `onHtmlRightClick` and `onHtmlItemRightClick`, so context menus open with a long press. Works from client 7.029; before that a finger did neither.
- The mouse wheel smoothly scrolls the nearest element under the mouse with `overflow: auto` or `scroll` that has more to show; the scroll is kept when the page is filled again. With Shift held the wheel scrolls sideways. Such an element draws a scrollbar inside its right edge, and one at the bottom, while its children do not fit; the thumb can be dragged and a click on the track jumps there. `scrollbar-color: thumb track` sets its colours and `scrollbar-width` (`thin`, `auto`, `none` or pixels) its width; give the element `padding-right` so the bar does not cover the children.
- An `img` without `width` and `height` attributes takes the picture's own size once it has loaded. Until the picture (or a font) arrives, the page is laid out again on every frame.
- `font-family` takes the first family name of the list. Generic names (`sans-serif`, `serif`, `monospace`) use the control profile's font, which is also the font of the whole page when no family is set.
- `@font-face { font-family: "Pixel"; src: url(pixelfont.ttf); }` lets `font-family: Pixel` use a TrueType file of the server, downloaded like other fonts. Bold and italic look for the usual style files next to it (`pixelfontbd.ttf`, `pixelfonti.ttf`) and use the plain file when there are none.

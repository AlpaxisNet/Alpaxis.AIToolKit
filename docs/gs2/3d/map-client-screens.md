# Screens, videos and cameras in 3D maps (client)

Controls, web pages and videos on parts of a [3D map](../formats/a3d-maps.md), and cameras, mirrors and portals that show the map a second time. All of it is **client side**, for this player only. Client 7.045 or newer. Other client functions: [3D maps in client scripts](map-clientside.md).

- [Screens](#screens): [videos and web pages](#videos-and-web-pages)
- [Cameras](#cameras)

## Screens

`showgui3d` puts any control of the interface (a window with buttons, lists and text fields, a `GuiHtmlCtrl`) on a side of a part, where it works like on the window: computers, shops, control panels, signs, menus in a hand. Only this player sees it. What others should see too goes to the server with `triggerserver` and from there to their clients, whose scripts show it on their own screens.

```gs2
//#CLIENTSIDE
function on3DEnabled() {
  setTimer(1);
}

function onTimeout() {
  temp.part = find3d("computer");
  if (temp.part == null) {
    setTimer(1);
    return;
  }
  new GuiControl("Computer") {
    width = 400;
    height = 240;
    new GuiTextEditCtrl("Computer_Name") {
      x = 20; y = 20; width = 360; height = 28;
    }
    new GuiButtonCtrl("Computer_Send") {
      x = 20; y = 60; width = 120; height = 32;
      text = "Send";
    }
  }
  this.screen = showgui3d(temp.part, Computer, "front");
  this.screen.background = "#101820";
}

function Computer_Send.onAction() {
  triggerserver("gui", this.name, "say", Computer_Name.text);
}
```

- **Sides**: `front` (+Y), `back`, `left` (-X), `right`, `top`, `bottom`, and `slope` of a wedge. Left out, it is the slope of a wedge, the top of a flat part and the front of all others. The picture lies on that side of the box around the part, so on balls and most models it is flat in front of them. One side shows one thing; a second call takes the first one off.
- **Size**: without `width` and `height` the picture has the size of the control. With them it has that many pixels and the control keeps its place in it. The picture is stretched over the side, so give both the same shape.
- **Pointer**: the mouse, a finger, and in the view from the eyes the middle of the view. Left button and wheel go to the screen; the right button still turns the view. A click on a screen does not reach the part.
- **Typing**: after a click in a text field the keys go there and the character stands still, until Escape, a click elsewhere, or when the character goes too far away. On a phone its keyboard opens. Without a text field all keys stay with the game.
- The control is taken off its parent. When the screen ends it is free again, not destroyed.

| Property of a screen | |
| --- | --- |
| `glow` | 1 (usual): shows its colors in the dark too; 0: only the light of the map falls on it, with shadows |
| `opacity` | 0 to 1 |
| `background` | color behind the controls, `#RRGGBBAA`; nothing is there when left out |
| `ontop` | nothing hides it; otherwise things in front of it do |
| `reach` | how far from the character it can be used, 6 meters; 0 makes it a picture only |
| `rate` | pictures a second, 30; from 1 to 60 |
| `soundradius` | how far its [videos and web pages](#videos-and-web-pages) are heard, 20 meters |
| `soundvolume` | how loud they are at the screen, 1; from 0 to 1 |
| `width`, `height` | pixels |
| `side`, `visible`, `active` | the side; whether it is seen; whether it takes the pointer |
| `part`, `gui`, `camera`, `pointed`, `typing`, `exists` | read only |

`destroy()` takes it off. It also ends with its part, its control, and the object whose script made it.

### Videos and web pages

A `video` or `iframe` of a [GuiHtmlCtrl](../reference/gui-html-ctrl.md#web-pages-and-videos), YouTube too, plays on the screen as part of the map: it has the perspective of the screen, things in front hide it, and its sound comes from the screen. Nothing needs to be set for that. A cinema:

```gs2
//#CLIENTSIDE
function on3DEnabled() {
  setTimer(1);
}

function onTimeout() {
  temp.part = find3d("cinema");
  if (temp.part == null) {
    setTimer(1);
    return;
  }
  new GuiHtmlCtrl("Cinema") {
    width = 960;
    height = 540;
    html = "<body style='margin:0'><iframe id='film' src='https://www.youtube.com/watch?v=bD_nlDO09f4' width='960' height='540' data-controls='0' data-interactive='0'></iframe></body>";
  }
  this.screen = showgui3d(temp.part, Cinema, "front");
  this.screen.soundradius = 40;
}

function onClick3d(part, x, y, z) {
  if (part.name == "cinema_button") {
    this.paused = !this.paused;
    Cinema.embedcommand("film", this.paused ? "pause" : "play");
  }
}
```

- **Sound**: full at the screen, quieter with the distance and silent from `soundradius` on, like the [sound of a part](map-parts.md). The effects volume of the player counts too, and `embedcommand` still mutes. A `video` and YouTube take every volume. Other web pages have no volume to set; out of `soundradius` they fall silent only where the system's web engine lets the game mute them. On iOS devices the browser leaves the volume of all videos to the device.
- **How long it plays**: it goes on when the player looks away. From client 7.046 it rests while the player neither sees nor hears it, and goes on where it would have been. After 10 seconds in which the player neither saw nor could hear the screen, the page closes, and starts anew when the player comes back. It closes at once when the screen or the control is hidden or ends.
- **Clicks** reach the page, unless it has `data-interactive="0"`. In the browser client they do not; use `embedcommand` there.
- **Pictures**: up to 30 a second, fewer from far away, and all screens in view share 60. A page of 960 by 540 pixels is enough for most screens.
- **Web**: the browser does not let a game read the picture of an `iframe`, or of a `video` whose site does not allow it (`Access-Control-Allow-Origin`). Those lie over the game in the perspective of the screen instead. They are hidden as a whole while something is in front of a part of them, take no light of the map, and show in no camera. Many browsers start sound only after the player's first click or key.

Each player's page plays for that player alone. To show everyone the same moment, also those who come in the middle of the film, let the server keep the time and the clients follow it with [`embedcommand`](../reference/gui-html-ctrl.md#embedcommandid-command):

```gs2
// Weapon "-Film"
function onActionServerSide(what) {
  if (this.began == 0) this.began = timevar2;
  if (what == "hello") player.triggerclient("gui", this.name, "at", timevar2 - this.began);
}
//#CLIENTSIDE
function onActionClientSide(what, place) {
  if (what == "at") Cinema.embedcommand("film", "sync" SPC place);
}
```

Without `sync` every player has a film of their own.

## Cameras

A camera draws the map a second time, for a security monitor, a map from above, a rear mirror or a scope. `camera.show3d(part, side)` shows it on a part and returns a [screen](#screens), as often as you like. The control `GuiCamera3DCtrl` shows it on the window or on another screen: its property `camera` takes the camera.

```gs2
temp.cam = addcamera3d(0, 0, 60, 0, -90, 50);
new GuiCamera3DCtrl("MiniMap") {
  x = 10; y = 10; width = 200; height = 200;
  camera = temp.cam;
}
addcontrol(MiniMap);
temp.cam.fog = false;

temp.rear = addcamera3d(0, 0, 0);
temp.rear.part = find3d("car");
temp.rear.y = -2.2;
temp.rear.z = 1;
temp.rear.turn = 180;
temp.rear.flipped = true;
temp.rear.show3d(find3d("car_mirror"), "back");
```

| Property of a camera | |
| --- | --- |
| `x y z`, `turn`, `tilt`, `fov` | place, angles and field of view in degrees; `fov` from 1 to 150 |
| `part` | a part it goes with: place and angles are then measured from that part; `null` lets go |
| `view` | `true`: it looks where the player looks, with its own `fov`, for a scope |
| `width`, `height` | pixels of its picture; 0 fits them to what shows it |
| `rate` | pictures a second, 15, and 30 for mirrors and portals; from 1 to 60 |
| `far` | how far it sees, 200 meters; less is cheaper |
| `fog`, `players`, `particles` | what it shows: fog and characters yes, particles no |
| `flipped` | swaps left and right |
| `active` | `false` keeps the last picture |
| `exists` | read only |

`camera.leaveout3d(part, true)` leaves a part out of its picture, `false` takes it in again, up to 500 parts. `destroy()` ends the camera and the screens that show it. Mirrors and portals follow the eye of the player, so their place, angles and `fov` do nothing. A portal is a picture only: let the server move who walks through.

**What it costs.** Each camera picture is a whole drawing of the map, so the client keeps to these limits:
- 32 screens and 8 cameras at a time; `showgui3d`, `show3d` and `addcamera3d` give `null` beyond them.
- Pictures from 16 to 1024 pixels a side.
- At most one camera picture and two pictures of controls for each picture of the game. When more are due, the one that waits longest comes first.
- Only what is in view is drawn again. From 10 meters on (large screens later, cameras: 15) the rate falls with the distance, down to one a second. The screen the pointer is on gets 60.
- Small `far`, `leaveout3d` and a low `rate` help more than fewer pixels.

A camera has the shadows of the player's view, so far away from the player there are none. It has no wet ground (`mirror=`), glow of bright things or things held in the view from the eyes. A screen seen in a camera shows its last picture, and no camera sees its own screen.

Every client draws this the same way. On a graphics card without pictures to draw into, screens and cameras stay empty and all else works. On a screen, `backdrop-filter` and `filter: blur` of a page do nothing. What each system can do with videos and web pages is told [above](#videos-and-web-pages).

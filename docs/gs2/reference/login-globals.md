# Login globals: the standard windows

> Alpaxis addition, client side.

The Login server's weapons stay with the player on every server, and each one has a global name, so any client-side script can call it. A server can turn the menus' keys off or put its own windows in their place.

## Contents

- [Names](#names)
- [Your own window](#your-own-window): [replaceWith](#replacewithweapon), [setKeyEnabled](#setkeyenabledenabled), [setKey](#setkeykeycode)
- [Opening windows](#opening-windows)
- [F8 menu](#f8-menu): [addEntry](#addentryid-title-weapon-icon), [removeEntry](#removeentryid)
- [Shared functions](#shared-functions)

---

## Names

| Name | Window | Standard key | Weapon |
| --- | --- | --- | --- |
| `GlobalLog` | Log | F2 | `-Desktop/Log` |
| `GlobalOptions` | Options | F3 | `-Desktop/Options` |
| `GlobalPosition` | Position | F5 | `-Desktop/Position` |
| `GlobalRC` | Remote Control (staff) | F6 | `-Desktop/RC` |
| `GlobalPlayerlist` | Player list | F7 | `-Desktop/Playerlist` |
| `GlobalServerlist` | F8 menu | F8 | `-Desktop/Serverlist` |
| `GlobalChatBar` | Chat bar | Tab | `-Desktop/ChatBar` |
| `GlobalPM` | Private messages | | `-Desktop/PM` |
| `GlobalProfile` | Player profile | | `-Desktop/Profile` |
| `GlobalChat` | Global chat (accounts only) | | `-Desktop/Chat` |
| `GlobalForums` | Forums | | `-Desktop/Forums` |
| `GlobalInstaller` | Install packages | | `-Desktop/Installer` |

Players choose other keys in the options under Keys.

Phones have none of them, and guests have no `GlobalChat`, so check first:

```gs2
if (GlobalOptions != null)
  GlobalOptions.showOptions();
```

## Your own window

Everything here lasts until the player joins another server; then the standard windows and keys are back. Setting it in `onCreated` of a weapon is safe from client 7.027: before, the reset of the server change could undo it.

### replaceWith(weapon)

Every window in the table has it. Whatever would open the standard window, its key, a button of the F8 menu, the player list or the game itself, calls `onOpen` and the global name in your weapon instead. `replaceWith("")` puts the standard window back.

Your own options and player list:

```gs2
//#CLIENTSIDE
function onCreated() {
  if (GlobalOptions != null)
    GlobalOptions.replaceWith(this.name);
  if (GlobalPlayerlist != null)
    GlobalPlayerlist.replaceWith(this.name);
}

function onOpenGlobalOptions() {
  showMyOptions();
}

function onOpenGlobalPlayerlist() {
  showMyPlayerlist();
}
```

The event comes on every press of the key, so close your window there when it is open. Two events have parameters:

| Event | Parameters |
| --- | --- |
| `onOpenGlobalPM(persons, ismasspm)` | An array of the players to write to; `ismasspm` is true for a message to all |
| `onOpenGlobalProfile(pl)` | The player whose profile to show |

`GlobalServerlist` is never replaced on the Login server. With your own window on F8, give players a way to leave: `serverwarp("Login")`.

### setKeyEnabled(enabled)

The windows with a key have it. `false` turns the key off and closes the window; `true` turns it on again. Buttons that open the window still work.

```gs2
//#CLIENTSIDE
function onCreated() {
  if (GlobalOptions != null)
    GlobalOptions.setKeyEnabled(false);
}
```

The chat bar works the same way. With its key off, Tab no longer opens it, but `GlobalChatBar.toggleChatBar()` still does:

```gs2
//#CLIENTSIDE
function onCreated() {
  if (GlobalChatBar != null)
    GlobalChatBar.setKeyEnabled(false);
}
```

For a chat bar of your own, use [`GlobalChatBar.replaceWith(this.name)`](#replacewithweapon) and `onOpenGlobalChatBar()`.

### setKey(keycode)

A function of the Login server's scripts, not of the client. The windows with a key have it. The window opens with that key until the player joins another server; `setKey(0)` gives the player's own key back. It returns `false`, and changes nothing, for a key that cannot be used: Escape, Enter, Shift, Ctrl, Alt, Delete, the Windows keys, F4, F12, the key of the options for another window, and a key the server already gave to another window.

```gs2
//#CLIENTSIDE
function onCreated() {
  // 74 is J.
  if (GlobalPlayerlist != null)
    GlobalPlayerlist.setKey(74);
}
```

## Opening windows

| Call | Does |
| --- | --- |
| `GlobalLog.onOpenLogWindow()` | Opens or closes the log |
| `GlobalOptions.showOptions()` | Opens the options |
| `GlobalPosition.toggleWindow()` | Opens or closes the position window |
| `GlobalRC.onOpenRC(true)` | Opens the RC; `false` opens or closes it |
| `GlobalPlayerlist.onOpenPlayerlist(true)` | Opens the player list; `false` opens or closes it, like the key |
| `GlobalServerlist.toggleMenu()` | Opens or closes the F8 menu |
| `GlobalChatBar.toggleChatBar()` | Opens or closes the chat bar |
| `GlobalPM.openPMWindow({pl}, false)` | A message to the players in the array; `openPMWindow(null, true)` writes to all |
| `GlobalPM.openHistoryWindow(pl)` | The messages exchanged with a player |
| `pl.showProfile()` | A player's profile |
| `GlobalChat.openChat()` | Opens the global chat |
| `GlobalForums.openForums()` | Opens the forums |
| `GlobalInstaller.showInstaller()` | Opens the update packages |

## F8 menu

### addEntry(id, title, weapon, icon)

Adds a button to the top of the F8 menu, shown while the weapon exists. Pressing it calls `onDesktopEntry(id)` in that weapon. `icon` is a 32x32 picture, or `""` for none. A button with the same id is replaced in its place.

```gs2
//#CLIENTSIDE
function onCreated() {
  if (GlobalServerlist != null)
    GlobalServerlist.addEntry("shop", "Shop", this.name, "myshop_icon.png");
}

function onDesktopEntry(id) {
  if (id == "shop")
    showShop();
}
```

### removeEntry(id)

Removes a button. The standard ones are `news`, `players`, `chat`, `forums`, `rc`, `options`, `log`, `packages`, `website` and `account`. All of them are back on the next server.

## Shared functions

`-Global/Shared` has two names, `shared` and `WorldsF`, so scripts written for either work unchanged. Both names have all of the functions.

| Function | Gives or does |
| --- | --- |
| `hextorgb(hex)` | The colour as `{red, green, blue}`, each from 0 to 1 |
| `rgbtohex(r, g, b)` | The colour as `#RRGGBB` |
| `roundto(value, place)` | The value rounded to a multiple of `place` |
| `tan(angle)` | The tangent |
| `getfontzoom(size)` | The zoom for a font height |
| `getimgcenter(image)` | The middle of a picture as `{x, y}` |
| `encrypt(algorithm, text, key)`, `decrypt(algorithm, text, key)` | Simple text scrambling; `algorithm` is `ENC_SIMPLE` or `ENC_SIMPLE_NOBASE64` |
| `getdisplayname()` | The player's community name, or the account |
| `pmswaiting()` | The players with a message waiting |
| `chat(text)`, `setChat(text)` | Sets the player's chat; `chat` ignores `toall:` and `toguild:` |
| `destroyObject(object)` | Destroys an object if it exists |
| `setconstants_enablefeatures()`, `setconstants_showstats()` | Sets the `EF_` and `STATS_` constants |
| `invokeKey(pressed, keycode)` | Presses or releases a key |
| `getControlBinding(action, slot)`, `setControlBinding(action, slot, keycode)` | The key of a control |
| `windowKey(id)`, `ownWindowKey(id)`, `standardKey(id)` | The key a window opens with now, the one the player chose, and the standard one |
| `setWindowKey(id, keycode)` | Saves the player's own key for a window |
| `isFreeKey(id, keycode)` | Whether a window can have the key |
| `isWindowKey(id, keycode)` | Whether the key opens the window |
| `setFullscreen(on)` | Full screen or a window |
| `getFrameTick()`, `setFrameTick(tick)` | The time between frames |
| `setTextEditText(control, text)` | The text of an edit field |
| `warpLogin()` | Restarts the game at the Login server |
| `getWorldsFunctions()` | The names of the functions |

The `id` of a window is `log`, `options`, `position`, `rc`, `players`, `serverlist` or `chatbar`.

## See also

- [Server-side and client-side](../basics/server-client.md)
- [GUI controls and layout patterns](gui-controls.md)
- [Keyboard and mouse I/O](../basics/io.md)

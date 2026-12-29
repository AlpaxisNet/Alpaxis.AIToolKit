# Names that changed in client 7.022

Client 7.022 (2026-12-22) gave the engine names that said Graal new ones. Some old names may keep working for a while, but all of them are going away, so convert every script now and do not count on an old name. One that is no longer supported fails without an error: `graalversion` reads nothing, `GraalControl` finds no control.

- [If you need time](#if-you-need-time)
- [Convert a server](#convert-a-server)
- [The names](#the-names)
- [What stays](#what-stays)
- [What changed outside scripts](#what-changed-outside-scripts)

## If you need time

From client 7.023 a client script can give the game view its old name again. Other scripts, whether they load before or after it, keep their `GraalControl` handlers:

```gs2
//#CLIENTSIDE
function onCreated() {
  with (GameControl) { makevar("GraalControl") = this; }
}
```

From client 7.024 functions can get their old names back too (see [a second name for a function](../basics/functions.md#a-second-name-for-a-function)):

```gs2
//#CLIENTSIDE
function onCreated() {
  graalcontrolhasfocus() = gamecontrolhasfocus();
  opengraalurl() = opengameurl();
}
```

`graalversion = gameversion;` at the start of a script does the same for the version. Use this only until the server is converted, then remove it.

## Convert a server

Run `/alpaxis-convert-names` in Claude Code (`$alpaxis-convert-names` in Codex) with the Alpaxis Remote Control open and its MCP on. It searches all weapons, classes and NPCs of the connected server, and level and animation files, shows where the old names are, and changes them there after your yes. The Remote Control keeps a backup of every script it overwrites.

Do it when the players have client 7.022 or newer: older clients do not know the new names.

## The names

Upper and lower case do not matter to the engine.

| Old | New |
| --- | --- |
| `graalversion`, `player.graalversion` | `gameversion`, `player.gameversion` |
| `$pref::Graal::*` | `$pref::game::*` |
| `graalcontrolhasfocus(chatbar)` | `gamecontrolhasfocus(chatbar)` |
| `adventure_setgraalcontrolrecreate(b)` | `adventure_setgamecontrolrecreate(b)` |
| `adventure_savegraaloptions()` | `adventure_savegameoptions()` |
| `adventure_installgraal(folder, icon, menu)` | `adventure_installgame(folder, icon, menu)` |
| `opengraalurl(url)` | `opengameurl(url)` |
| `isgraalplugin`, `graalplugincookie` | `isgameplugin`, `gameplugincookie` |
| `isgraal3d` | `isgame3d` |
| `usegraalsockets` | `usegamesockets` |
| `tclient_setgraal2002server()` | `tclient_setgame2002server()` |
| `graalengine`, `GraalEngine` (engine weapon, sender of server texts) | `gameengine`, `GameEngine` |
| `onGraal3DLoginStep` | `onGame3DLoginStep` |
| `GraalControl`, `GraalControl3D` | `GameControl`, `GameControl3D` |
| `GuiGraalCtrl`, `GuiGraal3DCtrl` | `GuiGameCtrl`, `GuiGame3DCtrl` |
| `StartScript_GraalGui`, `StartScript_GraalGui3D` | `StartScript_GameGui`, `StartScript_GameGui3D` |
| `TGraalVar`, `TGraalAni`, `TGraalClientVar` | `TScriptVar`, `TGameAni`, `TGameClientVar` |
| `graal://`, `graal3://` | `alpaxis://` |
| `graaltaskbaricon_head.bmp`, `graaltaskbaricon_message.bmp` | `gametaskbaricon_head.bmp`, `gametaskbaricon_message.bmp` |
| `<graalmsg>`, `</graalmsg>` in private messages | `<gamemsg>`, `</gamemsg>` |
| `graalicon.png`, `graalicon_big.png` (every player gets the new ones from the Login server) | `alpaxisicon.png`, `alpaxisicon_big.png` |
| `graal_installfiles.txt` | `alpaxis_installfiles.txt` |

Every Alpaxis client logs in with `APX`, a platform letter (`W` Windows, `L` Linux, `M` Mac, `A` Android) and the four digits of its build, such as `APXW7022`. The line `APX` in `config/allowedversions.txt` allows them all.

The version number itself changed too: `player.graalversion` was `6.113`, `player.gameversion` is the build, such as `7.022`. Check comparisons.

## What stays

- Names of the script itself: `GraalShop_Frame`, `initGraalControlSize`, `this.graalversion`, `clientr.graalversion`.
- Texts, account names, guilds, level names and web addresses, such as `"Graal Police"` or `graal4970183`. Changing those could break a comparison with saved data.
- The level ending `.graal` and the map property `graal.heights`: the engine still uses them.
- File names. If the server has its own `graalicon` or tray pictures, rename the files.

## What changed outside scripts

| Old | New |
| --- | --- |
| Web requests with `User-Agent: Graal/<version>` | `User-Agent: Alpaxis/<version>`; change web pages that check it |
| Window title and class "Graal Window" | "Alpaxis Window" |
| Screenshots and videos `graal_<time>` | `alpaxis_<time>` |

Options that players saved under `$pref::Graal::` are not carried over: they start at their defaults once.

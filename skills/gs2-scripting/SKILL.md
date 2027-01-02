---
name: gs2-scripting
description: >-
  ONLY for Alpaxis projects. Load this skill BEFORE you write or answer anything in GS2, also for a few lines: GS2 from memory is usually wrong. If a request (weapon, NPC, timer) does not name its language, look at the project first; never assume GS2. Write, review and debug GS2, the scripting language of Alpaxis servers: weapons, classes, NPCs, level scripts, GUIs, client/server triggers, databases, timers. In an Alpaxis project, use it for every script task, also small ones, and for onCreated, triggerserver, triggerclient, clientr, findplayer, GuiControl, //#CLIENTSIDE and RC or NC script errors. Do NOT use it for any other language, engine or game (JavaScript, Godot, Unity, Roblox, web and so on), even when the words are similar (weapon, NPC, timer, trigger).
---

# GS2 scripting

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

## First: is this an Alpaxis project?

Look for `alpaxiskit.json` in the project folder and the folders above it.

- It is there: go on. With `"alpaxis": false` in it, stop and work without this kit.
- It is not there, and the user has called the project Alpaxis or asked for this in so many words: run `python "<kit>/tools/init_kit.py"` in the main folder of the project, which writes the file, and go on.
- It is not there and nobody said so: ask the user once, before you write anything, if this is an Alpaxis project. A `//#CLIENTSIDE` line in a script is a hint, not an answer. If yes, run the same command and go on. If no, stop and work without this kit; add `--not-alpaxis` to the command when the user does not want the question again.

GS2 looks like JavaScript or C, and that is the trap: names that seem obvious may not exist, and a wrong call often fails without a message. Look functions up instead of trusting memory.

## Before writing

1. Decide the side of each part. Server side is the default; code after `//#CLIENTSIDE` runs on the player's computer. Anything that gives items, money, damage or rights is decided on the server, because players can change the client. See `docs/gs2/basics/server-client.md`.
2. Read the project's own rules (`AGENTS.md`, `CLAUDE.md`) and the scripts that the change touches. Search for who else uses a function or flag before you change it.
3. Look up every function you are not sure of:

| Need | Read |
| --- | --- |
| Is there a function for this, and its parameters | search `docs/gs2/reference/definitions.json` |
| Server functions and events | `docs/gs2/reference/server-globals.md` |
| Players, NPCs, levels as objects | `docs/gs2/reference/server-objects.md` |
| Client functions, input, screen | `docs/gs2/reference/client-globals.md` |
| Windows and controls | `docs/gs2/reference/gui-controls.md`, `gui-profiles.md`, `gui-html-ctrl.md` |
| `.apx` levels in scripts: spots, areas, markers, zones, marks, music, light, weather | `docs/gs2/reference/level-scripting.md` |
| What a client script may not do: links, files, web requests | `docs/gs2/reference/client-restrictions.md` |
| Texts in several languages, `.po` files | `docs/gs2/reference/translations.md` |
| Lights, shadows on the ground, pixel shaders | `docs/gs2/reference/client-shaders.md` |
| `.apshader` files (GLSL), from client 7.045 | `docs/gs2/formats/apshader-files.md` |
| NPCs that patrol, wander, follow, flee or notice players, from client 7.045 | `docs/gs2/reference/npc-behaviour.md` |
| Cutscenes: camera shots, bars, shaking, from client 7.045 | `docs/gs2/reference/camera-shots.md` |
| Roads, bridges and walls at a height, from client 7.045 | `docs/gs2/reference/roads-and-walls.md` |
| Answers of an AI service: `askai` | `docs/gs2/reference/server-globals-data-network.md`, options in `server-options.md` |
| Particles | `docs/gs2/reference/particle-engine.md` (emitters), `particle-system.md` (`ParticleSystem`) |
| Gamepads | `docs/gs2/reference/gamepads.md` |
| `serveroptions.txt`, folder configuration, folder rights | `docs/gs2/reference/server-options.md`, `server-files.md` |
| RC commands, chat commands of players | `docs/gs2/reference/rc-commands.md` |
| Regular expressions | `docs/gs2/basics/strings.md` |
| Odd behaviour at run time | `docs/gs2/reference/runtime-semantics.md` |
| The compiler refuses it | `docs/gs2/reference/compiler-reference.md` |
| 3D maps (`.a3d`): parts, players, physics, `find3d`, `addbox3d` | `docs/gs2/3d/maps-in-short.md` first, details in `docs/gs2/3d/map-*.md` |
| Players with a headset: hands, panels, parts to take, from client 7.048 | `docs/gs2/3d/vr-client.md`, `vr-server.md` |
| Tile layers: walls of one layer, walking through one, heights of links, NPCs and areas | `docs/gs2/reference/tile-layers.md` |
| Smooth movement in every picture: `onUpdate(seconds)`, from client 7.048 | `docs/gs2/reference/client-globals-events.md` |
| Fonts of the server | `docs/gs2/reference/fonts.md` |
| Other 3D: scenes, `MissionGroup`, sky and sun objects | `docs/gs2/3d/README.md` |
| Hide or capture the mouse | `docs/gs2/reference/mouse-capture.md` |

These are index pages that link to smaller ones. `AGENTS.md` lists all pages. `definitions.json` is large: search it, do not read it whole. Entries with a `signature` come from the maintained list of the engine: go by their side and parameters. Entries without one only say that a name was seen somewhere; look those up on the server and client pages. An entry (or an item of its `members`) with the class `GS1` is a command, function, event flag or message code of the old language GS1: use it to read or convert GS1 scripts, never in GS2. Where pages disagree, `server-*.md` and `client-*.md` win, because they were checked against the engine.

## Traps on Alpaxis

- `floor`, `ceil`, `round` and their `Math.` versions return 0 without an error. Use `int()`; for the nearest whole number of a positive value, `int(x + 0.5)`.
- Do not name a variable, parameter or loop variable `name`, with any prefix: it is reserved (`docs/gs2/basics/variables.md`).
- `@` joins text; `+` adds numbers.
- `temp.` lives for one call, `this.` belongs to the object, `client.` can be changed by the player and `clientr.` only by the server. Never trust `client.` or the parameters of `onActionServerSide` without a check.
- `join()` works for the side it is written on: a class with a client part needs a `join()` after `//#CLIENTSIDE` too.
- **Who sees it?** `showimg` with index 200 or more, all images of NPCs and all particle emitters exist only on the computer that ran the code. Only weapon images 0 to 199 are copied to other players, and without their emitter. `triggerclient` reaches one player. For an effect that everyone nearby must see, let each client run the code: an animation that the player or NPC plays, or a short-lived NPC from `putnpc2` whose client part draws it.
- `_("text")` translates only on the client. On the server it returns the text, so send the original text and translate it in the client part.
- Since client 7.038 `openurl` and links in texts ask the player first, and only one question is open at a time: open a link from a click, not from a timer.
- 3D maps need client 7.043 and a new GameServer; which name needs which version is in `docs/gs2/3d/README.md`. Ask for the version of the server before you use the newest names. In a client script test `gameversion > 7.0425`, not `>= 7.043`. For what is marked "client 7.045" test `gameversion > 7.0445`, for 7.048 `gameversion > 7.0475`, and give a way without it when players may have an older client.
- `town.apx` and `town.nw` are two levels, so name a level with its ending. An animation needs none: `walk` is `walk.apa`.
- `#rrggbb` as a colour of players and NPCs, and `z2` of links, NPCs and areas, need client 7.048 and the GameServer that belongs to it. Names of colours work everywhere.
- The main folder of a server is `levels/`. A path that starts with `world/` finds nothing any more.
- Values inside a `new Gui...Profile` block must be literals.
- Client 7.022 renamed `graalversion` to `gameversion`, `GraalControl` to `GameControl`, `$pref::Graal::` to `$pref::game::` and more. The old names are being removed and then fail without a message. Never write them; list: `docs/gs2/reference/renamed-names.md`, whole server: skill `alpaxis-convert-names`.
- The only header is `//#CLIENTSIDE`; there is no `//#GS2` line.

## After writing

Read the script once more for these: every function exists with these parameters, all server input is checked, timers stop, `showimg` pictures and controls are removed again. If an RC tool is connected and the user asked for it, check the script there and read the compiler output after saving; without that, say that the script was not compiled.

Never send a script to a live server unless the user asked for it.

Related skills: `alpaxis-levels`, `alpaxis-tilesets`, `alpaxis-animations`, `alpaxis-particles`.

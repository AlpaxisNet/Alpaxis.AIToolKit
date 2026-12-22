---
name: gs2-scripting
description: >-
  Write, review and debug GS2 for Alpaxis servers: weapons, classes, NPCs, level scripts, GUIs, client/server triggers, databases, timers. Use this skill whenever the user works on .gs2 code, mentions onCreated, triggerserver, triggerclient, clientr, findplayer, GuiControl, //#CLIENTSIDE, RC or NC script errors, or asks for a gameplay system on such a server. GS2 looks like JavaScript but behaves differently, so use it even for small scripts.
---

# GS2 scripting

The kit is the folder two levels above this skill's folder (it holds `tools/` and `docs/`). Paths below start there; use the absolute path of the kit when you run a tool from another project.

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
| Odd behaviour at run time | `docs/gs2/reference/runtime-semantics.md` |
| The compiler refuses it | `docs/gs2/reference/compiler-reference.md` |
| 3D | `docs/gs2/3d/README.md` |

These are index pages that link to smaller ones. `AGENTS.md` lists all pages. `definitions.json` is large: search it, do not read it whole. It says that a name exists; its `scope` is often wrong and many parameters are guesses, so take the side and the parameters from the server and client pages. Where pages disagree, `server-*.md` and `client-*.md` win, because they were checked against the engine.

## Traps on Alpaxis

- `floor`, `ceil`, `round` and their `Math.` versions return 0 without an error. Use `int()`; for the nearest whole number of a positive value, `int(x + 0.5)`.
- Do not name a variable, parameter or loop variable `name`, with any prefix: it is reserved (`docs/gs2/basics/variables.md`).
- `@` joins text; `+` adds numbers.
- `temp.` lives for one call, `this.` belongs to the object, `client.` can be changed by the player and `clientr.` only by the server. Never trust `client.` or the parameters of `onActionServerSide` without a check.
- `join()` works for the side it is written on: a class with a client part needs a `join()` after `//#CLIENTSIDE` too.
- **Who sees it?** `showimg` with index 200 or more, all images of NPCs and all particle emitters exist only on the computer that ran the code. Only weapon images 0 to 199 are copied to other players, and without their emitter. `triggerclient` reaches one player. For an effect that everyone nearby must see, let each client run the code: a gani that the player or NPC plays, or a short-lived NPC from `putnpc2` whose client part draws it.
- Values inside a `new Gui...Profile` block must be literals.
- The only header is `//#CLIENTSIDE`; there is no `//#GS2` line.

## After writing

Read the script once more for these: every function exists with these parameters, all server input is checked, timers stop, `showimg` pictures and controls are removed again. If an RC tool is connected and the user asked for it, check the script there and read the compiler output after saving; without that, say that the script was not compiled.

Never send a script to a live server unless the user asked for it.

Related skills: `alpaxis-levels`, `alpaxis-tilesets`, `alpaxis-ganis`, `alpaxis-particles`.

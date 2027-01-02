# GS2 Documentation

This folder contains documentation for the GS2 language and generic Alpaxis engine APIs.

It should stay separate from server-specific documentation. Do not document the systems of a particular server here.

## Sections

- [Basics](basics/) - Core syntax, variables, functions, logic, strings, math, input/output, timers, and client/server basics.
- [Alpaxis 3D development](3d/README.md) - `.a3d` maps and their scripts, [on one page](3d/maps-in-short.md) and in detail; scenes, the object tree, camera, world queries, sky and shaders, editors.
- [Good practice](good-practice.md) - Coding conventions for writing predictable GS2, such as always declaring `temp.` scope.
- [HTTP requests](basics/http-requests.md) - `requestcurl`, `TCURLRequest`, headers, and response handling.
- [GUI controls and layout patterns](reference/gui-controls.md) - Controls, responsive layouts, scrollable tables and cards, tabs, and interactions.
- [GUI profiles and styling](reference/gui-profiles.md) - Per-control profiles, colors, typography, borders, opacity, and visual states.
- [GUI skin image formats](reference/gui-skin-formats.md) - Cell layout of the images used by skinned profiles.
- [Compiler reference](reference/compiler-reference.md) - What the GS2 compiler accepts and rejects: operators and precedence, statements, builtins, errors, limits.
- [Runtime semantics](reference/runtime-semantics.md) - How the server engine really behaves: conversions, scopes and persistence, call lookup, events, timers, errors.
- [Translations](reference/translations.md) - The game in several languages: `.po` files, `_()`, `loadtranslation`, language codes.
- [Server-side globals](reference/server-globals.md) - Every server global function, variable and event with exact parameters and traps.
- [Server-side objects](reference/server-objects.md) - Members of `player`, `this` (NPC), levels, `TScriptVar`, strings and arrays.
- Running a server: [server options](reference/server-options.md), [files, folders and rights](reference/server-files.md), [RC commands, chat commands and staff tools](reference/rc-commands.md), [update packages](reference/update-packages.md).
- [Client-side globals](reference/client-globals.md) - Every client function, variable, event and object member (after `//#CLIENTSIDE`) with exact parameters.
- [Voice chat](reference/voice-chat.md) - Microphone preferences and functions on the client, voice recognition, `player.voicerange`, `savevoice()`, talking events and server options.
- [Discord bots](reference/discord-bots.md) - `TDiscordBot` on the server: slash commands, messages, buttons, forms, polls, roles and moderation, with examples.
- [Kingdoms](reference/kingdoms.md) - Members, ranks, rights, allies and enemies of kingdoms or guilds kept by the server.
- [Tile layers](reference/tile-layers.md) and [Login globals](reference/login-globals.md) - Layers drawn over the players and `player.z2`; replacing the standard windows and adding to the F8 menu.
- [Shaders and lights](reference/client-shaders.md), [ParticleSystem](reference/particle-system.md), [GuiHtmlCtrl](reference/gui-html-ctrl.md) , [Gamepads](reference/gamepads.md) and [Mouse capture](reference/mouse-capture.md) - Alpaxis client additions: pixel shaders and lighting, particles and weather, HTML and CSS pages, gamepad input, a captured mouse.
- [Names that changed in client 7.022](reference/renamed-names.md) - `gameversion`, `GameControl`, `$pref::game::*` and the others.
- [Level scripting](reference/level-scripting.md) - Named spots, areas, zones, marks on the map, music, light and weather of `.apx` levels, points and events of `.apa` animations.
- [Roads and walls](reference/roads-and-walls.md), [NPCs that walk by themselves](reference/npc-behaviour.md) and [Camera shots](reference/camera-shots.md) - From client 7.045: surfaces and walls at a height, patrols and guards in one call, a camera that goes from shot to shot.
- VR from client 7.048: [client](3d/vr-client.md) and [server](3d/vr-server.md) - 3D maps in a headset: head, hands, buttons, panels in the room, parts that players take.
- [Fonts of a server](reference/fonts.md) and [NPC files](formats/npc-files.md) - Own `.ttf` fonts; how the server keeps its NPCs.
- [What client scripts may not do](reference/client-restrictions.md) - Links, files and web requests since client 7.038.
- [Asset file formats](formats/README.md) - `.apx`, `.apa`, `.apm`, `.apt`, `.apu`, `.a3d` and `.apshader`, and the older `.nw` levels and `.gmap` files, with recipes to author them by hand or tool.
- [Reference](reference/) - API references, events, GUI controls and layout patterns, GUI profiles and styling, particle engine, advanced features, and the machine-readable definitions database.

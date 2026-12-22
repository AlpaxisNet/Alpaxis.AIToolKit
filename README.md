# Alpaxis AI ToolKit

An AI kit for Alpaxis servers: the documentation of **GS2**, the scripting language, plus **tools** that build and draw levels, tilesets, ganis and particles without the game, and **skills** that teach an AI assistant to use both.
Everything is plain Markdown and Python, for people as much as for AI tools.

The reference pages describe how Alpaxis actually behaves, not what older tutorials say.
Where a behaviour has not been confirmed, the page says so.

## What is in here

| Folder | What it holds |
| --- | --- |
| [`docs/gs2/basics`](docs/gs2/basics) | The language, step by step: variables, functions, logic, strings, math, timers, input, HTTP requests, server side and client side, the Remote Control. |
| [`docs/gs2/reference`](docs/gs2/reference) | The look-up pages: every server and client function, variable, event and object member with its exact parameters; what the compiler accepts and rejects; how the engine really behaves at runtime; GUI controls and profiles; shaders, lights, particle systems, HTML controls, gamepads and voice chat. |
| [`docs/gs2/3d`](docs/gs2/3d) | Alpaxis 3D development: scenes and assets, the object tree, camera and input, world queries, sky and sun, editors, multiplayer. |
| [`docs/gs2/formats`](docs/gs2/formats) | File formats: `.nw` levels, `.gmap` files and `.gani` animations, with recipes to write them by hand or with a tool. |
| [`tools`](tools) and [`docs/tools`](docs/tools/README.md) | Python tools and their manual: draw, check and build levels, gmaps, tilesets, ganis and particles. |
| [`skills`](skills) | Skills for AI assistants, one for each kind of work. |
| [`docs/gs2/good-practice.md`](docs/gs2/good-practice.md) | Habits that keep GS2 predictable. |
| [`reference/definitions.json`](docs/gs2/reference/definitions.json) | The machine-readable list of functions (name, parameters, return type, scope, description, example), for editors and tools. |

Start at the [overview](docs/gs2/README.md), or at [`AGENTS.md`](AGENTS.md) for the full page index.

## Use it with an AI assistant

In Claude Code, install the kit as a plugin. The skills then start by themselves when a task fits:

```text
/plugin marketplace add AlpaxisNet/Alpaxis.AIToolKit
/plugin install alpaxis-kit@alpaxis
```

| Skill | For |
| --- | --- |
| [`gs2-scripting`](skills/gs2-scripting/SKILL.md) | Writing, reviewing and debugging GS2 |
| [`alpaxis-levels`](skills/alpaxis-levels/SKILL.md) | Levels and gmaps |
| [`alpaxis-tilesets`](skills/alpaxis-tilesets/SKILL.md) | Tilesets of type 0 and 1, with collision |
| [`alpaxis-ganis`](skills/alpaxis-ganis/SKILL.md) | Animations |
| [`alpaxis-particles`](skills/alpaxis-particles/SKILL.md) | Particle effects |

With another assistant, clone the repository and point it at [`AGENTS.md`](AGENTS.md), or at the `SKILL.md` that fits the task.

The tools need Python 3.10 and two packages: `python -m pip install -r tools/requirements.txt`. The [tools page](docs/tools/README.md) has a demo that runs without any game files.

## Who it is for

- **Someone learning GS2.** Read the basics in order, then keep the reference open while you write. Each page has short examples you can paste into a weapon or an NPC.
- **Game and server developers.** Look up the exact parameters of a function, the order events fire in, what a variable scope keeps between calls, or the limits of the compiler before you hit them.
- **Level and graphics creators.** The tools build and preview levels, tilesets, animations and effects; the format pages explain the files.
- **Tool and editor authors.** `definitions.json` and the per-topic pages are a source for autocompletion, hover help and linting.
- **AI assistants.** The pages are small, linked and written in a fixed shape, so a model can be given just the ones that matter for a task. [`AGENTS.md`](AGENTS.md) holds the rules this repository follows.

## A first look

```gs2
// A weapon or NPC script. Server side is the default.
function onCreated() {
  this.greeting = "Welcome";
}

function onPlayerEnters() {
  echo(this.greeting @ ", " @ player.account);
}
```

Scripts that run on the player's computer start with `//#CLIENTSIDE`. The [server and client page](docs/gs2/basics/server-client.md) explains how the two sides talk to each other.

## Notes

- The pages describe the Alpaxis engine and the Alpaxis additions to it. They do not document the systems of any one game server.
- Some behaviour differs between engines. When a page was verified only against Alpaxis, it says so.
- Corrections are welcome. A page that disagrees with the engine is a bug in the page.

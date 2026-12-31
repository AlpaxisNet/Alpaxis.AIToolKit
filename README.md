This is an AI kit for Alpaxis servers: the documentation of **GS2**, the scripting language, plus **tools** that build and draw levels, tilesets, animations and particles without the game, and **skills** that teach an AI assistant to use both.
Everything is plain Markdown and Python, for people as much as for AI tools.

The reference pages describe how Alpaxis actually behaves, not what older tutorials say.
Where a behaviour has not been confirmed, the page says so.

## What is in here

| Folder | What it holds |
| --- | --- |
| [`docs/gs2/basics`](docs/gs2/basics) | The language, step by step: variables, functions, logic, strings, math, timers, input, HTTP requests, server side and client side, the Remote Control. |
| [`docs/gs2/reference`](docs/gs2/reference) | The look-up pages: every server and client function, variable, event and object member with its exact parameters; what the compiler accepts and rejects; how the engine really behaves at runtime; GUI controls and profiles; shaders, lights, particle systems, HTML controls, gamepads and voice chat. |
| [`docs/gs2/3d`](docs/gs2/3d) | Alpaxis 3D: `.a3d` maps with parts, players, land, physics, meshes, client effects, screens and cameras; scenes, the object tree, camera, world queries, sky and sun, editors. |
| [`docs/gs2/formats`](docs/gs2/formats) | File formats: the Alpaxis formats `.apx`, `.apa`, `.apm`, `.apt`, `.apu`, `.a3d` and `.apshader`, and the older ones that the client still reads, with recipes to write them by hand or with a tool. |
| [`tools`](tools) and [`docs/tools`](docs/tools/README.md) | Python tools and their manual: draw, check and build levels, gmaps, tilesets, animations and particles. |
| [`skills`](skills) | Skills for AI assistants, one for each kind of work. |
| [`hooks`](hooks) | What makes Claude Code use the skills in Alpaxis projects, and only there. |
| [`docs/gs2/good-practice.md`](docs/gs2/good-practice.md) | Habits that keep GS2 predictable. |
| [`reference/definitions.json`](docs/gs2/reference/definitions.json) | The machine-readable list of functions (name, class, signature, parameters, return type, scope, description, example, link to the page), for editors and tools. It holds GS2 and, with the class `GS1`, the old language GS1. |

Start at the [overview](docs/gs2/README.md), or at [`AGENTS.md`](AGENTS.md) for the full page index.

## Use it with an AI assistant

Install it once, for all your projects. No project needs a copy of this repository. The skills and tools need Python 3.10 or newer.

### Claude Code

```text
/plugin marketplace add AlpaxisNet/Alpaxis.AIToolKit
/plugin install alpaxis-kit@alpaxis
```

To get new versions by themselves, run `/plugin`, open **Marketplaces**, choose `alpaxis` and turn auto-update on. It is off until you do. New versions are then fetched after a session starts, and used from the next start or after `/reload-plugins`.

By hand: `/plugin`, **Marketplaces**, `alpaxis`, **Update marketplace**.

### Codex

Clone this repository to a folder that stays, and install the skills. They go to `~/.agents/skills`, where Codex looks for them:

```text
git clone https://github.com/AlpaxisNet/Alpaxis.AIToolKit
python Alpaxis.AIToolKit/tools/install_skills.py
```

Start Codex again. For a newer version, run `git pull` and the script once more; `--remove` takes the skills away.

The repository is also a Codex plugin (`codex plugin marketplace add AlpaxisNet/Alpaxis.AIToolKit`, then install it from the plugin list of the app). Use one of the two ways, not both. Codex asks you to trust the start hook of a plugin before it runs. The Codex files follow its documentation; they have not been tried in Codex yet.

### Other assistants

- It reads skill folders (`SKILL.md`): `python tools/install_skills.py --folder <its skills folder>`.
- It only reads `AGENTS.md` or a rules file: point it at the [`AGENTS.md`](AGENTS.md) of this kit, or at the `SKILL.md` that fits the task.

## Only in Alpaxis projects

The kit is only for GS2 and Alpaxis content. A project is Alpaxis when it has an [`alpaxiskit.json`](docs/tools/README.md#settings-alpaxiskitjson):

| The project has | What the assistant does |
| --- | --- |
| `alpaxiskit.json` | Uses the skills for all GS2 and Alpaxis work |
| No such file, but a script with `//#CLIENTSIDE`, `.gs2`, `.gmap`, `.apx`, `.apm`, `.apa`, `.a3d` or other level files, or rules that name Alpaxis or GS2 | Asks you once if it is an Alpaxis project. On a yes it writes the file by itself |
| `alpaxiskit.json` with `"alpaxis": false` | Leaves the kit alone and does not ask |
| None of these | Leaves the kit alone, unless you name Alpaxis or GS2 |

To write the file yourself, run `/alpaxis-ai-kit-init` in Claude Code or `$alpaxis-ai-kit-init` in Codex. It finds the folders with game files and the `addtiledef` calls. It can also add a short rule to the project's `AGENTS.md`; do that for Codex and other assistants, because it makes them load the skills without a start hook.

## Skills

| Skill | For |
| --- | --- |
| [`gs2-scripting`](skills/gs2-scripting/SKILL.md) | Writing, reviewing and debugging GS2 |
| [`alpaxis-levels`](skills/alpaxis-levels/SKILL.md) | Levels and gmaps |
| [`alpaxis-tilesets`](skills/alpaxis-tilesets/SKILL.md) | Tilesets of type 0 and 1, with collision |
| [`alpaxis-animations`](skills/alpaxis-animations/SKILL.md) | Animations |
| [`alpaxis-particles`](skills/alpaxis-particles/SKILL.md) | Particle effects |
| [`alpaxis-ai-kit-init`](skills/alpaxis-ai-kit-init/SKILL.md) | Marking a project as Alpaxis |
| [`alpaxis-convert-names`](skills/alpaxis-convert-names/SKILL.md) | Converting a server to the names of client 7.022 |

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

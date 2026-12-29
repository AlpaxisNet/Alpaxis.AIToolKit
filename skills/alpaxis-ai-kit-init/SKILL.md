---
name: alpaxis-ai-kit-init
description: >-
  Mark a project as an Alpaxis project by writing its alpaxiskit.json, or remember that it is not one. Use it when the user runs /alpaxis-ai-kit-init or $alpaxis-ai-kit-init, asks to set up the Alpaxis kit, or has just answered whether this project is Alpaxis. Do NOT use it in a project that nobody has called Alpaxis.
---

# Set up the kit in a project

`alpaxiskit.json` in the folder of a project does two things: it says that the project is Alpaxis, so the kit's skills are used in it, and it tells the tools where the game files are.

The kit is the folder two levels above this skill's folder. Run its script in the main folder of the user's project:

```text
python "<kit>/tools/init_kit.py"
```

- The user said that the project is **not** Alpaxis and does not want the question again: add `--not-alpaxis`.
- The file exists: the script keeps what is in it and adds only missing words.
- `--agents` also adds a short rule to the project's `AGENTS.md`, so that Codex and other assistants load the skills by themselves. It changes a file that the team shares: offer it, and do it on a yes.
- No Python: write the file yourself with `{ "alpaxis": true }`. The other words are optional.

Then look at the result:

1. `roots` are the folders with levels, animations and images. Remove folders that hold no game files.
2. `tiledefs` come from `addtiledef` calls with plain values in local scripts. When the list is missing, the tools use `pics1.png` of type 0. If the project has another tileset, ask the user for its image, the start of the level names, and the type (0 old, 1 new).
3. Show the user the file in a few words. From now on, load the matching skill of the kit for work on GS2 or Alpaxis content in this project.

All words: `docs/tools/README.md`, "Settings: alpaxiskit.json".

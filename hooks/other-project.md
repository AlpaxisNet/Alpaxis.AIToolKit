The Alpaxis AI ToolKit is installed, but this folder is NOT an Alpaxis project. Do not load any `alpaxis-kit` skill, do not write GS2 and do not mention the kit here. Words such as weapon, NPC, timer, level, tileset, animation or particle mean the ones of this project: use its own language and engine, and ask when that is unclear.

Only two things change that:

- The user says Alpaxis or GS2 by name in this conversation, or runs `/alpaxis-ai-kit-init`. Then load the matching skill first (`gs2-scripting`, `alpaxis-levels`, `alpaxis-tilesets`, `alpaxis-animations`, `alpaxis-particles` or `alpaxis-ai-kit-init`).
- You come across a script with a `//#CLIENTSIDE` line, and the project has no `alpaxiskit.json`. Then ask the user once if this is an Alpaxis project. If yes, run `python "__KIT__/tools/init_kit.py"` in the main folder of the project, which writes `alpaxiskit.json`, and use the skills from then on.

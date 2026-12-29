# Particles

See [the tools overview](README.md) for the installation and `alpaxiskit.json`. The commands below run in `tools/examples`, after `python make_demo.py`; in your own project, write the path of the tool in place of `../`.

## Simulate particles

```powershell
python ../render_particles.py demo_smoke.json
```

Writes a GIF, `sheet.png` with twelve moments and `emitter.gs2`, the same emitter as GS2 code. The [example](../../tools/examples/demo_smoke.json) shows the format: `emitter` and `particles` take the names of the [particle engine](../gs2/reference/particle-engine.md); `local`, `global` and `emit` are lists of modifiers with the same seven values as the functions, and further changes of `addmod` after them. `bursts: [0, 1]` emits at these seconds instead of automatically; the GS2 code does it with `sleep`, so use a timer when the function must go on. `move: [x, y]` moves the emitter, in tiles for each second. Numbers can be written as `"2*pi"`.

Several emitters together: `"emitters": [{...}, {...}]`, each with its own `at`, `index`, `emitter` and `particles`; `title`, `seconds`, `size` and `background` stay outside.

A particle shows one of three things ([text example](../../tools/examples/demo_damage.json), [animation example](../../tools/examples/demo_animation_particles.json)):

- `image`, with `partx`, `party`, `partw` and `parth` for a piece of it. The client ignores the piece when there is one particle type without `uniqueparticle`.
- `ani`, an animation with its parameters (`"walk"` or `"effect,Fire,2"`), with `dir` and `playerlook`. Each particle plays it from its own first frame. With `playerlook = false` it wears the client's plain look (`head26.png`, `body.png` in red and black); in a level NPC the game shows that same look without it. Otherwise the preview images of the animation stand for the look of the owner. What the script inside that animation draws is not shown.
- `text`, with `font`, `style`, `textshadow`, `shadowoffset` and `shadowcolor`. The zoom changes the font size (24 at zoom 1). Fonts come from Windows, then from the game files, and Arial is used when none is found. The thicker letters that the client makes for bold Tempus Sans ITC are not drawn.

**Animation particles need `"warmup"`.** The client only shows an animation in a particle that has died and is used again, so the first ones are invisible, and an effect with one long particle never shows. `"warmup": 8` in the recipe (the most particles alive at once) makes the GS2 code let eight die first, which takes 0.2 seconds. The code contains a `sleep`, so what follows it in the same function waits too.

`mode` is 0 (adds light) when it is not set, as in the game.

Animations are drawn over the other particles of their emitter; in the game their order also depends on the objects around them.

Not simulated: polygon particles, terrain heights and `cliptoscreen`. Such options are refused. Random values differ from the game, so the picture shows the look, not the same particles.

## Read the particles of a script

```powershell
python ../read_particles.py some_effect --params Fire --player
```

Takes an animation by name, or any file with a GS2 script, runs the simple part of the script (values, `if`, `for`, `with`, functions) and simulates the emitters it finds. The result has the same files as the simulator, plus the description as JSON, which can be changed and given to `render_particles.py`.

- `--params` are the parameters of the animation. `--set player.dir=1` gives a value that only the game knows. `--call "onHit(2)"` runs a function, after `onCreated`; weapons usually need this. `findplayer()` is the player at the place of the effect.
- `--player` draws a character for size and position. It is always behind the particles, also with layer 0.
- It starts with `onCreated`, or `onPlayerEnters` when the first makes no emitter. When only the timer makes one, the timer is used.
- The notes tell what is missing and what **does nothing in the client**: properties that do not exist (`emitter.layer`, `emitter.attachtoowner`), unknown modifiers, `multiply` in `range`.
- Not shown: images on the screen layers (4 and higher), polygon particles, movement by a timer, and changes after a `sleep`.
- Scripts with errors are refused with the line in the script, for example a missing `;`.

Scripts from other servers are for looking and learning; their pictures may not exist on yours, and may not be free to use.

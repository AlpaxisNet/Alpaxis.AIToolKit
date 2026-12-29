# Animations

See [the tools overview](README.md) for the installation and `alpaxiskit.json`. The commands below run in `tools/examples`, after `python make_demo.py`; in your own project, write the path of the tool in place of `../`.

## Draw an animation

`render_animation.py` writes every frame of every direction as transparent PNG files. It follows the [format page of `.apa`](../gs2/formats/apa-animations.md) and the code of the client. It also reads files in the older format; with both, the `.apa` counts.

```powershell
python ../render_animation.py walk --info
```

`--info` lists what the animation accepts and the defaults. Then render it:

```powershell
python ../render_animation.py walk --head my_head.png --body my_body.png --attr1 my_hat.png --shield none --sheet --gif
```

| Option | Meaning |
| --- | --- |
| `animation` (one or more) | Name, path, or a pattern such as `"sword*"` |
| `--head`, `--body`, `--sword`, `--shield`, `--horse`, `--sprites`, `--pics` | Image of each part |
| `--attr1` to `--attr255` | Attribute: an image, a sprite number, or a worn animation (`hat.apa,param1,param2`) |
| `--param1` to `--param30` | Parameter: an image or a sprite number |
| `--colors` | `skin,coat,sleeves,shoes,belt` for the classic body images. Leave one empty to keep it |
| `--no-defaults` | Leave out the parts that were not given. Without it they come from the `default` lines of the animation |
| `--dirs down,left` | Only these directions |
| `--own-frames` | Exactly one picture per frame of the animation |
| `--gif`, `--sheet` | Also save an animated GIF per direction, or `sheet.png` with one row per direction |
| `--scale 4`, `--background "#6a8a5a"`, `--no-shadow` | Look of the pictures |
| `--out FOLDER` | Where the folder of the animation goes. Default: `animation_frames` in the current folder |
| `--root FOLDER` | Search this folder first |
| `--max-ticks` | Longest animation in ticks of 50 ms. Default 600 |

The value `none` leaves a part out.

### Result

```text
animation_frames/walk/up/000.png ...      also left, down and right
animation_frames/walk/manifest.json
animation_frames/explosion/000.png ...    an animation with onedirection has no direction folders
```

- All pictures of an animation have the same size and line up, so they can be laid over each other.
- `manifest.json` holds, for each picture, its start and length in milliseconds, the frame it belongs to, and the sounds, hit boxes, points and events of that frame; `origin`, the pixel where the position (0, 0) of the object is; the flags; the images used, with their paths; and the warnings.
- A worn animation or an animated GIF can change between two frames of the animation. There is then one more picture for each change, unless `--own-frames` is used.
- With `smooth`, there is a picture for every step of 50 ms in which something slides. Frames with a `time` that is no multiple of 50 ms are followed exactly, which can give many short steps.
- A new run replaces only the files of the previous one. A folder that the tool did not make is refused.

## Where images come from

Files are found by name in this order: `--root`, the first folder of [alpaxiskit.json](README.md#settings-alpaxiskitjson), the folder tree that holds the animation, then the other folders. An image that is only on the server is not found: download it first. ImageMagick (`magick`) is optional: it reads `.mng` images, first frame only.

## Build an animation

```powershell
python ../build_animation.py --sheet demo_spark.png --cell 32x32 --single --wait 1 --loop
```

- `--sheet`: a column for each frame and a row for each direction (`--rows up,left,down,right`). With `--single` all cells are one direction. Without `--offset X,Y` the frame is centred on the character.
- `--frames FOLDER`: the reverse of the animation renderer. Packs the pictures into one sheet and keeps times, sounds, hit boxes, points, events and position from `manifest.json`. Frames can be edited in between.
- A JSON recipe, which can also draw on top of another animation:

```json
{"title": "slash_test", "base": "walk",
 "sprites": {"glow": {"image": "demo_spark.png", "grid": [32, 32, 4, 1], "color": [1, 0.6, 0.3, 0.6], "mode": 0},
             "tail": {"image": "demo_spark.png", "rect": [96, 0, 32, 32], "rotation": 45}},
 "frames": [{"all": [["glow 0 0", 8, -10]], "down": [["tail", 8, 30, "under"]]},
            {"all": [["glow 1 0", 8, -10]], "sound": "sword.wav", "wait": 2}]}
```

With `base`, the frames of the recipe are drawn on the frames of the base one by one, and they are not repeated: `walk` has 8 frames, so a recipe with 4 leaves the other half without the overlay (the tool says so). A look that a player wears all the time is `ATTR1` to `ATTRn` in the animations; the usual `walk` only draws `ATTR1`, so another attribute needs animations that draw it.

`image` can also be a part (`HEAD`, `BODY`, `ATTR1`, `PARAM1`...). `rotation` is in degrees, clockwise. Other words: `zoom`, `stretchx`, `stretchy`; for the animation `loop`, `continuous`, `single` (one direction), `smooth`, `next` (what plays afterwards), `layer`; for a frame `wait` or `time`, `sound` or `sounds`, and `marks`, a list of `hit`, `point` and `event` lines as they stand in the file. The file is read back as the client reads it before the tool says it is done.

The tool always writes `.apa`. A recipe with only a `title` and a `base` turns an animation of the older format into one; it refuses movies and animations with a script.

A complete recipe: [demo_flash.json](../../tools/examples/demo_flash.json).

## Limits

- **Scripts do not run.** What the `script` of an animation draws (`showimg`...) is missing, and the tool says so. Many effect animations are only a script and have no frames.
- Movies (`movie`) are supported except their `TEXT` actors.
- The tool is more forgiving than the client in one case: it keeps the last frame of an older file with no newline at its end, and warns.

These rules were read in the client's code:

- `mode` 0, the default, only adds light when the alpha of `color` is between 0 and 1; with alpha 1 the sprite is normal. Mode 1 is normal, mode 2 darkens (`background * (1 - colour)`), mode 3 adds its colour and also covers. Modes 0, 2 and 3 are only exact with `--background`.
- `rotate` turns clockwise for a positive number, around the centre of the sprite. (The rotation of particles is counterclockwise.)
- A shield that is not 38x20 is drawn larger or smaller in the same proportion, around its centre.

These points are not confirmed in the client:

- An image name without extension is tried with the known extensions.
- A worn animation uses the head, body and attributes of the character that wears it.

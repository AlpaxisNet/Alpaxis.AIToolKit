# Ganis

See [the tools overview](README.md) for the installation and `alpaxiskit.json`. The commands below run in `tools/examples`, after `python make_demo.py`; in your own project, write the path of the tool in place of `../`.

## Draw a gani

`render_gani.py` writes every frame of every direction as transparent PNG files. It follows the [gani format page](../gs2/formats/gani.md) and the code of the client.

```powershell
python ../render_gani.py walk --info
```

`--info` lists what the gani accepts and the defaults. Then render it:

```powershell
python ../render_gani.py walk --head my_head.png --body my_body.png --attr1 my_hat.png --shield none --sheet --gif
```

| Option | Meaning |
| --- | --- |
| `gani` (one or more) | Name, path, or a pattern such as `"sword*"` |
| `--head`, `--body`, `--sword`, `--shield`, `--horse`, `--sprites`, `--pics` | Image of each part |
| `--attr1` to `--attr255` | Attribute: an image, a sprite number, or a worn gani (`hat.gani,param1,param2`) |
| `--param1` to `--param30` | Parameter: an image or a sprite number |
| `--colors` | `skin,coat,sleeves,shoes,belt` for the classic body images. Leave one empty to keep it |
| `--no-defaults` | Leave out the parts that were not given. Without it they come from the `DEFAULT...` lines of the gani |
| `--dirs down,left` | Only these directions |
| `--gani-frames` | Exactly one picture per frame of the gani |
| `--gif`, `--sheet` | Also save an animated GIF per direction, or `sheet.png` with one row per direction |
| `--scale 4`, `--background "#6a8a5a"`, `--no-shadow` | Look of the pictures |
| `--out FOLDER` | Where the folder of the gani goes. Default: `gani_frames` in the current folder |
| `--root FOLDER` | Search this folder first |
| `--max-ticks` | Longest animation in ticks of 50 ms. Default 600 |

The value `none` leaves a part out.

### Result

```text
gani_frames/walk/up/000.png ...      also left, down and right
gani_frames/walk/manifest.json
gani_frames/explosion/000.png ...    a gani with SINGLEDIRECTION has no direction folders
```

- All pictures of a gani have the same size and line up, so they can be laid over each other.
- `manifest.json` holds, for each picture, its time, length, sounds and gani frame; `origin`, the pixel where the position (0, 0) of the object is; the flags; the images used, with their paths; and the warnings.
- A worn gani or an animated GIF can change between two frames of the gani. There is then one more picture for each change, unless `--gani-frames` is used.
- A new run replaces only the files of the previous one. A folder that the tool did not make is refused.

## Where images come from

Files are found by name in this order: `--root`, the first folder of [alpaxiskit.json](README.md#settings-alpaxiskitjson), the folder tree that holds the gani, then the other folders. An image that is only on the server is not found: download it first. ImageMagick (`magick`) is optional: it reads `.mng` images, first frame only.

## Build a gani

```powershell
python ../build_gani.py --sheet demo_spark.png --cell 32x32 --single --wait 1 --loop
```

- `--sheet`: a column for each frame and a row for each direction (`--rows up,left,down,right`). With `--single` all cells are one direction. Without `--offset X,Y` the frame is centred on the character.
- `--frames FOLDER`: the reverse of the gani renderer. Packs the pictures into one sheet and keeps times, sounds and position from `manifest.json`. Frames can be edited in between.
- A JSON recipe, which can also draw on top of another gani:

```json
{"title": "slash_test", "base": "walk",
 "sprites": {"glow": {"image": "demo_spark.png", "grid": [32, 32, 4, 1], "color": [1, 0.6, 0.3, 0.6], "mode": 0},
             "tail": {"image": "demo_spark.png", "rect": [96, 0, 32, 32], "rotation": 45}},
 "frames": [{"all": [["glow 0 0", 8, -10]], "down": [["tail", 8, 30, "under"]]},
            {"all": [["glow 1 0", 8, -10]], "sound": "sword.wav", "wait": 2}]}
```

With `base`, the frames of the recipe are drawn on the frames of the base one by one, and they are not repeated: `walk` has 8 frames, so a recipe with 4 leaves the other half without the overlay (the tool says so). A look that a player wears all the time is `ATTR1` to `ATTRn` in the ganis; the usual `walk` only draws `ATTR1`, so another attribute needs ganis that draw it.

`image` can also be a part (`HEAD`, `BODY`, `ATTR1`, `PARAM1`...). `rotation` is in degrees, clockwise. Other words: `zoom`, `stretchx`, `stretchy`; for the gani `loop`, `continuous`, `single`, `setbackto`, `layer`. The file is read back as the client reads it before the tool says it is done.

A complete recipe: [demo_flash.json](../../tools/examples/demo_flash.json).

## Limits

- **Scripts do not run.** What a `SCRIPT` block draws (`showimg`...) is missing, and the tool says so. Many effect ganis are only a script and have no frames.
- Movies (`MOVIE`) are supported except their `TEXT` actors.
- The tool is more forgiving than the client in one case: it keeps the last frame of a file with no newline at its end, and warns.

These rules were read in the client's code:

- `EFFECTMODE` 0, the default, only adds light when the alpha of `COLOREFFECT` is between 0 and 1; with alpha 1 the sprite is normal. Mode 1 is normal, mode 2 darkens (`background * (1 - colour)`), mode 3 adds its colour and also covers. Modes 0, 2 and 3 are only exact with `--background`.
- `ROTATEEFFECT` turns clockwise for a positive number, around the centre of the sprite. (The rotation of particles is counterclockwise.)
- A shield that is not 38x20 is drawn larger or smaller in the same proportion, around its centre.

These points are not confirmed in the client:

- An image name without extension is tried with the known extensions.
- A worn gani uses the head, body and attributes of the character that wears it.

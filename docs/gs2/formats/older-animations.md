# Older animation files (`.gani`)

New animations are made as [`.apa`](apa-animations.md). This page is for reading and converting files that are still in the older format.

Exact specification of the older animation file format and of how scripts use animations, as the Alpaxis client and the Alpaxis game
server read them. Part of the asset formats set ([Level and gmap formats](README.md) is the overview of that set). The script side
(`setani`, `setcharani`, `showani`, `attr`, `shoot`) is described next to the objects that own those members, in
[Functions reference](../reference/functions-reference.md), [Server objects: player](../reference/server-objects-player.md),
[Server objects: NPC](../reference/server-objects-npc.md) and [Server globals: game](../reference/server-globals-game.md); this page
describes the **file** and what the engines do with it.

How to read this page:

- **verified** statements were tested against the client's real reader.
- The word **unverified** marks what has not been confirmed. Nothing marked unverified was invented to fill a gap.
- The client reader and the server reader are **two different readers** of the same text; where they disagree this page says so
  ([section 11](#11-the-server-side)). The client one decides what is drawn; the server one decides whether the script and the
  `SETBACKTO` reach the clients.

## Contents

1. [What an animation is](#1-what-an-animation-is)
2. [Lexical rules](#2-lexical-rules)
3. [File layout and the reader's states](#3-file-layout-and-the-readers-states)
4. [Keyword reference](#4-keyword-reference)
5. [The `ANI` block in detail](#5-the-ani-block-in-detail)
6. [Coordinates, units, directions, timing](#6-coordinates-units-directions-timing)
7. [Sprites, images and the standard sprite numbers](#7-sprites-images-and-the-standard-sprite-numbers)
8. [Parameters and attributes](#8-parameters-and-attributes)
9. [Playback rules](#9-playback-rules)
10. [Animation scripts](#10-animation-scripts)
11. [The server side](#11-the-server-side)
12. [Movies (`MOVIE` blocks)](#12-movies-movie-blocks)
13. [Using animations from scripts](#13-using-animations-from-scripts)
14. [Complete examples](#14-complete-examples)
15. [Recipe: a new character animation](#15-recipe-a-new-character-animation)
16. [Traps](#16-traps)
17. [Unverified](#17-unverified)

## 1. What an animation is

An animation is a plain text file named `<name>.gani` that describes one animation: a list of **sprites** (rectangles cut from image
files), and a list of **frames** (steps), each placing sprites for each of the four directions, with a delay and optional sounds.
Optionally it carries a **script** (code that runs on the client while the animation plays) and a few flags (`LOOP`,
`CONTINUOUS`, `SINGLEDIRECTION`, `SETBACKTO`).

- An animation is not a picture. The pictures are separate image files that the `SPRITE` lines name.
- The same file is used for a player's walk cycle (`walk.gani`), an NPC's idle (`idle.gani`), an effect shown with `showani`, a
  projectile (`shoot(..., "arrow", ...)`), or an item attached to a character through an attribute.
- The animation's **name** is the file name without `.gani`. The client trims it and makes it lower case before it looks the file up
  (verified). Use lower-case names with no spaces and no folder.
- Encoding: the client reads the bytes as they are; the server decodes the file as UTF-8 (with byte-order-mark detection) to get the
  script text. Keep the file ASCII or UTF-8; the only place this matters is a non-ASCII character inside a `SCRIPT` block or in a
  description.
- Where the file lives: any folder the server's `config/foldersconfig.txt` lists for `file` entries. The default server only lists `.apa`;
  with a line `file anis/*.gani` it also finds `levels/anis/<name>.gani`. The server finds an animation **by file name only** (a folder in the requested name is dropped).
  A file in a folder that `foldersconfig.txt` does not allow is not served.

## 2. Lexical rules

The client's reader scans the bytes of the text. Everything below was checked against it. The rules decide most of the format's traps, so read them once.

### 2.1 Keywords are case-sensitive and sit at the start of the line

- Every keyword is **upper case only** and must start in **column 1** of its line. `loop`, `Loop`, ` LOOP` (with a leading blank) and
  a `LOOP` with a leading tab are **not** `LOOP`: they are ignored as unknown text.
- Exceptions: inside a `MOVIE` block `ACTOR`, `FRAME` and `ACTOREND` may be indented; and the lines of the frames inside `ANI` may start
  with blanks. `MOVIEEND`, `ANIEND`, `SCRIPTEND` must be in column 1.
- Use **blanks (the space character) only**. The scanner accepts a tab after a keyword when it decides which line it is, but the
  readers that split the line afterwards look for a **space** after the keyword (verified): with
  a tab, `SPRITE`, `PLAYSOUND`, the effect lines and `ATTACHSPRITE` read shifted words, and `SETBACKTO\tidle` / `WAIT\t2` read no
  text at all. Treat tabs as forbidden everywhere in an animation.
- Within a line, words are separated by one or more blanks; for the keywords that read words (see 2.3) a **comma** also separates words.

### 2.2 Which lines are recognised (and how a line ends)

A line is recognised by its first word and its shape, in the state the reader is in (section 3.1).

| Keyword | Recognised only if | Notes |
| --- | --- | --- |
| `GANI0001` | the whole line (trailing blanks allowed) | ignored; `GANI0002` or any other text on the line makes it an unknown line, also ignored |
| `SPRITE` | followed by a blank and more text | with fewer than 6 words after the keyword the line does nothing |
| `ATTACHSPRITE`, `ATTACHSPRITE2`, `COLOREFFECT`, `ZOOMEFFECT`, `ROTATEEFFECT`, `STRETCHXEFFECT`, `STRETCHYEFFECT`, `EFFECTMODE`, `FRAMES`, `LAYER` | followed by a blank and more text | `FRAMES` and `LAYER` alone on a line are unknown lines |
| `LOOP`, `CONTINUOUS`, `SINGLEDIRECTION`, `ANTIALIAS`, `ROTATEPROJECTILE`, `SCRIPT`, `ANI`, `MOVIE` | **alone** on the line (trailing blanks allowed) | `LOOP // x` or `LOOP 1` is an unknown line |
| `SETBACKTO` | alone (clears the value) or followed by a blank and text | |
| `SCRIPTEND`, `ANIEND`, `MOVIEEND` | **alone** on the line, in column 1, trailing blanks allowed | `SCRIPTEND // done` is script text; `ANIEND // done` is an `ANI` line |
| `WAIT`, `PLAYSOUND` | only inside `ANI`, followed by a blank and text | `WAIT` alone, `WAIT3`, `wait 2` are `ANI` lines |
| `# text` | outside every block only | a comment line (verified rule 37); the whole line is dropped |

- An **unknown line** (anything else, in the outside state) is ignored without error. This is how `DEFAULTHEAD`, `DEFAULTBODY`,
  `DEFAULTATTRn`, `DEFAULTPARAMn`, `DEFAULTSWORD`, `DEFAULTSHIELD` and every typo are treated by the client: silently ignored.
- Line ends: `\n` ends a line; a `\r` before it is accepted and dropped (CRLF files are fine). A lone `\r` is **not** a line end.
- **The last line of the file must end with a newline.** A last line without `\n` is not recognised as a keyword line: a final
  `ANIEND` without newline is read as an `ANI` line, so the animation never closes and its last frame is **dropped** (verified by
  running the tables on the end-of-text path; not run live). The same holds for a final `LOOP`, `SCRIPTEND`, `MOVIEEND`.
- Only the part of a line the keyword reads counts: for `SPRITE` the 7th word and beyond (the description) are ignored, for
  `ZOOMEFFECT` etc. words beyond the last needed one are ignored, `WAIT 2 x` is `WAIT 2`.
- No comment syntax exists inside `ANI`, `SCRIPT` (script text has its own `//`) or `MOVIE`. A `#` or `//` line inside `ANI` is read
  as a frame line (harmless when its first word is not a sprite number, but see trap 16.7).
- A UTF-8 byte-order mark in front of `GANI0001` only spoils that (ignored) line.

### 2.3 How a keyword's words are split

For `SPRITE`, `ATTACHSPRITE(2)`, `COLOREFFECT`, the effect lines, `EFFECTMODE`, `PLAYSOUND` and the lines inside `ANI`, the client
splits the line into words (verified):

- The keyword itself ends at the first **blank** of the line. Separators between the words are the blank (0x20) and the comma;
  **a tab is not a separator** (it becomes part of a word). Several separators in a row are skipped, and a comma counts like a
  blank, so `1 0 0, 2 4 4` and `1,0,0,2,4,4` are the same.
- A word ends at a separator or at `\r`. At most **150 words** are taken from one line (so at most 50 sprite placements in one
  direction line).
- File names cannot contain a blank or a comma.
- `FRAMES`, `LAYER`, `SETBACKTO`, `WAIT` and `FRAME` (movie) read **the rest of the line** (trimmed at both ends), not words.

### 2.4 How numbers are read

Every number is read by the integer-or-boolean reader (verified):

| Text | Value |
| --- | --- |
| `12`, `-4`, `+3` | the number (leading blanks allowed) |
| `1.9`, `8.5` | `1`, `8` (reading stops at the first character that is not a digit; **no rounding**) |
| `0x1F` | hexadecimal, `31` |
| `true` / `false` | `1` / `0` |
| empty or text that does not start with a number (`abc`, `#`) | **`-1`** |

- A sprite number is read as an unsigned 32-bit number, so a non-number gives a sprite that does not exist (4294967295).
- Coordinates, widths and heights are whole numbers; a decimal point silently truncates.
- `COLOREFFECT`, `ZOOMEFFECT`, `ROTATEEFFECT`, `STRETCHXEFFECT`, `STRETCHYEFFECT` read **decimal numbers** (single precision).
  `PLAYSOUND` coordinates are decimal numbers (double).

## 3. File layout and the reader's states

### 3.1 States

The scanner has five states (verified). A keyword is only recognised in the state that owns it.

| State | Entered by | Left by | Keywords recognised |
| --- | --- | --- | --- |
| Outside | start; `SCRIPTEND`; `ANIEND`; `MOVIEEND` | `SCRIPT`, `ANI`, `MOVIE` | `SPRITE`, `ATTACHSPRITE`, `ATTACHSPRITE2`, `COLOREFFECT`, `ZOOMEFFECT`, `ROTATEEFFECT`, `STRETCHXEFFECT`, `STRETCHYEFFECT`, `EFFECTMODE`, `LOOP`, `CONTINUOUS`, `SINGLEDIRECTION`, `SETBACKTO`, `FRAMES`, `LAYER`, `ANTIALIAS`, `ROTATEPROJECTILE`, `SCRIPT`, `ANI`, `MOVIE`, `GANI0001`, `# comment` |
| Script | `SCRIPT` | `SCRIPTEND` | only `SCRIPTEND`; every other line is script text and is ignored by the client's reader |
| `ANI` | `ANI` | `ANIEND` | `ANIEND`, `WAIT n`, `PLAYSOUND ...`; every other line is a frame line |
| Movie | `MOVIE` | `MOVIEEND` | `MOVIEEND`, `ACTOR`; other lines ignored |
| Actor (in a movie) | `ACTOR kind name` | `ACTOREND` (back to Movie) | `FRAME`, `ACTOREND` |

Consequences (all verified):

- `SINGLEDIRECTION`, `LOOP`, `CONTINUOUS`, `SETBACKTO` and every `SPRITE` line must be **outside** the blocks. Inside `ANI` they are
  frame lines and do nothing. In particular **`SINGLEDIRECTION` must come before `ANI`**.
- `ATTACHSPRITE`, `COLOREFFECT` and the effect lines look the sprites up **when the line is read**: the `SPRITE` lines they name must
  come **before** them, or the line does nothing.
- A block that is never closed swallows the rest of the file in its state: an unclosed `SCRIPT` makes everything after it script text
  (the animation then has no frames); an unclosed `ANI` makes every later keyword a frame line.
- `ANI` and `MOVIE` are two ways to describe frames; a file normally has one of them. `ANI` sets "not a movie", `MOVIE` sets "movie";
  the last one read wins.

### 3.2 Recommended order

```text
GANI0001                      (ignored, but every real file has it)
SPRITE lines
ATTACHSPRITE / COLOREFFECT / ZOOMEFFECT / ... lines (after their SPRITEs)
flag lines: LOOP, CONTINUOUS, SINGLEDIRECTION, SETBACKTO, ANTIALIAS, ...
DEFAULT* lines (tools only)
SCRIPT ... SCRIPTEND          (optional)
ANI ... ANIEND
```

The order of the flag lines among themselves does not matter. The order of `SCRIPT` and `ANI` does not matter. Blank lines
anywhere are ignored.

## 4. Keyword reference

### 4.1 `GANI0001`

`GANI0001` is the first line of every file and is **ignored** by both readers. Keep it: other tools expect it.
A different version number (`GANI0002`) is also just ignored text (verified), so no behaviour depends on it.

### 4.2 `SPRITE`

```text
SPRITE <number> <source> <left> <top> <width> <height> [description...]
```

Defines sprite `<number>`: a rectangle of an image.

| Field | Meaning |
| --- | --- |
| `number` | the sprite's id, used by the frame lines. Any whole number; **0 is special** (section 7.2). Ids need not be consecutive. If two `SPRITE` lines have the same number, the **first** one is used. |
| `source` | where the picture comes from: one of the words in [section 7.1](#71-image-sources) or a file name |
| `left`, `top` | the rectangle's top-left corner **inside the image**, in pixels |
| `width`, `height` | the rectangle's size, in pixels |
| `description` | everything after the 6th word is a free comment; the engine ignores it. Use it to name the sprite (`body walking1 up`) |

- Fewer than 6 words after `SPRITE`: the line does nothing (no error).
- The rectangle is not checked against the image. A rectangle outside the image draws nothing or garbage (unverified which).
- Sprite numbers are scoped to the file: another animation has its own sprites.

### 4.3 `ATTACHSPRITE` and `ATTACHSPRITE2`

```text
ATTACHSPRITE  <host> <attached> <x> <y>
ATTACHSPRITE2 <host> <attached> <x> <y>
```

Whenever sprite `<host>` is drawn, sprite `<attached>` is drawn too, at the host's position plus `(x, y)` pixels. The
attached sprite is a sprite of the same file and may itself have attachments (it is drawn through the same routine, so chains
work).

| Keyword | Draw order |
| --- | --- |
| `ATTACHSPRITE` | **after** (on top of) the host; attachments in line order |
| `ATTACHSPRITE2` | **before** (behind) the host; drawn last-to-first |

Both sprites must already be defined (lines above). Needs 4 words; fewer = no effect. If either sprite does not exist the line
does nothing. Attachments also count in the animation's bounding box.

### 4.4 Per-sprite effect lines

| Line | Effect |
| --- | --- |
| `COLOREFFECT <sprite> <red> <green> <blue> <alpha>` | multiplies the sprite's colour; `1 1 1 1` = unchanged; values below 1 darken/fade (alpha = opacity). Needs 5 words. |
| `ZOOMEFFECT <sprite> <zoom>` | zoom factor around the sprite's centre; default 1 |
| `ROTATEEFFECT <sprite> <radians>` | rotation in **radians** (sprite is rotated about its centre) |
| `STRETCHXEFFECT <sprite> <factor>` | horizontal stretch, default 1 |
| `STRETCHYEFFECT <sprite> <factor>` | vertical stretch, default 1 |
| `EFFECTMODE <sprite> <mode>` | drawing (blend) mode number; 0 and 1 are normal; a mode above 1 counts as a colour effect. The object-level modes are `0` add, `1` transparent, `2` subtract, `3` day/night (see the `mode` member of objects); that these numbers mean the same for a sprite is **unverified** |

All of these apply to **every frame** that uses the sprite (they belong to the sprite, not to a placement). They need the sprite to
exist already. To animate a rotation or a colour over time use a **animation script** (section 10) or several sprites.

### 4.5 Flags

| Keyword | Effect |
| --- | --- |
| `LOOP` | after the last frame, start again at frame 1 (instead of stopping or `SETBACKTO`) |
| `CONTINUOUS` | calling `setani` again with the **same** name does not restart the animation; it continues from the current frame. A different name always restarts |
| `SINGLEDIRECTION` | every frame has **one** direction line instead of four, and that line is used for every direction. Must precede `ANI`. |
| `SETBACKTO <name>` | when a non-looping animation ends, play animation `<name>` (no parameters). `<name>` is written without `.gani`. A bare `SETBACKTO` clears it. The rest of the line, trimmed, is the name (it cannot hold a comment) |
| `FRAMES <n>` | the length of a **movie** in ticks (default 100). Has no effect on an `ANI` animation |
| `LAYER <n>` | draw layer offset used when this animation is played as a **child** of another object (an attribute or parameter animation): the stored offset is `n-1` for `n` below 3, `8` for `3`, `n+6` from 4. A child's final layer is its parent's plus this, capped at 8 if the parent is at 8 or below. Its effect on an animation played directly by a player or NPC is **unverified** |
| `ANTIALIAS` | draw this animation with smooth (filtered) textures |
| `ROTATEPROJECTILE` | when the animation is used as a `shoot` projectile, its angle is set to the shot's angle (the sprites then rotate in flight) |

`LOOP` and `SETBACKTO` together: a looping animation never ends, so `SETBACKTO` never fires. A non-looping animation without
`SETBACKTO` stays on its **last frame** forever.

### 4.6 `DEFAULT*` lines

```text
DEFAULTHEAD  head19.png
DEFAULTBODY  body.png
DEFAULTSWORD sword1.png
DEFAULTSHIELD shield1.png
DEFAULTATTR1 hat0.png          (DEFAULTATTR1 .. DEFAULTATTR30 in files made by the animation editor)
DEFAULTPARAM1 sword1.png       (DEFAULTPARAM1 .. DEFAULTPARAM8)
```

These name the pictures the animation editor shows while you work on the animation (the default look and the default parameter values).
At run time:

- The **client ignores them** (verified: they are unknown lines to the scanner). A running animation never takes its head, body,
  hat or parameters from these lines; they come from the object that plays it (`head`, `body`, `sword`, `shield`, `attr[n]`,
  `setani` parameters).
- The **server's animation parser** stores `DEFAULTPARAM1`..`DEFAULTPARAM8` but nothing reads them.
- The server's **asset scanner** (the RC's `/findmissing`) reads `DEFAULTHEAD`, `DEFAULTBODY`, `DEFAULTSWORD`, `DEFAULTSHIELD` and
  `DEFAULTATTR1` to list the files an animation needs (a head, a body, a sword, a shield, a hat, when the value is a file name with an
  image extension). So write them correctly for the report to be right, but do not rely on them for behaviour.

## 5. The `ANI` block in detail

```text
ANI
<frame 1: direction line 1>      up
<frame 1: direction line 2>      left
<frame 1: direction line 3>      down
<frame 1: direction line 4>      right
[WAIT n]
[PLAYSOUND file [x y]]
(blank line)
<frame 2: ...>
...
ANIEND
```

### 5.1 Direction lines (verified)

A direction line is a list of **placements**, each three words:

```text
<sprite> <x> <y>
```

separated by blanks or commas. The usual style is one comma between placements:

```text
   0  12  34,  200   8  16,  100   8   4
```

= sprite 0 at (12, 34), sprite 200 at (8, 16), sprite 100 at (8, 4); drawn in that order (the first is drawn first, so the last is on top).

The word that names the sprite can be:

| Word | Meaning |
| --- | --- |
| a number `n` | sprite `n` of this file; the placement is dropped when no sprite `n` exists |
| `PARAMk` (k >= 1) | the sprite whose number is the **value of parameter k** of the object playing the animation (section 8). Only used when that parameter holds an ordinary number. |
| `ATTRk` (k >= 1) | the same, with **attribute k** (`attr[k]`) |

Rules:

1. A line is read in groups of **three words**; a trailing incomplete group (one or two words) is ignored.
2. A placement whose sprite number does not exist is **dropped** (the rest of the line is kept).
3. A line with **no valid placement at all is skipped completely, as if it were not there**. It does not count as a direction.
   A blank line is likewise skipped. This is the engine's behaviour (verified). See trap 16.4.
4. A frame is complete after **4** direction lines (**1** with `SINGLEDIRECTION`). The next direction line starts a new frame.
5. Direction order is **up, left, down, right**, i.e. directions `0, 1, 2, 3`.
6. At `ANIEND` a frame with fewer direction lines than needed is **discarded**. A frame still open when the text ends is also
   discarded.
7. At runtime a direction number outside the frame's directions draws nothing.

### 5.2 `WAIT`

```text
WAIT <n>
```

Adds `n` ticks to the delay of the **frame whose lines were just read** (the frame still being collected). A frame lasts
`1 + (sum of its WAIT values)` ticks; **one tick is 0.05 s (20 per second)**. So a frame with no `WAIT` lasts 1 tick = 50 ms,
`WAIT 1` = 100 ms, `WAIT 19` = 1 s. `n` is read by the integer reader (section 2.4: `1.5` is `1`, an empty or non-number text is
`-1`); several `WAIT` lines add up; a negative sum is allowed but a frame always lasts at least 1 tick.

`WAIT` belongs to the frame **above** it. `WAIT` before the first frame's lines (no frame open yet) does nothing.

### 5.3 `PLAYSOUND`

```text
PLAYSOUND <file> [<x> <y>]
```

Plays a sound while the frame above it is shown. With no coordinates the sound is placed at **(1.5, 2.0) tiles** from the object's
position (the default is the middle of a character). With coordinates, both must be present (3 words in total); one coordinate alone
is ignored and the default is used. The coordinates here are **tiles** (not pixels); the sprite coordinates are pixels.

- `<file>` may be `PARAMk` or `ATTRk`: the sound file name is then the text of that parameter / attribute.
- Timing: the sound is attached to the frame's tick counter **at the moment the `PLAYSOUND` line is read**: a `PLAYSOUND` line written
  **before** the frame's `WAIT` lines plays on the frame's first tick; written **after** `WAIT 3` it plays on the 4th tick of
  the frame. If `WAIT` later makes the frame shorter than that tick, the sound never plays.
- Sounds only play while the player (main player) exists.
- The file name is looked up like any game file; give the extension (`.wav`, `.mp3`, `.ogg`, `.mid`).

### 5.4 Reading order summary

For each line inside `ANI`: `ANIEND` closes; `WAIT n` and `PLAYSOUND` act on the open frame; **anything else is a direction line**.

## 6. Coordinates, units, directions, timing

| Thing | Value |
| --- | --- |
| Sprite placement `(x, y)` | **pixels** from the object's position, top-left of the sprite at that point. Negative allowed. Y grows downward. At the normal zoom 1 tile = 16 pixels; the engine converts a placement by multiplying by 1/16 into tiles. |
| `SPRITE` rectangle | pixels, inside the image, from its top-left |
| Direction order | `0` up, `1` left, `2` down, `3` right (the object's `dir`; `showani`'s direction argument is taken `% 4`) |
| Tick | 0.05 s (20 per second). The server's own reader stores the same: 0.05 s plus 0.05 s per `WAIT` unit |
| `WAIT n` | `+n` ticks to the frame |
| `PLAYSOUND` x y | tiles, from the object's position |
| `ROTATEEFFECT` | radians |
| Draw layer 10 and above | screen layers: placements are screen pixels instead of world pixels (unverified: when animations are on those layers) |

- A character's origin is its position; the standard player animations place the body at about `(8, 16)` and the head at about `(8, 4)` and
  the shadow at `(12, 36)` (observed in the starter files). These are conventions of the standard sprite sheets, not engine rules.
- The **bounding box** of an animation (used for visibility and hit tests) is computed once from all placements of all frames and
  directions (zoom and attachments included); an animation without any placement has a 48 x 48 box at the origin.

## 7. Sprites, images and the standard sprite numbers

### 7.1 Image sources

The second word of `SPRITE` picks the picture (verified; **compared exactly, upper case**):

| Word | The image is |
| --- | --- |
| `BODY` | the body image of the object playing the animation (`body`, normally from `bodies/`) |
| `HEAD` | its head image |
| `SHIELD` | its shield image (sprites are scaled in proportion when the image is not 38 x 20) |
| `SWORD` | its sword image |
| `HORSE` | its horse image |
| `SPRITES` | the client's sprite sheet (`sprites.png` by default; a script can change it with `setspritesimage`) |
| `PICS` | the level's current tileset image |
| `PARAMk` | the image named by **parameter k** of the object (only when that parameter's text is an image file name) |
| `ATTRk` | the image named by **attribute k** (`attr[k]`) (only when it is an image file name); if the attribute holds a `name.gani` instead, that animation is drawn at the sprite's position (section 8.4) |
| anything else | a **file name** (`tutorial_arrow.png`), looked up as a game file |

- `body`, `Head`, `SPRITE` etc. in other case are **not** the keywords: they are file names (trap 16.2).
- An image name needs its extension. The client's image extensions are `.dds .gif .mng .png .jp2 .jpg .jpeg .tga .bmp .dib`
  (verified list used to decide whether a parameter text is an image). The server's missing-file scanner only reads a sprite
  image that has an extension and is not one of the words above.
- A sprite whose image is empty (a missing or non-image `PARAMk`/`ATTRk`, an object without that part) draws nothing.
- Two sprites can use different images in the same frame.

### 7.2 What sprite number 0 does

The engine treats number **0** specially (and only 0):

- When an object blinks (hit flashing), every sprite other than 0 is hidden on alternate ticks; sprite 0 (the shadow) stays.
- For an object that is not hosted by another and has no attached owner, sprite 0 is lifted by the terrain height under the object
  so that the shadow stays on the ground.
- A file that defines a sprite 0 sets a flag (`SpriteMissing`) that makes the bounding rectangle of a raised NPC grow down to the
  ground. Its exact intent is **unverified**.

So: put the **shadow as sprite 0**, as the standard animations do. A sprite 0 does not have to have an image.

### 7.3 The standard sprite numbers (a convention)

No range is reserved by the engine. The standard player animations (for example the starter files `walk`, `sword` and `idle`) share a numbering so that the standard images work in every animation. Follow it when you
write a **character** animation:

| Numbers | Source | What |
| --- | --- | --- |
| 0 | `SPRITES` 0 0 24 12 | shadow |
| 10-13 | `SHIELD` | shield up, left, down, right |
| 20-36 | `SWORD` | the sword's positions through a swing (17 rectangles of the sword image; no order by direction) |
| 40-48 | `ATTR1` (48 x 48) | hat: 40-43 up/left/down/right, 44-47 same while pulling, 48 dead |
| 100-103 | `HEAD` (32 x 32) | head up, left, down, right |
| 104-111 | `HEAD` | pulling and pushing heads (104-107 pulling, 108-111 pushing) |
| 112-115, 116 | `HEAD` | hurt heads, dead head |
| 200-203 | `BODY` (32 x 32) | body standing up/left/down/right |
| 204-223 | `BODY` | walking frames 1 to 5, each up/left/down/right |
| 224-239 | `BODY` | sword swing frames 1 to 4 |
| 240-263 | `BODY` | grabbing, pushing, pulling, lifting, hands up |
| 264-285 | `BODY` | carrying frames (hurt poses sit at 277, 279, 281, 283), pulling2, dead |

Sheet layout of the standard images (as the `SPRITE` lines of the standard animations cut them): `BODY` is 4 columns of 32 px
(left to right: up, left, down, right) and one 32 px row per pose; `HEAD` is one 32 px column with one row per pose; `ATTR1` (hat)
is 4 columns of 48 px. These sizes are a property of the standard images. A custom body image must keep that layout to work
with the standard animations; a custom animation may cut it any way it likes.

## 8. Parameters and attributes

### 8.1 Parameters (`setani` extra arguments)

`setani("name", a, b, c)` plays `name` with the **parameters** `a, b, c` (numbered from 1). On the wire and in `ani` the pair
is `name,a,b,c` (comma separated). On the client the list after the first comma is split at commas and each piece trimmed
(verified): empty pieces in the middle count (`x,,z` has an empty parameter 2), an empty piece at the end does not.

- A parameter cannot contain a comma (commas split the list). Server-side `aniparams` and `setani` join the list with commas.
- The client turns each parameter's text into one of: **empty** (number -1), a **number** (text that reads as 0 or more by the
  integer reader of 2.4, so `3abc` is the number 3 and `true` is 1), an **image** (checked only when it is not a number: the text
  ends in one of the image extensions in 7.1), or plain text. Parameters can not hold a child animation (attributes can).
- Using a parameter inside the file:

  | Use | Meaning |
  | --- | --- |
  | `SPRITE <n> PARAMk <l> <t> <w> <h>` | the sprite is cut from the image named by parameter k |
  | `PARAMk <x> <y>` in a frame line | place the sprite **whose number is the numeric value** of parameter k |
  | `PLAYSOUND PARAMk` | play the sound named by parameter k |
  | script: `params[...]` / `#p(...)` | the raw parameter texts (see 10.3) |

- The parameters are read when the animation is set (or set again with different parameters). Changing parameters of a `CONTINUOUS`
  animation updates them without restarting the frames.
- `DEFAULTPARAMk` lines do **not** give a default value at run time (section 4.6). An animation that needs a parameter must handle its
  absence: an unset `PARAMk` sprite draws nothing.

### 8.2 Attributes (`attr[1]..attr[255]`)

Every player and NPC has 255 **attributes**, `attr[1]` to `attr[255]`, strings (a value is cut to 223 characters on the server). They
describe what the object wears or carries and they belong to the **object**, not to the animation. `ATTRk` in an animation is the same as
`PARAMk` but takes the value from `attr[k]`.

- `attr[1]` is the **hat** in the standard animations (sprites 40-48 cut from `ATTR1`). `attr[2]`...`attr[5]` and the rest are free for
  custom items (accessories, auras, pets). The server docs keep the full list of the player's attributes
  ([Server objects: player](../reference/server-objects-player.md)).
- A player's attributes are saved with the account. Of a **database NPC** count only on `attr[1]` to `attr[30]` being saved: set the others again in
  `onCreated`.
- GS1 `#P1` to `#P30` read the **attribute**, not the animation parameter (`#P(n, i)` is attribute `n` of player `i`;
  [Compiler builtins](../reference/compiler-builtins.md)). The animation parameters are `#p(i)`.

### 8.3 What a numeric parameter / attribute does as `PARAMk`/`ATTRk` in frame lines

`PARAM3 8 16` draws, at (8, 16), the sprite whose **number equals parameter 3's value**. A parameter that is not a number (an
image name, empty) draws nothing as a frame entry. This allows one animation to show many things:

```text
DEFAULTPARAM1 20         (editor only)
ANI
   0  12  34,  PARAM1   8  16
ANIEND
```

`setani("pick", 21)` shows sprite 21, `setani("pick", 22)` sprite 22.

### 8.4 An animation drawn through an attribute

If `attr[k]` holds `name.gani` (optionally `name.gani,p1,p2`), the object plays that animation as a **child** and any sprite with source
`ATTRk` is replaced by drawing that child at the sprite's position (with the host's height and direction). The child may not be
the same animation as the host. The child's `LAYER` offsets its draw order. This is how an item or a mount that has its own animation is
worn (verified).

## 9. Playback rules

### 9.1 The frame clock

Each tick (0.05 s) the object's animation steps once (verified, `TGaniObject.StepAnimation`):

1. If the animation was set with a frame in brackets (`setani("walk[3]")`), or is `def`, **it does not advance**; it shows that frame.
2. The frame counter `tick` is increased; sounds whose recorded tick equals the new value play.
3. When `tick >= frame delay` (delay = 1 + `WAIT` sum) the next frame is shown and `tick` restarts at 0.
4. After the last frame: with `LOOP` frame 0 again; else with `SETBACKTO` it calls `setani(<that name>)`; else it **stays** on the last frame.

An animation with no frames (or, for a movie, no tracks) has nothing to play and draws nothing.

### 9.2 Starting and restarting

- `setani(name)`: the client trims and lower-cases `name`, finds the loaded animation or loads it (file from the local game files, or asks
  the server for it when it is not there). If the animation cannot be found, the object **keeps its current animation**.
- A different animation, or different parameters, restarts at frame 0 **unless** the new animation is the same name and has
  `CONTINUOUS` (then it continues).
- An empty name selects the first standard animation (`idle`).
- Brackets: `name[3]` fixes the animation on frame 3 (0-based); an out-of-range frame goes to 0. Used for static poses and by `showani`
  based displays.
- The script engine's standard animation list: `idle walk walkslow kick sword ridesword spin push grab pull lift carrystill
  hiddenstill carry hidden shoot ridestill ridefire rideeat ride sit sleep hurt ridehurt dead maps1 maps2 maps3 swim lava carried`.
  The engine itself plays them for the matching situation (swimming plays `swim`, being hit `hurt`, the lava `lava`, death `dead`,
  and so on). Their names can be redirected with the client function `replaceani(old, new)`. Make these animations exist in your game
  files, or the player keeps the previous animation.

### 9.3 Flags at a glance

| Animation has | `setani("x")` while `x` plays | After the last frame |
| --- | --- | --- |
| nothing | restarts at frame 0 | stays on the last frame |
| `CONTINUOUS` | goes on, only parameters change | stays |
| `LOOP` | restarts | frame 0 again |
| `SETBACKTO y` | restarts | plays `y` |
| `LOOP` + `SETBACKTO y` | restarts | loops (`y` never plays) |

### 9.4 The `ani` member

Scripts read the object's `ani` as an object (an animation). The properties of a loaded animation (verified) are
`continuous`, `loop`, `movie`, `setbackto` (writable) and `singledirection`, `ganitype` (read only; `ganitype` is the name of the
animation's kind: `normal def walk kick sword swordspin push grab pull lift carrystill hiddenstill carry hidden shoot ridestill
ridefire rideeat ride sit sleep hurt dead bomywalk swim maps idle`, taken from the animation's name), plus the lists `sprites` and
`steps` (their `size` is the count of `SPRITE` and frames). `anistep` is the current frame index; `aniparams` the parameters (read only
on the client).

## 10. Animation scripts

### 10.1 The `SCRIPT` block

```text
SCRIPT
...GS1 or GS2 code...
SCRIPTEND
```

- The script is **client-side only**: it runs on the player's computer while the animation plays, not on the server. It is not part of
  the server's NPC scripts.
- The client's reader does **not** read the script text from the file at all (it skips to `SCRIPTEND`). The script reaches the client as
  **compiled by the server and sent to it** (section 11). So a script that does not compile on the server never runs, even though the
  file reached the client.
- A script runs to a line that starts with `SCRIPTEND`, or to the end of the file if there is none (verified; the server keeps what it
  read). Write `SCRIPTEND` alone on its line, column 1. The client's reader needs exactly that (trap 16.5).
- The language is detected per script: GS1 if it looks like GS1 (events such as `if (playerenters)` outside functions, old `#` codes)
  else GS2. Some old files carry a second `GANI0001` header inside the script; the server drops it.
- An animation script is **one script, compiled whole**, for the client: there is no server part. The server docs list animations among the scripts
  split at `//#CLIENTSIDE`; the code compiles an animation's text as one client script. Do not rely on `//#CLIENTSIDE` inside an animation
  (**unverified**).
- An animation without a script has none of this; an animation whose script is empty/blank sends nothing.

### 10.2 When the script starts and which object it belongs to

When an object plays an animation that has a script, the client makes a **script NPC** for that object, joins the compiled class
`gani::<name>`, and raises two events (verified, `TGaniObject.UpdateScriptNpc`):

1. `created` (GS2 `onCreated`): once, no parameters.
2. `playerenters` (GS2 `onPlayerEnters`): once, **with the animation parameters as an array** (when the animation was set with
   parameters).

When the same animation is set again (even with other parameters) the script keeps running (same NPC) and **no event is raised again**;
the parameters the script sees through the object change only. When another animation is set the NPC's script, show images and
variables are dropped and the new animation's script (if any) starts. When the server delivers a new compiled script for an animation that is
playing, every object that plays it restarts the script (the two events are raised again). The sample animations
guard their start with `if (created || playerenters)`.

The script object is bound to the object that plays the animation: images made with `showimg` appear on it.
An animation played as a child (attribute) has its own script NPC.

### 10.3 Reading the parameters (GS2 and GS1)

The parameter array is passed to the event function as its arguments (the engine calls the handler with that array, verified at
the call level):

```gs2
function onPlayerEnters() {
  // params[0] is the first parameter of setani("name", ...)
  this.label = params[0];
}
```

- GS2: `params[0]`, `params[1]` ... are the parameter texts (and `params.size()` their count). The GS1 form is `#p(0)`, `#p(1)`
  (the compiler maps `#p(i)` to `params[i]`).
- That parameters use `params` inside `onPlayerEnters` was **not run live** (unverified).
- GS1 `#P1`..`#P30` are the object's attributes, not the parameters (8.2).

### 10.4 Events and timers

The script's events are the object events of the client script engine (`playerenters`, `playertouchsme`, `playertouchsother`,
`playerchats`, `playerhurt`, `playerdies`, `playerlaysitem`, `playerendsreading`, `compusdied`, `emoticon`, `mousedown`, `mouseup`,
`mousewheel`, `exploded`, `wasshot`, `waspelt`, `keypressed`, `actionprojectile2`, `playerleaves`, `washit`, `shapetrigger`,
`playanimation`, `pkzonechanges`; the GS2 spelling is `on` + the name with capitals, for example `onPlayerChats`), plus `created`,
`initialized` and `timeout`. Events raised for the **host object** (the player or NPC playing the animation) are passed on to its animation
script's NPC (verified for the call path). Which of these events a given host raises is described in the player and NPC docs; the
list above is the engine's table, not a promise that every one fires for every host.

- There is **no "animation ended" event**. For a moment in the middle, an `.apa` animation can have an `event` line
  ([`onAniEvent`](../reference/level-scripting.md#onanieventevent), client side); the older format has nothing like it. [Events reference](../reference/events-reference.md) lists `onAnimationEnd` only for GUI controls.
  Use `SETBACKTO` for chaining, and a script `timeout` for timed work inside an animation.
- Timers: GS1 `timeout = 0.05;` and `if (timeout) {...}`; GS2 `setTimer(seconds)` and `onTimeout()`
  ([Timeouts and looping](../basics/timeouts.md)). An animation script that animates (a flame, a light) normally re-arms its timer in every
  run and starts it from `created || playerenters`.
- State kept in `this.name` is per animation-script NPC (per playing object).

### 10.5 What the script can do

An animation script is a **client-side NPC script**: it can use the client NPC commands and members. The classic animations use
`showimg` / `changeimgpart` / `changeimgcolors` / `changeimgvis` / `changeimgzoom` / `hideimg` (images that follow the object),
`play` (sound), `random(a, b)`, `this.` variables, `playerx`, `playery`, `x`, `y`, `isonmap`, `tiles[...]`, `lighteffectsenabled`, `timeout`
and message codes such as `#P1`. Anything else of the client NPC API is available in principle; this page does not list it
(**unverified**: no exhaustive list of what an animation script's NPC is allowed to call). It runs on the client, so server-only
functions are not available to it.

Do not put server work in an animation script. If an animation must tell the server something, use `triggerserver` from the script
([Events reference](../reference/events-reference.md)).

### 10.6 Compile errors

The server compiles the script when it loads the animation. Errors are printed in the RC chat as for other scripts. An animation whose script
does not compile is **not served** (the server keeps the previous compiled version, or none), so the client keeps its old copy or
plays the animation **without** its script. After fixing, saving the file reloads it (section 11.3).

## 11. The server side

### 11.1 Finding and loading

1. The client asks for `<name>.gani` as an ordinary game file (the file download path), and sends the update-animation request (kind 2,
   packet 157: a CRC-32 of the animation script it has cached, and the name; 0 if none).
2. The server resolves the file by **name only** in its file index, reads it with its own parser (11.2), and compiles
   the `SCRIPT` text for the client.
3. If the checksum differs from the compiled script's CRC-32, the server sends the **compiled script** (the animation-script packet);
   always, it then sends the animation's `SETBACKTO` line, carrying `"SETBACKTO <name>"` (a bare `"SETBACKTO "` if none). The client
   feeds these lines to the same scanner, so a `SETBACKTO` given by the server **replaces** the one read from a local copy.
   (That the 195 packet is delivered to the scanner is unverified; the client has a handler that does exactly this for its own
   animation-data packet.)
4. The client stores the compiled script (encrypted) in a `scripts/` folder of its download folder and reuses it on the next run
   if the checksum still matches.

A client older than 4.0211 does not receive pushed animation scripts (11.3).

### 11.2 The server's parser (stricter than the client's)

The server's reader (`Animation`) is used only to extract `SCRIPT`, `SETBACKTO` and (stored, unused) flags, but a **parse
exception makes the whole animation unusable on the server** (a warning `Could not load animation <name>` in the log; the previous version
is kept, or none, and no script or `SETBACKTO` is sent). It throws on:

| Input | Why |
| --- | --- |
| a `SPRITE` line with fewer than 7 words after trimming and collapsing blanks | index out of range |
| a `SPRITE` whose id, left, top, width or height is not a whole number (`16.5`, `abc`) | integer parse |
| `ANI` with no `ANIEND` before the end of the file | `ANI is missing ANIEND` |
| `WAIT` with a non-integer argument (`WAIT 1.5`) | integer parse |
| `PLAYSOUND file x y` with a non-numeric `x`/`y` | number parse |

The client tolerates all of these. The server also splits words only at blanks (after collapsing runs of blanks), so a line whose
words are separated by **tabs** is one word to it and is ignored; and it matches `SCRIPT` after trimming (an indented `SCRIPT` is
a script start for the server and not for the client). Avoid tabs and indentation in animations; use plain blanks, and keep every
`SPRITE` line to whole numbers.

Differences that do not throw: the server counts a direction line even when it holds no valid sprite (the client skips such a line);
the server ends a script at a line that **starts with** `SCRIPTEND` (the client needs the word alone, trap 16.5).

### 11.3 Caching, reloading, pushing

- The compiled animation is cached in memory by lower-case name and remembered by the file's modification time and path; a changed file
  is read again at the next request.
- The compiled script is cached on disk with the other compile caches (kept per source checksum, compiler build and client-script
  option); a stale or foreign cache is compiled again.
- When the file changes on disk (an upload, an edit in a folder, a script's `fileupdate`), the server reloads it and **pushes** the new
  compiled script to **every connected client** of version 4.0211 or newer. A file that is not changed on disk does not reload.
- The push replaces the **script** only. A client that has already loaded the animation in this session keeps the **frames, sprites and
  flags** it read until it restarts (verified: the client re-reads a known animation only when forced, or, when offline, when the file is
  newer). Whether the server also tells connected clients to download the changed `.gani` text is **unverified**. Restart the client
  to see changed frames.
- To make clients drop a stale script, change the file (any change to its text). There is no separate "reload animation" command.

### 11.4 What the server does with animations otherwise

- The server **does not play** animations: it keeps an object's animation as the string `name,param1,param2` and passes it to clients.
  Server-side frame data (`anistep`) exists for an animation provider; whether it is wired in a running server is
  **unverified**.
- `ani` of a server NPC is cut to 223 characters; `setani(name, params...)` builds `name` + the parameters joined with commas.
- Server-side `hurt` and `idle` animation names are used by the NPC combat code (an NPC hit gets `hurt` for 0.5 s, then `idle`),
  so an NPC image that is meant to be hit should have those animations (`idle`, `hurt`) in the game files.
- Projectiles: `shoot(x, y, z, angle, zangle, speed, animation, params...)` sends the animation and its parameters to the clients that are in
  range; the animation is the projectile's picture. `ROTATEPROJECTILE` makes it face the angle. The server option `projectileallowedanis`
  (default `all`) limits which animations clients' own projectiles may use.
- The RC command `/findmissing` (and the asset scanner behind it) lists the images and sounds of every animation that the server does not
  have.

## 12. Movies (`MOVIE` blocks)

A **movie** replaces `ANI` with timelines made of **actors**. It is used for scripted scenes and rich effects. The reader keeps the
text as keys per actor; the client plays them (verified, `TGaniObject.Movie`). Each tick advances the movie time by 1; `FRAMES n` is
its length (default 100); `LOOP` restarts it at 0; without `LOOP` it stops at the end and then plays `SETBACKTO` if any.

```text
GANI0001
FRAMES 40
LOOP
MOVIE
  ACTOR SPRITE arrow
    FRAME 0 dx=16,dy=-29,layer=3,sprite #=20,visible=true
    FRAME 20 dx=16,dy=-24
    FRAME 40 dx=16,dy=-29
  ACTOREND
  ACTOR TEXT label
    FRAME 0 text=Hello,color=FFE080,dx=35,dy=-36,layer=3,centered=true,visible=true
  ACTOREND
MOVIEEND
```

- `ACTOR <kind> <name>`: kind is `CHAR`, `SPRITE`, `SOUND` or `TEXT` (upper case). A line with fewer than 2 words, or an unknown kind,
  creates no actor (the actor state is still entered, and its `FRAME` lines do nothing).
- `FRAME <time> <key>=<value>,<key>=<value>,...`: a key frame at tick `<time>`. The time is the first word, then a **blank**, then the
  comma-separated `key=value` list (no comma inside a value). A `FRAME` without a blank after the time is ignored. Keys not in a frame
  keep their last value; `dx`, `dy` and (for text) `zoom` are interpolated between key frames, the rest jump.
- `MOVIE`, `MOVIEEND` and `ACTOREND` must not be indented; `ACTOR` and `FRAME` may be. `MOVIEEND` indented is not read and the
  movie state never ends.

Keys the client reads (verified):

| For | Keys |
| --- | --- |
| every actor | `dx`, `dy` (pixels from the host), `layer` (0 to 3 is accepted; the editor uses 1 to 3), `visible` (true/false) |
| `CHAR` | `playerlook` (true: the actor shows the host's own look), `dir`, `ani`, `chat`, `head`, `body`, `sword`, `shield`, `horse`, `attr1`..`attrN`, `param1`..`paramN`, `color0`..`color4` |
| `SPRITE` | `sprite #` (a sprite number of the host animation, or `PARAMk`/`ATTRk`) |
| `SOUND` | `file` (plays at the key frame's tick) |
| `TEXT` | `text`, `font`, `color` (hex `RRGGBB`), `zoom`, `bold`, `italic`, `centered`, `rightaligned`, `underline`, `strikeout`, `wordwrap`, `shaded` |

A `fontsize` key (written by the animation editor) is not read by the client code: **unverified** what it does. An animation is either a
movie or an `ANI` animation (the last block read wins); a movie gets the fixed 48 x 48 box.

## 13. Using animations from scripts

| Call | What | Notes |
| --- | --- | --- |
| `setani("name", p1, p2, ...)` | play on the **script's NPC** if the script has one, else on the player | name without `.gani` |
| `setcharani("name", p1, ...)` | the animation of the character an NPC shows | see [Server objects: NPC](../reference/server-objects-npc.md) |
| `player.ani`, `npc.ani` | the object's animation (an animation object); `aniparams` its parameters | |
| `npc.ani = "name"` | assigns the animation name (parameters are cleared; set them with `aniparams` or `setani`) | cut to 223 characters |
| `showani(index, x, y, dir, "name")` | an NPC image slot that plays an animation at (x, y); sent as `&<dir % 4>,<name>` | |
| `showani2(index, x, y, z, dir, "name")` | the same with height | |
| `shoot(x, y, z, angle, zangle, speed, "name", params...)` | a projectile that is the animation | |
| `attr[k] = "item.gani,p1"` | a worn animation (8.4) | cut to 223 characters |
| `replaceani("idle", "myidle")` | client: use another animation for a standard animation name | |
| `preloadanimation("name")` | client: load the animation and cache its images | |

Server-side details of each member are in the pages linked at the top. The animation name in these calls is the animation's file name
without `.gani`; the server accepts `name.gani` in `setani`-style literals too (it adds `.gani` when no known extension is given),
but the client adds the extension itself, so write the bare name (a `name.gani` argument is **unverified** on the client).

## 14. Complete examples

All files below are original examples written for this documentation. Every file ends with a newline.

### 14.1 Smallest valid animation (a static prop)

```text
GANI0001
SPRITE 1 prop_barrel.png 0 0 32 32 barrel

SINGLEDIRECTION

ANI
   1   0   0
ANIEND
```

- One sprite from `prop_barrel.png` (rectangle 0,0,32x32), one frame, one direction line (because of `SINGLEDIRECTION`), no
  `LOOP`, so it stays on its only frame.

### 14.2 A looping effect with a timed second frame

```text
GANI0001
SPRITE 1 beacon.png  0  0 16 16 beacon on
SPRITE 2 beacon.png 16  0 16 16 beacon off

SINGLEDIRECTION
LOOP

ANI
   1 0 0
WAIT 9

   2 0 0
WAIT 9
ANIEND
```

- Each frame lasts 1 + 9 = 10 ticks = 0.5 s; the animation blinks twice a second forever.

### 14.3 A four-direction walk cycle

```text
GANI0001
SPRITE   0 SPRITES    0   0 24 12 shadow
SPRITE 100 HEAD       0   0 32 32 head up
SPRITE 101 HEAD       0  32 32 32 head left
SPRITE 102 HEAD       0  64 32 32 head down
SPRITE 103 HEAD       0  96 32 32 head right
SPRITE 200 BODY       0   0 32 32 stand up
SPRITE 201 BODY      32   0 32 32 stand left
SPRITE 202 BODY      64   0 32 32 stand down
SPRITE 203 BODY      96   0 32 32 stand right
SPRITE 204 BODY       0  32 32 32 step1 up
SPRITE 205 BODY      32  32 32 32 step1 left
SPRITE 206 BODY      64  32 32 32 step1 down
SPRITE 207 BODY      96  32 32 32 step1 right
SPRITE 208 BODY       0  64 32 32 step2 up
SPRITE 209 BODY      32  64 32 32 step2 left
SPRITE 210 BODY      64  64 32 32 step2 down
SPRITE 211 BODY      96  64 32 32 step2 right

LOOP
CONTINUOUS

ANI
   0  12  36,  200   8  16,  100   8   4
   0  12  36,  201  12  16,  101  12   4
   0  12  36,  202   8  16,  102   8   4
   0  12  36,  203   4  16,  103   4   4
WAIT 1

   0  12  36,  204   8  15,  100   8   3
   0  12  36,  205  12  15,  101  12   3
   0  12  36,  206   8  15,  102   8   3
   0  12  36,  207   4  15,  103   4   3
WAIT 1
PLAYSOUND steps.wav

   0  12  36,  200   8  16,  100   8   4
   0  12  36,  201  12  16,  101  12   4
   0  12  36,  202   8  16,  102   8   4
   0  12  36,  203   4  16,  103   4   4
WAIT 1

   0  12  36,  208   8  15,  100   8   3
   0  12  36,  209  12  15,  101  12   3
   0  12  36,  210   8  15,  102   8   3
   0  12  36,  211   4  15,  103   4   3
WAIT 1
PLAYSOUND steps.wav
ANIEND
```

- Four frames, four direction lines each (up, left, down, right). Each frame lasts 2 ticks (100 ms).
- `LOOP` repeats forever; `CONTINUOUS` means repeated `setani("walk")` calls while walking do not restart the cycle.
- The `PLAYSOUND` lines come **after** the `WAIT`, so the sound plays on the frame's 2nd tick (its last).
- The sheet layout assumed is the standard one (7.3); a different body image needs different rectangles.

Save it as `walk.gani` and the player walks with it (the engine plays the standard animation `walk` while moving).

### 14.4 A sword swing that returns to `idle`, with its own blade image

```text
GANI0001
SPRITE   0 SPRITES    0   0 24 12 shadow
SPRITE 100 HEAD       0   0 32 32 head up
SPRITE 101 HEAD       0  32 32 32 head left
SPRITE 102 HEAD       0  64 32 32 head down
SPRITE 103 HEAD       0  96 32 32 head right
SPRITE 224 BODY       0 192 32 32 swing up
SPRITE 225 BODY      32 192 32 32 swing left
SPRITE 226 BODY      64 192 32 32 swing down
SPRITE 227 BODY      96 192 32 32 swing right
SPRITE  20 myblade.png   0   0 28 28 blade a
SPRITE  21 myblade.png  28   0 28 28 blade b
SPRITE  22 myblade.png  56   0 28 28 blade c

SETBACKTO idle

ANI
   0  12  36,  224   8  16,  100   8   4,  20   0 -10
   0  12  36,  225  12  16,  101  12   4,  20 -12   6
   0  12  36,  226   8  16,  102   8   4,  20   2  26
   0  12  36,  227   4  16,  103   4   4,  20  22   6
PLAYSOUND swing.wav
WAIT 1

   0  12  36,  224   8  16,  100   8   4,  21   4 -12
   0  12  36,  225  12  16,  101  12   4,  21 -16   2
   0  12  36,  226   8  16,  102   8   4,  21   4  28
   0  12  36,  227   4  16,  103   4   4,  21  26   2
WAIT 1

   0  12  36,  224   8  16,  100   8   4,  22   8 -14
   0  12  36,  225  12  16,  101  12   4,  22 -18  -2
   0  12  36,  226   8  16,  102   8   4,  22   6  30
   0  12  36,  227   4  16,  103   4   4,  22  30  -2
WAIT 3
ANIEND
```

- No `LOOP`: after the 3rd frame (about 0.25 s in total) `SETBACKTO idle` plays `idle.gani`.
- The sound is written before `WAIT 1`, so it plays at the first tick of frame 1.
- Draw order inside a line: shadow, body, head, blade (last = on top).

### 14.5 An animation with a parameter image and a script (GS1)

```text
GANI0001
SPRITE 1 PARAM1 0 0 32 32 icon from parameter 1
SPRITE 2 PARAM2 0 0 32 32 icon from parameter 2

SINGLEDIRECTION
LOOP

SCRIPT
if (created || playerenters) {
  timeout = 0.5;
}
if (timeout) {
  timeout = 0.5;
}
SCRIPTEND

ANI
   1 0 0,  2 20 0
ANIEND
```

Used as `setani("twoicons", "gold.png", "gem.png")`. Parameter 1 and 2 are image names, so both sprites draw; with other
parameters (numbers, empty) nothing is drawn. The script only keeps a half-second timer alive; the real work of an animation script
goes in the `if (timeout)` part. (The script is deliberately trivial; the point is the layout and the guard `created || playerenters`.)

## 15. Recipe: a new character animation

1. **Pick the name** and the standard it replaces (`idle`, `walk`, `sword`, `hurt` ...), or a custom name for `setani`.
   Lower case, no spaces, no extension in calls.
2. **Pick the images.** For a standard character use `BODY`, `HEAD`, `SHIELD`, `SWORD`, `ATTR1` (hat). For custom parts use image
   files with extensions. Find the rectangle of each pose in the image (pixels, top-left origin).
3. **Write the `SPRITE` lines**, one per pose and direction. Keep the standard numbers (7.3) when you reuse the standard sheets:
   0 shadow, 100-103 head, 200-203 body, 40-43 hat. Add a description to every line.
4. **Write the flags**: `LOOP` for cycles (walk, idle, swim), none plus `SETBACKTO idle` for one-shots (swing, hurt), `CONTINUOUS`
   for cycles that are called again and again, `SINGLEDIRECTION` for things that look the same facing any way.
   `SINGLEDIRECTION` goes **before** `ANI`.
5. **Write the frames.** One direction line per direction in the order up, left, down, right; every line must contain at least one
   valid sprite (use the shadow, sprite 0, as the first placement). Put each placement as `sprite x y`, comma separated. Put
   the sprites back to front.
6. **Time it.** Default is 50 ms per frame. Add `WAIT n` (n extra ticks of 50 ms) under the frame. Put `PLAYSOUND file` right
   after the frame's lines (plays at its start), or after the `WAIT` to play later.
7. **Close with `ANIEND` and a final newline.**
8. **Put the file in the server's animation folder** (`levels/anis/<name>.gani`) and make sure the images and sounds it names are also game files.
9. **Test** by calling `setani("name")` on a player or NPC and read the RC chat for compile errors if the file has a script.
   After you change a placement and save the file, restart the client (11.3): a client that already loaded the animation keeps its old
   frames; only the script is pushed.
10. To make a worn item: write an animation for the item, put `name.gani` into `attr[k]`, and give the character's animation a `SPRITE n ATTRk`
    sprite at the right place (8.4).

## 16. Traps

1. **Keywords are exact.** `loop`, ` LOOP`, `LOOP // x`, `Loop` are all ignored without any message. If a flag has no effect, check
   column 1, case, and that nothing follows it.
2. **`body`, `head` in lower case are file names.** The image words are exact upper case; anything else is a file name, so
   `SPRITE 5 body ...` looks for a file called `body` and draws nothing.
3. **Source lines first.** A `COLOREFFECT`, `ATTACHSPRITE` or effect line placed before the `SPRITE` it names does nothing. A
   `SINGLEDIRECTION` placed after `ANI` is a frame line: the frames then need four lines each, and a one-direction animation loses every
   frame.
4. **Empty direction.** A direction line without a valid sprite is skipped and later lines shift one direction up. A blank line does
   not stand for an empty direction either. Always put at least the shadow or a real sprite in every line.
5. **Closing words.** `SCRIPTEND // end`, `ANIEND // end` and `MOVIEEND` indented are not closers for the client: the animation
   stays in the block and ends up empty (no frames) or with every later line swallowed. Put the closers alone on the line. (The
   server ends a script at a line that merely starts with `SCRIPTEND`, so it compiles the script while the client's frames are
   lost. This disagreement is the classic "script works, animation invisible".)
6. **No newline at the end.** The final `ANIEND` (or `LOOP`) must be followed by a newline; otherwise the last frame is lost.
7. **Comments.** Only `# text` lines outside blocks are comments. A comment inside `ANI` that begins with a number, such as
   `1 or 2 here`, is read as a frame line. Put descriptions in the `SPRITE` line's tail instead. A `//` line outside a block is
   an unknown line (harmless).
8. **Tabs.** A tab after a keyword is accepted when the line is recognised but the words after it are then read shifted (or not at
   all) by the client (`SPRITE\t1 a.png ...`, `SETBACKTO\tidle`, `WAIT\t2`); the server ignores tab-separated lines. Use blanks only.
9. **Server parse errors hide an animation completely.** `SPRITE 1 a.png 0 0 16.5 16`, `WAIT 1.5`, a `SPRITE` with 5 numbers or an `ANI`
   without `ANIEND` make the server refuse the file (the client would have shown it), so no script, no `SETBACKTO`.
10. **Decimals are cut.** A sprite or placement coordinate `8.5` is `8`. Only effect lines and `PLAYSOUND` x/y take decimals.
11. **Directions and `dir`.** Order is up, left, down, right. An animation drawn for a rotated or mirrored sprite sheet needs its own
    order in the lines; there is no `mirror`.
12. **Parameters are text and cannot hold commas.** `PARAMk` in a frame line needs a **number**; as a sprite source it needs an
    **image name**. `DEFAULTPARAMk` is never applied.
13. **`#P1` is not parameter 1.** In GS1, `#P1` is attribute 1; the animation parameters are `#p(0)`, `#p(1)`...
14. **`WAIT` position.** It belongs to the frame above. `WAIT` written before the first frame does nothing.
15. **Sound timing.** A `PLAYSOUND` that comes after a `WAIT` plays later in the frame; a sound at a tick greater than the frame
    length never plays.
16. **`CONTINUOUS` and parameters.** A second `setani` with other parameters for the same continuous animation changes the parameters
    but does **not** restart the animation; if you need a restart, use another animation name or a `[frame]` suffix.
17. **`SETBACKTO` needs a file.** It plays `<name>.gani`; a name that does not exist leaves the object on its last frame. Name
    without extension.
18. **Case of files.** Lower-case file names (`walk.gani`, `body.png`): the client lower-cases names, and the server lookup is by the
    name as asked.
19. **Redundant `DEFAULT*` lines do not set what an NPC wears.** Set `head`, `body`, `sword`, `shield`, `attr[n]` on the object.
20. **An animation script that never compiles never runs**, and the animation still plays without it; read the RC chat after saving.
21. **No end event.** Do not wait for an "animation ended" event; use `SETBACKTO`, or a timer of the right length.
22. **`FRAMES` is for movies.** It does not shorten an `ANI` animation.
23. **Never use `floor`, `ceil` or `round` in an animation script** (client or server): on Alpaxis they return `0` with no error; use `int()`
    (see [Math](../basics/math.md)).

## 17. Unverified

- Whether `setani("name.gani")` (with the extension) works on the client; use the bare name.
- The exact effect of `LAYER` on an animation that is not a child, and the meaning of `SpriteMissing` in the bounding box of a raised NPC.
- How a sprite rectangle outside its image draws; whether an image name without an extension is resolved.
- The meaning of `EFFECTMODE` numbers for sprites (they are listed for objects only).
- The GS2 form of the parameter array in an animation script (`params[0]`) was not run live.
- Whether `//#CLIENTSIDE` splits an animation's script (the docs say yes, the compile call looks at the whole text).
- The full list of NPC commands available to an animation script on the client.
- Behaviour of a file with a lone `\r` line ending, and of a file saved in a non-ASCII codepage with accented text in a script.
- Which object events an animation script receives for a given host object type (only the call path is verified).

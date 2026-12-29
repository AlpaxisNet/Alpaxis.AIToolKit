# Animations (.apa)

The text format for animations, with what the older format cannot hold: hit boxes, points, events, smooth movement, sprites shared between animations and frames of any length. Client 7.031 or newer, and the server release that belongs to it. The rules for the first line, values, quotes and blocks are the same in [all Alpaxis formats](alpaxis-formats.md#rules-for-all-of-them).

- [The file](#the-file)
- [Sprites](#sprites)
- [Shared sprites](#shared-sprites)
- [Frames](#frames)
- [Hit boxes](#hit-boxes)
- [Points](#points)
- [Events](#events)
- [Smooth movement](#smooth-movement)
- [Movies](#movies)

## The file

```
APXANI 1
loop
next idle
default HEAD head19.png
sprite 0 SPRITES at=0,0 size=24,12 name=shadow
sprite 5 "my sword.png" at=0,32 size=32,16 zoom=1.5 rotate=0.5 color=1,0.5,0,0.8 mode=1
sprite 6 HEAD at=0,64 size=32,32
attach 5 6 at=3,-4 behind
frame wait=3:
	up 0 12,36 5 8,-9
	left 0 12,36 PARAM1 1,2
	down 0 12,36
	right 0 12,36
	sound step.wav at=1.5,2 after=2
end
script:
	function onPlayerEnters() {
	}
end
```

Positions and sizes of sprites are in pixels.

| Element | Meaning |
| --- | --- |
| `loop` | Begins again after the last frame |
| `continuous` | Setting the same animation again does not restart it |
| `onedirection` | Every frame has one row, `all`, for every direction |
| `antialias` | Smooth pictures |
| `rotateprojectile` | A shot is turned to its angle |
| `layer <number>` | Drawing layer of an animation that is an attribute of another |
| `next <name>` | The animation that follows at the end of one that does not loop |
| `default <TYPE> <image>` | The picture for a type such as `HEAD`, `ATTR1` or `PARAM1` while the player or NPC has none |
| `sprite <number> <image>` | A picture or a part of one, [below](#sprites) |
| `use <file>` | Takes the sprites of another `.apa`, [below](#shared-sprites) |
| `attach <sprite> <other> at=x,y` | Draws the other sprite with the first one at that offset, in front of it or, with the value `behind`, behind it |
| `smooth` | Sprites and points slide from one frame to the next, [below](#smooth-movement) |
| `frame:` | A frame, [below](#frames). `wait` is the number of extra ticks of 0.05 seconds, 0 without it: a frame lasts `1 + wait` ticks. `time=<milliseconds>` in its place gives any other length, such as `frame time=16:` |
| `movie` | The file is a movie with `length` ticks (100) and `actor` elements in place of frames |
| `actor <KIND> <name>:` | An actor of a movie, [below](#movies) |
| `script:` | The script of the animation |

## Sprites

`sprite <number> <image>` with these named values:

| Value | Meaning | Default |
| --- | --- | --- |
| `at=left,top` | the corner of the part in the picture | 0,0 |
| `size=width,height` | its size | 0,0 |
| `name` | a description for people | |
| `zoom` | size on the screen | 1 |
| `stretchx`, `stretchy` | size in one direction | 1 |
| `rotate` | turned by this angle in radians | 0 |
| `color=red,green,blue,alpha` | tint, each from 0 to 1 | 1,1,1,1 |
| `mode` | how the picture is mixed with what is behind it, 0 to 3: 0 adds light when alpha is between 0 and 1, 1 normal, 2 darkens, 3 adds and covers | 0 |

The image is a file name or a word for something the player or NPC wears: `BODY`, `HEAD`, `SHIELD`, `SWORD`, `HORSE`, `ATTRn`, `PARAMn` (with a number, such as `ATTR1`), `SPRITES` (the standard sheet `sprites.png`) or `PICS` (the tileset). When two sprites have the same number, the first counts.

## Shared sprites

```
APXANI 1
use walk.apa
sprite 5 "red sword.png" at=0,32 size=32,16
frame:
	up 0 12,36 5 8,-9
end
```

`use` takes the sprites of another animation, so the frames of this one can place them by their numbers. Here sprite 0 comes from `walk.apa`, and sprite 5 is the animation's own.

- A sprite of the file itself wins over a shared one with its number. There may be several `use` lines; the first one that has a number wins.
- Only sprites are taken, together with what is attached to them. Attached sprites are looked up in the animation that uses them, so an own sprite replaces an attached one too.
- Frames, defaults and the script stay behind, and so do the `use` lines of the other file: it goes one step deep.
- The client downloads the other file as well. When that file changes, every animation that uses it is loaded again.
- An animation in the older format cannot be used. The client names the line in its console and skips it.

## Frames

The block of a frame has a row for each direction, and one for each sound, [hit box](#hit-boxes), [point](#points) and [event](#events).

- `up`, `left`, `down` and `right` (or only `all` with `onedirection`), then pairs `sprite x,y` in drawing order, the first at the back. The sprite is a number, or `ATTRn` or `PARAMn` for an animation that is played inside this one. A direction without a row shows nothing.
- `sound <file> at=x,y after=n` plays a sound at that place in tiles (`1.5,2` without `at`) on tick `n` of the frame, 0 being its first. A frame with `time` plays it `n` times 0.05 seconds after its beginning, if it lasts that long.

A frame can be shorter than a tick, so an animation can show more than 20 pictures a second. How many are seen depends on the frames per second of the client (`$pref::video::fps`). Sounds, events and hit boxes of frames that were too short to be seen count all the same.

## Hit boxes

```
APXANI 1
frame:
	down 5 12,20
	hit body at=8,16 size=32,32
end
frame wait=1:
	down 5 12,40
	hit body at=8,16 size=32,32
	hit sword down at=8,48 size=32,32
end
```

`hit <name> <direction> at=x,y size=width,height` is a box in pixels from the origin of the animation, the place `player.x` and `player.y` stand for. It counts for its frame only.

- **`body` is where someone can be hit** who plays the animation. Any other name, such as `sword`, `claw` or `foot`, hits.
- The direction is `up`, `left`, `down` or `right`. Without one the box counts for all of them; with `onedirection` it never has one.
- A frame can have several boxes, and boxes with the same name.

**What boxes change.** While an animation has a box that hits, only the boxes hit, in place of the usual reach of the sword. It hits baddies, NPCs (they get the same event as from a sword), NPCs that act like players, and other players. Everything a hit does stays the same: half a heart for each level of sword power, the push, the shields of baddies, the event `onPlayerHurt`, guilds, peaceful levels. The animation can have any name and needs no picture of a sword, so a wolf can bite and a boxer can kick.

- Each target is hit once while the animation plays. An animation that loops can hit it again in every round.
- An animation without a `body` box can be hit in the usual place, `at=8,16 size=32,32`. When some of its frames have one, the frames without it cannot be hit by boxes: that is how a dodge or a roll works.
- An animation without boxes that hit, and every one in the older format, hits as it always did.
- A frame that is chosen by its number (`setani("slash[2]", "")`) stands still and does not hit.
- Boxes do not slide with `smooth`.

**Who decides.** Whether a player hits another player is decided by the GameServer, with the `.apa` files in its folders, so players cannot gain anything by changing theirs. The exception are the standard animations that come with the client, such as `sword`, `spin` and `walk`: clients never take those from a server, so the client of the player who is hit decides, as it does without boxes. For a sword that only the server decides, give the animation another name and set it with [`replaceani`](alpaxis-formats.md#animations).

## Points

`point <name> <direction> at=x,y` marks a place in a frame, in pixels like a hit box: the hand, the top of the head, the mouth of a cannon. Without a direction it counts for all of them.

```
frame:
	down 5 12,20
	point hand down at=22,30
	point head at=24,-4
end
```

A frame without the point keeps the last one. Scripts on the client read where a point is now with [`anipoint`](../reference/level-scripting.md#anipointname), so hats, weapons and effects sit in the right place without offsets for every animation.

## Events

`event <name>` tells scripts on the client at the moment the frame begins, with [`onAniEvent`](../reference/level-scripting.md#onanieventevent): dust under a foot, a spell that leaves the hand on time. A frame can have several.

## Smooth movement

With `smooth`, sprites slide over to the next frame instead of jumping, and so do points. It takes as long as the frame lasts.

- A sprite goes to the place of the same sprite in the next frame. When a frame has it several times, the first goes to the first, the second to the second and so on.
- A sprite that the next frame does not have stays where it is and is gone when that frame begins.
- When the animation loops, the last frame slides over to the first.
- Only places slide. A picture that changes, changes at once.

Few frames with `smooth` look like many: a walk of four frames moves as softly as one of sixteen.

## Movies

```
APXANI 1
movie length=40
actor CHAR hero:
	0 x=10,y=20,ani=idle
	20 x=14,y=20,ani=walk
end
```

The kinds are `CHAR`, `SPRITE`, `SOUND` and `TEXT`. A row is the tick and then the settings that change there, divided by commas, as in the `FRAME` lines of a movie in the [older format](older-animations.md#12-movies-movie-blocks).

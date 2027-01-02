# The Alpaxis formats

Alpaxis has seven text formats of its own: [`.apx` levels](apx-levels.md), [`.apa` animations](apa-animations.md), [`.apm` maps](apm-maps.md), [`.apt` tilesets](apt-tilesets.md), [`.a3d` 3D maps](a3d-maps.md), [`.apshader` shaders](apshader-files.md) and [`.apu` update packages](../reference/update-packages.md). This page has what they share: how a file is written, how the client, the server and scripts find it, and how it stands beside the older `.nw`, `.gani`, `.gmap` and `.gupd`.

The client reads them from version 7.031 (`.apu` from 7.033, `.a3d` from 7.043, `.apshader` from 7.045), the server from the release that belongs to it. An older client cannot play an `.apa` or read an `.apm` or `.apt`. The [tools of this kit](../../tools/README.md) read and write the older formats only.

- [In short](#in-short)
- [Rules for all of them](#rules-for-all-of-them)
- [Names and files](#names-and-files)
- [Older formats](#older-formats)
- [Versions and unknown parts](#versions-and-unknown-parts)
- [When a file is not read](#when-a-file-is-not-read)

## In short

| | Alpaxis | Older | First line | Read by |
| --- | --- | --- | --- | --- |
| Level | `.apx` | `.nw`, the old binary levels, `.zelda` | `APXLEVEL 1` | GameServer, which sends the level to the client |
| Animation | `.apa` | `.gani` | `APXANI 1` | GameServer and client |
| Map | `.apm` | `.gmap` | `APXMAP 1` | GameServer and client |
| Tileset | `.apt` | a picture and `addtiledef` | `APXTILES 1` | GameServer and client |
| Shader | `.apshader` | none | `APXSHADER 1` | client |
| Update package | `.apu` | `.gupd` (not in client 7.036) | `APXPACKAGE 1` | GameServer and client |
| NPC file | `npcs/npc….txt`, `putnpcs/….npcs` | the same names with `GRNPC001` or `ALPAXISPUTNPCS001` | `APXNPCS 2` | GameServer, see [NPC files](npc-files.md) |

- The files are plain text. A line is one thing: a link, a sign, a sprite, a frame.
- **The first line decides how a file is read, the extension how it is written.** A file called `town.nw` that begins with `APXLEVEL 1` is read as an Alpaxis level.
- **Levels and maps are named with their extension.** `town.apx` and `town.nw` are two different levels.
- **Animations are named without one.** `walk` is `walk.apa`, and `walk.gani` only when there is no `walk.apa`.
- What is new works only in these formats. An older file keeps working as it always did and gets nothing new.

## Rules for all of them

**Encoding.** UTF-8. Lines end with a line feed when a program writes the file. Windows line ends and a byte order mark at the start are accepted.

**First line.** The word of the format, one blank and the version, such as `APXLEVEL 1`.

**Elements.** Every other line that is not empty is an element: its name, then values, then named values as `key=value`, divided by blanks or tabs.

```
sprite 5 "my sword.png" at=0,32 size=32,16 zoom=1.5
```

Here `sprite` is the name, `5` and `my sword.png` are values, and `at`, `size` and `zoom` are named values. Named values may stand in any order. When one is given twice, the first counts. One that is left out has the default from the tables below.

**Quotes.** A value stands in double quotes when it is empty or holds anything besides ASCII letters, digits and `_ - . , / + * # $ @`. A blank is the usual reason.

| Inside quotes | Means |
| --- | --- |
| `\"` | a quote |
| `\\` | a backslash |
| `\n` | a line break |

**Blocks.** An element whose line ends with `:` has a block: all lines up to one that is exactly `end`.

```
sign x=10 y=12:
	Welcome to the town!

	end of the road
end
```

- Each line of the block begins with one tab, which does not belong to its content. All further tabs do. A line without the tab is taken as it is.
- An empty line belongs to the block.
- Only a line that is `end` and nothing else closes it. With the tab in front, `end` is content, so a script or sign may hold any text.

**Numbers.** Decimals have a dot, and there are no marks between thousands. Several numbers of one value are divided by commas without blanks: `at=12,-4`.

**Names and keys are case sensitive**: `sprite`, not `Sprite`. File names are not.

**There are no comments.** Levels have [`note`](apx-levels.md#notes).

## Names and files

### Levels and maps

They are always named with their extension, in links, maps, warps, `findlevel`, the start level of the server options and everywhere else. A server with both `town.apx` and `town.nw` has two levels.

### Animations

An animation has one name, whatever its file is called. `walk` is played from `walk.apa`; when there is no such file, from `walk.gani`.

**Every script function that takes the name of an animation takes it with either ending or with none**, on the server and on the client: `setani`, `showani`, `showani2`, `replaceani`, `setcharani`, `.ani`, `.attr`, and all others. These lines do the same:

```gs2
setani("walk", "");
setani("walk.apa", "");
setani("walk.gani", "");
replaceani("idle", "myidle.apa");
```

- `player.ani` reads as the bare name: `walk`. On the server a name written with `.gani` reads back as it was written.
- An attribute or image that plays an animation needs an ending, because it might as well be a picture: `player.attr[1] = "sparkle.apa"` and `"sparkle.gani"` are the same, `"sparkle"` is no file.
- Parameters follow a comma, as ever: `"sparkle.apa,3"`.

### What the client is sent

The client asks for the `.apa`. The server answers with the file that counts, whichever ending was asked for:

| The server has | Asked for `walk.apa` | Asked for `walk.gani` |
| --- | --- | --- |
| both | `walk.apa` | `walk.apa` |
| only `walk.apa` | `walk.apa` | `walk.apa` |
| only `walk.gani` | `walk.gani` | `walk.gani` |

When one of them arrives, the client deletes its downloaded copy of the other. A server that does not know the new formats answers that `walk.apa` is missing, and the client then asks for `walk.gani`.

**Where the client keeps them.** Everything a player downloads from a server (pictures, sounds, music, maps, levels, animations, tilesets, 3D files and scripts) is stored encrypted in `webcache/`, in a folder of its own for every server. The names of the folders and files are scrambled too. The files of the login server are used on every server that has none of that name.

- A file that was changed, renamed or copied from elsewhere cannot be read. The client then asks the server for it again.
- The first time a file is used after connecting, the client asks the server whether its copy is current. Animations, maps and tileset files are compared by their contents, other files by their time.
- The server's file comes before a plain file of the same name in `levels/`, whatever the times of the files.
- Files from older clients in `levels/`, `maps/` and `sounds/` stay there. The client uses one until the server has a newer version, which goes to `webcache/`.
- Files that came with the client stay plain. Files of an update package are stored like any other download; the folder that the package names is kept inside `webcache/`. The server never sends the standard animations, such as `walk` and `sword`, and does not check them.
- Scripts read and list downloads by the paths they had before, such as `levels/heads/head1.png`. They see the files of the server the player is on and those of the login server.
- To let players open files, such as heads, bodies and hats, put them in an update package with [`encrypt=no`](../reference/update-packages.md). The client keeps them readable in `levels/<server name>/`, for example `levels/Morrow/heads/`. Scripts find them at `levels/heads/` as before. Anything else a client has downloaded cannot be opened.
- Fonts, videos, Flash files, update packages and files from web addresses are stored as before.

### Tileset files

The client is told which tileset files a level, its map and the server's scripts use, and downloads them. They are stored and checked like animations.

- A changed file on the server is read again at once, and players see it when their client gets it.
- The picture is an ordinary image and is downloaded as such.

### Folders of the server

The default server keeps levels and maps in `levels/`, animations in `levels/anis/` and tileset files next to the pictures in `levels/images/`, and its folder configuration names the Alpaxis formats only. A server that also has older files needs lines for them in `config/foldersconfig.txt`:

```
file    anis/*.gani
level   *.nw
file    *.gmap
level   *.gmap
```

A map needs both a `file` and a `level` line: the server loads it as a map, and the client downloads it.

A server that was set up before tileset files existed needs a `file` line for the folder they are in, such as `file    images/*.apt`.

## Older formats

`.nw`, the old binary levels, `.zelda`, `.gani`, `.gmap` and `.gupd` are read as before, and a server may have both kinds side by side.

**Converting.** The level editor converts single files with Save As and whole folders with its converter. Nothing is lost on the way: every line the older formats know has its element here. The way back drops what the older format cannot hold, and the editor lists it first. After converting levels, links and maps have to name the new files; the converter does that when it is allowed to rename.

| Older | Alpaxis |
| --- | --- |
| `BOARD x y width layer tiles` | row `x y tiles` of `layer <number>:` |
| `LINK level x y w h newx newy` | `link x= y= width= height= to= newx= newy=` |
| `SIGN` … `SIGNEND` | `sign x= y=:` … `end` |
| `NPC image x y` … `NPCEND` | `npc x= y= image=:` … `end` |
| `SPRITE n image left top width height name` | `sprite n image at=left,top size=width,height name=` |
| `ATTACHSPRITE`, `ATTACHSPRITE2` | `attach`, `attach … behind` |
| `ROTATEEFFECT`, `ZOOMEFFECT`, `STRETCHXEFFECT`, `COLOREFFECT` | `rotate=`, `zoom=`, `stretchx=`, `color=` of the sprite |
| `SINGLEDIRECTION`, `SETBACKTO`, `DEFAULTHEAD` | `onedirection`, `next`, `default HEAD` |
| four lines of `x y sprite` for each frame, `WAIT n`, `PLAYSOUND` | `frame wait=n:` with `up`, `left`, `down`, `right` and `sound` |
| `WIDTH`, `HEIGHT` | `size` |
| `LEVELNAMES` with commas and quotes | `levels:` with blanks, `-` for an empty name |
| `NAME`, `VERSION`, `PLATFORM`, `MODE`, `USECHECKSUM` | `package <name> version= platform= mode= check=contents` |
| `FILE folder/name` | a line `name` in `files <folder>:` |
| `SUBPACKAGE`, `ACCOUNTS a,b`, `FLAG key=value` | `include`, `accounts a b`, `flag key value` |
| `ISMAINEXECUTABLE`, `SIGNATURE` | `program <file> signature=` |
| `MAPIMG`, `MINIMAPIMG`, `NOAUTOMAPPING`, `LOADFULLMAP` | `image`, `minimap`, `noautomap`, `loadall` |
| `STARTX`, `X`, `NICK`, `HP` and the other lines of an NPC file | `start`, `place`, `look`, `stats` and the other [elements of an NPC](npc-files.md) |
| `FLAG name=value` | a line of `variables:` |
| `NPCSCRIPT` … `NPCSCRIPTEND` | `script:` … `end` |


## Versions and unknown parts

- A program reads files up to its own version, which is 2 for levels, maps and [NPC files](npc-files.md) and 1 for animations, 3D maps, tileset files and update packages. A file with a higher one is refused.
- A level with [turned tiles](apx-levels.md#turned-tiles), a [tileset](apx-levels.md#tilesets) that has an `id` or is a [tileset file](apt-tilesets.md), or a [`size`](apx-levels.md#size) of its own begins with `APXLEVEL 2`, so that a program that would show it wrong refuses it. All other levels are written as `APXLEVEL 1`. A map with [floors](apm-maps.md#floors) or a tileset file begins with `APXMAP 2`.
- A new element or a new named value does not raise the version. A program skips an element it does not know, together with its block, and shows the rest. So a file with something new in it still works on a program that is a little older.
- The version goes up only for something that changes what the other lines mean.

## When a file is not read

The server writes the reason and the file's name to its log, the client to its console and log file. The rest of the game goes on: a damaged animation shows nothing, a damaged map has no levels, and in place of a damaged tileset file the next tileset counts.

| Message | Reason |
| --- | --- |
| `… has no version` | the first line is the word alone, or something other than a number follows it |
| `… was made by a newer version`, `… needs a newer client` | the version is higher than the program's |
| `The block of … has no end` | the line `end` is missing, or it has a blank or tab in front |
| `Line … has a text without its closing quote` | a quote is not closed on its line |
| `Line … has an unexpected "`, `… =`, `… :` | a value with such a character needs quotes |
| `Line … has no word` | the line is only a `:` |
| `The map has no size` | `size` is missing or one of its numbers is not at least 1 |
| `The tileset has no image` | `image` is missing |
| `The file of a database NPC holds … NPCs` | a file in `npcs/` has none or more than one |
| `… is no value for … of …`, `… is no list of numbers` | a number or `yes` of an NPC file is something else |
| `The level's name is missing` | a file in `putnpcs/` has no `level` line |
| `The type … is a built-in one` | a `type` line of a tileset file has the name of a [built-in type](apt-tilesets.md#types-of-tiles) |
| `There is no type …` | a `tiles` line has a number that is not in the table of types |

A tileset file with one of these lines is used, without the part that is named:

| Message | What is left out |
| --- | --- |
| `there is no built-in tileset …` | a `like` with another number than 0, 1 or 2 |
| `nothing defines the type …` | a `tiles` line with an unknown name; the tiles keep the type they had |
| `the animation at … has no steps, no time or a step outside the sheet` | the `animate` line |
| `… or what is left of it is outside the sheet` | the `break` line |
| `the outside tile … is not on the sheet` | the `outside` line; only the client tells this |

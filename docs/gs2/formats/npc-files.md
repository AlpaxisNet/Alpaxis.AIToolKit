# NPC files

From the GameServer that belongs to client 7.048. The rules for the first line, values, quotes and blocks are those of [all Alpaxis formats](alpaxis-formats.md#rules-for-all-of-them), and `\r` inside quotes is a carriage return here. Change database NPCs in the RC, not in these files.

The server keeps its database NPCs in `npcs/`, one in each file, and the NPCs that scripts put into a level in `putnpcs/<level>.npcs` and `putnpcs/local/<level>.npcs`. Both kinds of file are written alike.

```
APXNPCS 2

npc Bank id=10001 type=OBJECT owner=ada scripter=ada
start town.apx
place town.apx x=12.5 y=30
look image=bank.png nick="The banker" animation=idle direction=2
stats hp=3
shape type=1 width=32 height=32
options dontblock=yes timeout=49.92
attribute 1 hat0.png
class npc_base
variables:
	count=5
	open=1
	flagRoom=bank.apm,"0,0","128,48"
end
script:
	function onCreated() {
	  this.count++;
	}
end
```

The file of a level has a line with its name first, and then any number of NPCs. They have no name and no `id`:

```
APXNPCS 2
level town.apx

npc type=LOCALN
place town.apx x=20 y=14
look image=lamp.png
```

An NPC begins at its `npc` line and goes on to the next one. What is at its default is left out.

| Element | Holds |
| --- | --- |
| `npc <name>` | `id`, `type`, `owner`, `scripter` |
| `level <name>` | the level of the file; only in `putnpcs/` |
| `start <level>` | where the NPC begins: `x` and `y` (30), `z` |
| `place <level>` | where it is now: `x`, `y`, `z`, and on a map the column and row `mapx`, `mapy` |
| `look` | `image`, `nick`, `animation`, `sprite`, `direction` (0 to 3), `layer`, `z2` (the [height](../reference/tile-layers.md#links-and-npcs-on-a-layer) among the tile layers), `male` (`yes`), `colors` (five, each a number or `#rrggbb`) |
| `wear` | `head`, `body`, `sword`, `shield`, `bow`, `horse` |
| `stats` | `hp`, `rupees`, `arrows`, `bombs`, `glovepower`, `swordpower`, `shieldpower`, `bowpower`, `alignment` |
| `shape` | `type`, `width`, `height` |
| `options` | `dontblock`, `canwarp`, `canwarp2`, `savelocally` (`yes` or `no`), `timeout` in seconds |
| `save <numbers>` | the ten values of `save[]`, 0 to 255 |
| `attribute <number> <value>` | one of the attributes 1 to 255 |
| `class <name>` | a class the NPC joined; one line for each |
| `variables:` | the script's variables, `name=value` on each line, without quotes of its own |
| `variable <name> <value>` | one variable that a line of `variables:` cannot hold, such as a text with a line break |
| `old <text>` | a line of an older file that the server does not know |
| `script:` | the script |

- A file in `npcs/` has exactly one NPC.
- The value of a variable begins right after the first `=` and ends with the line. Arrays are written as scripts write them.
- `latin1=yes` on a `variable` says that its value is not text but bytes, one for each character.
- A script may hold any line, also `end` and `NPCSCRIPTEND`.
- Elements the server does not know are kept in the files of `npcs/`.
- When one NPC of a level's file is damaged, the others are loaded.

**Older files.** Files that begin with `GRNPC001` or `ALPAXISPUTNPCS001` are read as before, also when somebody uploads one. The server changes them to the new format by itself: a file whenever its NPCs are saved, and the rest while the server runs, beginning a minute after its start.

- The older file is kept once in `backups/` under its own path, such as `backups/npcs/npcBank.txt`. The server never reads that folder.
- A file is replaced only when the new one, read back, holds the same. One that cannot be read or does not hold the same stays as it is, and the server's log names it.
- An older version of the server does not read the new files. To go back to one, copy the files from `backups/` over the new ones; what the NPCs saved since is not in them.

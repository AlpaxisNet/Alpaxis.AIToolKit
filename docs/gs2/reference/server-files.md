# Server files, folders and rights

What is where in the folder of a server, which files players can download, and who may read and write what.

- [The folders](#the-folders)
- [Folder configuration](#folder-configuration)
- [Two files with one name](#two-files-with-one-name)
- [Folder rights](#folder-rights)
- [Rights of the scripts](#rights-of-the-scripts)
- [New accounts](#new-accounts)
- [Word filter](#word-filter)
- [When a file is not found](#when-a-file-is-not-found)

## The folders

| Path | What it is |
| --- | --- |
| `levels/` | Everything players can get: levels, pictures, sounds, animations, [translations](translations.md) |
| `weapons/`, `scripts/`, `npcs/` | Weapons, classes and database NPCs. Change them in the RC, not in the file browser |
| `accounts/` | One file for each player. `(npcserver).txt` is the account of the scripts |
| `templates/` | `defaultaccount.txt`, what a new player starts with, and `YOURACCOUNT.txt`, the template of a staff account |
| `guilds/` | Guilds of this server only, one `guild<name>.txt` with a line `account:nickname` or `account` for each member |
| `databases/` | The SQL databases |
| `scriptfiles/` | The scripts' own folder, no right needed |
| `logs/` | What the server writes |
| `config/serveroptions.txt` | The [server options](server-options.md) |
| `config/foldersconfig.txt` | The [folder configuration](#folder-configuration) |
| `config/serverflags.txt` | The server flags |
| `config/allowedversions.txt` | The client versions that may log in; `APX` allows every one |
| `config/rules.txt` | The [word filter](#word-filter) |
| `config/servermessage.html`, `rcmessage.txt`, `rchelp.txt` | The message at login, the message in the RC, the text of `/help` |
| `config/ipbans.txt`, `pcbans.txt`, `bantypes.txt` | Bans |
| `config/adminconfig.txt` | Password for the list server, the `ai_` lines for [`askai`](server-options.md#answers-from-an-ai-service) and other secrets. **Never share it.** From the GameServer that belongs to client 7.045 scripts cannot open it |

## Folder configuration

A player's client asks for a file by its name alone. The server looks only in the folders that `config/foldersconfig.txt` names (RC: Folder Configuration). A line is a type and a path inside `levels/`:

```text
file    images/*.png
file    images/monsters/*.png
file    translations/*.po
level   levels/*.nw
head    heads/*
```

- Types: `file`, `level`, `head`, `body`, `sword`, `shield`. `sethead`, `headexists()` and the others look in the folders of their own type.
- **A line does not reach into the folders inside its folder.** Every folder of your own needs a line.
- `*` stands for any characters, `?` for one. In the name of a folder they stand for one level: `head users/*/heads/*.png`.
- Upper and lower case do not matter.
- A path may begin with `levels/`. Then the line takes both `levels/images/` and `levels/levels/images/`.
- A line cannot leave `levels/`: `../config/*` is not read, and the RC says so.
- Everything a line covers can be downloaded by every player who knows the name. Keep other files outside these folders.
- A level saved under a new name goes into the folder of the first `level` line that takes its name.

## Two files with one name

The server keeps one file for each name, without regard to case (`Door.PNG` is `door.png`). When two folders hold the same name, the file of the **later** line counts. A level at the top of `levels/` always counts before one in a folder. `/findmissing` lists such names as `duplicate` in `logs/missingfiles.txt`.

## Folder rights

The rights window of an account has a line for each folder, `r` to read and `w` to write:

```text
rw levels/images/*
r logs/*
```

- **A line covers one folder.** `rw levels/*` does not allow `levels/images/door.png`. A wildcard in the name of a folder stands for one level: `rw levels/*/*`.
- Here upper and lower case of a folder count.
- A script asks with `player.hasright("rw", "levels/images/door.png")`; the other rights are `player.hasrightflag(name)`. See [rights of an account](server-objects-player.md#rights-of-an-account).
- Some files need a right besides the folder: `config/serveroptions.txt` needs `changeoptions`, `config/foldersconfig.txt` needs `changefolderconfig`, and `adminconfig.txt`, `rules.txt` and `templates/defaultaccount.txt` need `changestaffaccounts`.

## Rights of the scripts

The [file functions](server-globals-time-files.md#file-and-folder-functions) of server scripts use the rights of the account `(npcserver)`. A new server gives it these:

```text
rw devtools/tileeditor/*
r databases/*
rw levels/*
rw levels/levels/*
rw levels/images/*
```

- Add a line for every other folder a script reads or writes.
- **The NPC-Server takes its rights when it starts.** After a change, say `/npcshutdown` and `/npcstart` in the RC.
- Without the right, reading and writing a single file goes to `scriptfiles/` instead, with no error. A file that a script saved and that is not where you look for it is there.
- `debuglog = files` in the [server options](server-options.md#miscellaneous) writes every refusal with the missing right to the console.

## New accounts

A new player starts with `templates/defaultaccount.txt`: level, place, hearts, looks, and one line `WEAPON name` for each weapon. The options `startlevel`, `startx` and `starty` replace the place. To give something to players who already exist, use `onPlayerLogin` in the Control-NPC.

A staff member needs both: the account in the option `staff`, and the rights in the account's rights window. The server writes the file of a player who is online back when it saves, so a change by hand to that file is lost: use the RC.

## Word filter

`config/rules.txt` filters chat, private messages, nicknames and messages to all. The server reads the file again when it changes; `/reloadwordfilter` does it by hand.

```text
WARNMESSAGE Please watch your language
SHOWWORDSTORC false

RULE
CHECK chat pm nick toall
MATCH badword
PRECISION 80%
WORDPOSITION start
ACTION replace tellrc
RULEEND
```

| Line | Meaning |
| --- | --- |
| `CHECK` | What to look at: `chat`, `pm`, `nick`, `toall` |
| `MATCH` | One word. `?` is any character, a lower case letter counts when it is the same, an **upper case letter must be there** |
| `PRECISION` | How much must be the same: a number of characters, or a percentage with `%`. Without the line 100% |
| `WORDPOSITION` | `full` for whole words, `start` for the start of a word, `part` for anywhere |
| `ACTION` | `replace` puts stars, `warn` puts the warning in place of the text, `tellrc` tells the RCs, `log` writes to the server's log |
| `WARNMESSAGE` | The warning, for one rule or, outside a rule, for all |

- A rule needs `CHECK`, `MATCH`, `WORDPOSITION` and `ACTION`, or it is left out without a message. The keywords are upper case.
- `jail` and `ban` are read but do nothing.
- `SHOWWORDSTORC true` tells the RCs about every match, also without `tellrc`.

## When a file is not found

1. Does a line of `config/foldersconfig.txt` name its folder, and not only the folder above?
2. Say `/find name` in the RC. If the file is new on the disk, say `/refreshfilesystem` first.
3. Is there a second file with that name? `/findmissing` tells.
4. If a script cannot read it: does `(npcserver)` have the right for that folder, and was the NPC-Server started after it got it?

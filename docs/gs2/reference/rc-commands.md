# RC commands, chat commands and staff tools

What staff can type in the chat of the Remote Control, what players can say in the game, and the scripted editors a new server comes with.

- [RC commands](#rc-commands)
- [Running an RC command from a script](#running-an-rc-command-from-a-script)
- [Commands of your own](#commands-of-your-own)
- [Chat commands of the players](#chat-commands-of-the-players)
- [Staff tools in the game](#staff-tools-in-the-game)

## RC commands

A line that starts with `/` is a command; anything else is chat to the other RCs. Arguments are separated by blanks or commas, and a part in double quotes is one argument. An unknown command gets no answer, and some commands say nothing when you lack the right. `/help` shows the lines of `config/rchelp.txt`, which can be older than the server.

"Right" is the name that `player.hasrightflag(name)` takes. A dash means any staff member with an RC. "Script" marks the commands that `sendtorc` can run.

| Command | Right | Script | What it does |
| --- | --- | --- | --- |
| `/help`, `/version`, `/credits` | - | | Texts about the server |
| `/stats` | - | | Time up, players, traffic, memory, the scripts that took the most time in the last minute and the most joined classes |
| `/memstats [full, malloc, level name, npc name]` | - | | Estimates of the memory of the server's objects |
| `/optionshelp` | - | | Every [server option](server-options.md) with what it does |
| `/playerinfo account` | - | | Id, nickname, client, level and time online of a player |
| `/clientstats account` | - | | Statistics of the player's client, as a private message |
| `/computers account` or `/computers pc:number` | `viewattributes` | | The computers of an account, or the accounts of a computer |
| `/find file` | - | | Files whose name matches, with `*` and `?` |
| `/findmissing` | `updatelevel` | | Writes the files that NPCs, scripts, animations and maps name but the server lacks, and names that exist twice, to `logs/missingfiles.txt` |
| `/open account` | `viewattributes` | | The attributes of an online player |
| `/openacc account`, `/openaccess account`, `/openprofile account` | - | | The account window, the ban window, the profile |
| `/opencomments account` | `changecomments` | | The staff comments |
| `/openrights account` | `changerights` | | The rights window |
| `/disconnect account [reason]` | `disconnectplayers` | yes | Disconnects the player |
| `/reset account` | `resetattributes` | yes | Resets the account to the default account; staff rights stay |
| `/updatelevel level[,level]` | `updatelevel` | yes | Reads levels from disk again |
| `/updatelevelall` | `updatelevel` | yes | The same for every loaded level |
| `/clearnpcs level` | `updatelevel` | yes | Deletes the NPCs that scripts put into a loaded level or gmap |
| `/reloadserver` | `changestaffaccounts` | yes | Reads the options, folder configuration, word filter, IP bans and server message again |
| `/refreshfilesystem` or `/refreshfilelist` | - | yes | Reads the list of files again |
| `/refreshservermessage`, `/reloadwordfilter`, `/reloadipbans` | - | yes | Read one file of `config/` again |
| `/reloadweapons` | - | yes | Reads `weapons/` again; a weapon whose file is gone is deleted |
| `/updateserverhq` | `changestaffaccounts` | yes | Reads `config/adminconfig.txt` again and sends it to the list server |
| `/restartserver` | `changestaffaccounts` | | Saves and restarts; every player is disconnected |
| `/updateserver` | `changestaffaccounts` | | Installs the newest server program and restarts, only on servers that update themselves |
| `/npcstart` | `NPC-Control` | | Starts the NPC-Server part again: all scripts load as at the start |
| `/npcshutdown` | `NPC-Control` | | Saves the database NPCs and stops the NPC-Server part; players stay |
| `/npckill` | `NPC-Control` | | Stops it at once and **saves nothing** |
| `/savenpcs` | `NPC-Control` | | Writes every database NPC now |
| `/scriptscan kind text` | `NPC-Control` | | Lines of scripts that hold the text. Kinds: `weapons`, `npcs`, `classes`, `levels` (with animations), `scripts` (all but levels), `all` |
| `/scripthelp text` | - | | The help of a function |

The RC program answers `/nc`, `/rchelp`, `/reconnect`, `/rc`, `/clear` and `/scripthelp2` itself.

## Running an RC command from a script

`sendtorc` with a line that starts with `/` runs the commands marked "Script". No right is asked, so check the player first.

```gs2
function onActionServerSide(command, levelname) {
  if (command != "reload" || !player.hasrightflag("updatelevel")) return;
  sendtorc("/updatelevel" SPC levelname);
}
```

A command without the mark is only shown to the RCs as text.

## Commands of your own

`/npc<command> parameters` calls `onRCChat` of the Control-NPC. The server checks no right: the script must. `player` is the RC that wrote.

```gs2
// Control-NPC;  in the RC:  /npcannounce "The event starts"
function onRCChat(command, message) {
  if (command != "announce" || !player.hasrightflag("adminmessage")) return;
  for (temp.pl : allplayers)
    if (temp.pl.isclient) temp.pl.sendpm(message);
}
```

## Chat commands of the players

The server reads these words in the chat of a player, before scripts treat them as chat. Where it has an answer, the answer replaces the player's chat. They are lower case.

| Words | What happens | Option or right |
| --- | --- | --- |
| `setnick name` | Changes the nickname, at most once in 10 seconds | |
| `sethead file`, `setbody file`, `setsword file`, `setshield file` | Changes the look, with files of the [folder configuration](server-files.md#folder-configuration) | `setheadallowed`, `setbodyallowed`, `setswordallowed`, `setshieldallowed` |
| `setskin color`, `setcoat color`, `setsleeves color`, `setshoes color`, `setbelt color` | Changes a colour of the body | `setcolorsallowed` |
| `unstick me` or `unstuck me` | Warps the player who stood still long enough; not in a jail level | `unstickmelevel`, `unstickmex`, `unstickmey`, `unstickmetime`, `jaillevels` |
| `warpto x y [level]` | Warps the player | right `warptoxy`; `warpto`, `warptoforall`, `ignorewarpto` |
| `warpto account` | Warps to a player | right `warptoplayer`; the same options |
| `summon account` | Brings a player here | right `warpplayers` |
| `update level` | Reads the level from disk again | right `updatelevel` |
| `showadmins` | Accounts with an RC open | `disableshowadmins` |
| `showguild [guild]` | Players online with that guild tag | |
| `toguild: text` | A private message to everyone online with your guild tag | |
| `showkills`, `showdeaths`, `showonlinetime` | Numbers of the player | |

Do not use these words for commands of your own, or turn the option off first.

## Tools of an editor

An editor that is connected with the RC and the NPC-Control can do two more things. Both are on by default since GameServer 1.0.89, unless their [option](server-options.md#admin-and-staff) turns them off.

- **Script debugger** (`disablescriptdebugger`): stops a server script at a line, steps through it and shows its variables. Only that run waits, as in a `sleep`; other events of the same object go on and can change `this.`. A breakpoint on a line without code moves to the next line that has some. A function that a built-in function calls and waits for cannot stop. At most 8 runs of a connection are stopped at once, each for 5 minutes, and a script has one debugger at a time. It needs the folder right `r` to the script's file.
- **Editing together** (`disableteamediting`): several staff members edit the same file or script at once and see each other's changes. A file needs the right to upload it, a script the right `NPC-Control` and the folder right `w` to its file. At most 16 people work on one file.

## Staff tools in the game

A new server has these weapons. **F11** or `/devtools` in the chat bar shows the list. `-Staff/DevTools` gives them at login to players with the right `warptoxy` and takes them from all others.

| Weapon | What it does | Also opens with | Needs |
| --- | --- | --- | --- |
| `-Staff/TileEditor` | Draws tiles: pick with the left button, paste with the right, fill, undo | `/te` | `rw` on the file of the level |
| `-Staff/NPCEditor` | Moves, edits, copies and deletes the NPCs of the level. Open it again to save | | `rw` on the file of the level |
| `-Staff/LinkEditor` | Draws and edits level links | `/linkeditor` | `rw` on the file of the level |
| `-Staff/SetShapeEditor` | Paints which parts of an image block and writes the `setshape2` script | | |
| `-Staff/ColorEffectTool` | Tries `setcoloreffect` with sliders | `/coloreffect` | |
| `-Staff/SqlExplorer` | Tables, rows and queries of the SQL databases | | right `NPC-Control` |
| `-Staff/GUIExplorer` | Lists the GUI controls of the client and their properties | `/guiexplorer` | |

- The scripts' account `(npcserver)` also needs the [folder rights](server-files.md#rights-of-the-scripts) for the level folders.
- The tile editor draws on the first tile layer only, saves the level after every paste, and on a gmap works in the level you stand in.
- To add a tool, give its weapon a public `open()` in the client part and add its name to the two lists in `-Staff/DevTools`.
- Having a weapon proves nothing: a client can trigger the server part of a weapon it does not have. Check the right in `onActionServerSide`, as these tools do.

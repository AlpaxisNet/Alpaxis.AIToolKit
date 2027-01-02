# Server options

Every option of `config/serveroptions.txt` that the server carries out, with its default. In the Remote Control it is the window Server Options; `/optionshelp` lists the options with a short text.

- [How the file works](#how-the-file-works)
- [Options scripts often need](#options-scripts-often-need)
- One table for each group: [start](#player-start-and-respawn), [customization](#player-customization), [items](#items-and-drops), [combat](#weapons-and-combat), [flags and levels](#server-flags-and-global-settings), [staff](#admin-and-staff), [guilds](#guilds), [anti-cheat](#anti-cheat-and-security), [miscellaneous](#miscellaneous), [listing and network](#server-listing-and-network), [content and files](#content-and-files), [scripts](#scripts)

## How the file works

- One option on a line: `name = value`. A line that begins with `#` is a comment, and so is the rest of a line after a `#` with a space before it.
- A list is separated by commas. `gmaps` and `database` may be on several lines, which add up.
- A change made in the RC works at once. After an edit of the file alone, say `/reloadserver`. Only `serverport`, `serverinterface`, `steamport`, `disableencryption`, `enableswagger`, `mudextension` and `mudcalltimeout` need a restart.
- Options marked **(admin)** are changed in the RC only by staff with the right `changestaffaccounts`. A server hosted by the network has some options set by the hosting.
- "Not set" means that the option has no line in the file.
- Older files may have the money options under names with `gralat` in place of `rupee`; the server reads both.
- A name that is not on this page does nothing in the server, but a script can still read it. That is the way to give a server settings of its own.

A server script reads an option as `serveroptions.<name>`, with **exactly the upper and lower case of the file**. The value is a text; scripts cannot change it, and a change arrives within a second.

```gs2
function onPlayerLogin(pl) {
  // in the file:  Event_Hosts = AccountOne,AccountTwo
  temp.hosts = serveroptions.Event_Hosts.tokenize(",");
  if (pl.account in temp.hosts) pl.addweapon("Event/Tools");
}
```

## Options scripts often need

| To | Option |
| --- | --- |
| Load a gmap | `gmaps` |
| Drop items as NPCs of your own class, or handle the drop in a script | `itemclassnpcs`, `itemdropevents` |
| Let level NPCs run with nobody near | `holdidlelevelnpcs` |
| Write script errors to a file | `logscripterrorstofile` |
| Find out why a script cannot read a file | `debuglog = files` |
| Use `requestsql` on several databases | `database` |
| Keep changed tiles after a restart | `savelevels`, `levelsautosave` |
| Handle `warpto` in a script | `ignorewarpto` |
| Give every player a weapon that cannot be deleted | `protectedweapons` |
| Raise the limits of hearts, sword and shield | `heartlimit`, `swordlimit`, `shieldlimit` |

With `itemclassnpcs` on, a dropped item becomes an NPC that joins the class `rupees`, `bombs`, `darts` or `heart`, if the server has that class. Nothing removes it but its own script or the unloading of the level.

## Player start and respawn

| Option | Default | What it does |
| --- | --- | --- |
| `apiproxyfrom` | `127.0.0.1` | Addresses of the web server in front of the staff web API, whose client address header the server believes. Separated by commas; empty trusts no one. **(admin)** |
| `baddyrespawntime` | `60` | The seconds before a killed baddy comes back. |
| `horselifetime` | `30` | The seconds a classic horse a player left stays in its level. |
| `respawntime` | `15` | The seconds before a bush, or another tile a player destroyed or lifted, grows back. |
| `startlevel` | not set | The level a new player starts in. Not set: the level of defaultaccount.txt. |
| `startx` | not set | The x, in tiles, where a new player starts. Not set: that of defaultaccount.txt. |
| `starty` | not set | The y, in tiles, where a new player starts. Not set: that of defaultaccount.txt. |
| `unstickmelevel` | `onlinestartlocal.nw` | The level a player who says "unstick me" is warped to. |
| `unstickmetime` | `30` | The seconds a player must stand still before "unstick me" works. |
| `unstickmex` | `30` | The x, in tiles, a player who says "unstick me" is warped to. |
| `unstickmey` | `30.5` | The y, in tiles, a player who says "unstick me" is warped to. |

## Player customization

| Option | Default | What it does |
| --- | --- | --- |
| `apsystem` | `true` | Whether the AP (alignment) system runs: AP rises by itself over time and a kill lowers the killer's. A respawned player has 3 hearts below 20 AP and at most 5 below 40, and a client cannot raise its hearts while its AP is below 40; with the system off none of these apply. |
| `aptime0` | `30` | The seconds one point of AP takes to come back while AP is below 20. |
| `aptime1` | `90` | The seconds one point of AP takes to come back while AP is from 20 to below 40. |
| `aptime2` | `300` | The seconds one point of AP takes to come back while AP is from 40 to below 60. |
| `aptime3` | `600` | The seconds one point of AP takes to come back while AP is from 60 to below 80. |
| `aptime4` | `1200` | The seconds one point of AP takes to come back while AP is from 80 to below 100. |
| `heartlimit` | `3` | The most full hearts a player can have (at most 20). |
| `setbodyallowed` | `true` | Whether players may change their body by chat (setbody). |
| `setcolorsallowed` | `true` | Whether players may change the colours of their body by chat (setskin, setcoat, setsleeves, setshoes, setbelt). |
| `setheadallowed` | `true` | Whether players may change their head by chat (sethead). |
| `setshieldallowed` | `true` | Whether players may change their shield by chat (setshield). |
| `setswordallowed` | `true` | Whether players may change their sword by chat (setsword). |
| `shieldlimit` | `3` | The highest shield power a player can have. |
| `swordlimit` | `3` | The highest sword power a player can have. |

## Items and drops

| Option | Default | What it does |
| --- | --- | --- |
| `baddyitems` | `false` | Whether a killed baddy leaves an item. |
| `bushitems` | `true` | Whether bushes, and the other tiles that hide items, leave an item when a player destroys them (clients from 2.1 on; older clients make their items themselves). |
| `bushitemtypes` | not set | The items a destroyed bush may leave, separated by commas (greenrupee, bluerupee, bombs, heart ...), each at the chance of its spawnrate option. Empty: none. Not set: tiledroprate percent of bushes leave a random classic item. |
| `deathitemtypes` | not set | The items a dying player may drop, separated by commas (greenrupee, bluerupee, redrupee, goldrupee, darts, bombs); what it cannot drop it keeps. Not set: all of them. |
| `disableitemdropping` | `false` | Whether players are kept from dropping their own items onto the level. |
| `dropitemsdead` | `true` | Whether a player who dies drops some of its rupees, arrows and bombs. |
| `itemclassnpcs` | `true` | Whether a dropped item becomes an NPC of the class that is named like the item (rupees, bombs, darts, heart), when the server has such a class. Off: items lie in the level. |
| `itemdropevents` | `false` | Whether a dropped item calls the Control-NPC's onItemDrop(level, x, y, itemname, z2) instead of lying in the level. `z2` is the height among the tile layers of the player who dropped it, 0 for the ground (from GameServer 1.0.239). |
| `itemdropeventsonlyforrupees` | `false` | Whether itemdropevents applies to rupees only; other items lie in the level as without it. |
| `maxdeathrupees` | `50` | The most rupees a dying player drops. |
| `mindeathrupees` | `1` | The fewest rupees a dying player drops, when it has them. |
| `spawnratebluerupee` | `2` | The chance in percent that a destroyed bush leaves a blue rupee, when bushitemtypes names bluerupee. |
| `spawnratebombs` | `5` | The chance in percent that a destroyed bush leaves bombs, when bushitemtypes names bombs. |
| `spawnratedarts` | `0` | The chance in percent that a destroyed bush leaves arrows, when bushitemtypes names darts. |
| `spawnrategoldrupee` | `0` | The chance in percent that a destroyed bush leaves a gold rupee, when bushitemtypes names goldrupee. |
| `spawnrategreenrupee` | `25` | The chance in percent that a destroyed bush leaves a green rupee, when bushitemtypes names greenrupee. |
| `spawnrateheart` | `5` | The chance in percent that a destroyed bush leaves a heart, when bushitemtypes names heart. |
| `tiledroprate` | `50` | The chance, in percent, that a destroyed bush leaves an item. |
| `vasesdrop` | `true` | Whether a vase a player breaks leaves a heart. |

## Weapons and combat

| Option | Default | What it does |
| --- | --- | --- |
| `arrowallowedtypes` | `all` | The arrow powers clients may shoot: all, or a list such as 1,2,3,4; other arrows are refused. |
| `arrowfilterlog` | `false` | Whether a refused arrow is written to logs/arrowfilter.txt. |
| `bomballowedtypes` | `all` | The bomb powers clients may put: all, or a list such as 1,2,3; other bombs are refused. |
| `bombfilterlog` | `false` | Whether a refused bomb is written to logs/bombfilter.txt. |
| `defaultweapons` | `true` | Whether players may have the classic default weapons (bomb, bow, superbomb and the others). |
| `dontchangekills` | `false` | Whether scripts are kept from changing player.kills and player.deaths (here a player's kills are not counted either). |
| `dontupdateratingd` | `false` | Whether spar results leave the players' rating and rating deviation as they are. |
| `explosionallowedtypes` | `all` | The explosion powers clients may send: all, or a list such as 1,2; other explosions are refused. |
| `explosiondisallowedinsparringzone` | `false` | Whether explosions of clients are refused in sparring zones (a level with an NPC whose script is `sparringzone`). |
| `explosiondisallowedlevels` | empty | Levels, separated by commas, in which explosions of clients are refused. |
| `explosionfilterlog` | `false` | Whether a refused explosion is written to logs/explosionfilter.txt. |
| `explosionlogdistance` | `false` | Whether an explosion refused for explosionmaxdistance is written to logs/explosionfilter.txt. |
| `explosionmaxdistance` | `0` | How far, in tiles from the player, an explosion it sends may be; farther ones are refused. 0: no limit. |
| `explosionmaxpersecond` | `0` | The most explosions a player may send in one second; more are refused. 0: no limit. |
| `explosionmaxradius` | `0` | The largest explosion radius a client may send; larger explosions are refused. 0: no limit. |
| `healswords` | `false` | Whether sword power may be negative (down to minus swordlimit): such a sword heals the player it hits. |
| `noexplosions` | `false` | Whether explosions are refused: an explosion a client sends is neither passed on to other players nor hurts NPCs. |
| `novoicechat` | `false` | Whether voice chat is refused. See [voice chat](voice-chat.md). |
| `voicerange` | `32` | The distance in tiles within which players hear a speaker (0: everyone in the level area); `player.voicerange` overrides it. |
| `voicechatlevels` | empty | The levels and gmaps voice chat works in, comma-separated, with `*` and `?` allowed; empty means everywhere. |
| `projectileallowedanis` | `all` | The animations clients' projectiles (shoot) may have: all, or a list of animations; other projectiles are refused. |
| `projectilefilterlog` | `false` | Whether a refused projectile is written to logs/projectilefilter.txt. |
| `projectilelogdistance` | `false` | Whether a projectile refused for projectilemaxdistance is written to logs/projectilefilter.txt. |
| `projectilemaxdistance` | `0` | How far, in tiles from the player, a projectile it shoots may start; farther ones are refused. 0: no limit. |
| `projectilemaxpersecond` | `0` | The most projectiles a player may shoot in one second; more are refused. 0: no limit. |
| `projectilemaxspeed` | `0` | The highest speed of clients' projectiles, as shoot takes it (tiles a step, at most 5); faster ones are refused. 0: no limit. |
| `projectilesstoponwall` | `true` | Whether a projectile the server follows stops where it meets a blocking tile, as classic arrows do. |
| `protectedweapons` | empty | Weapons, separated by commas, that a client cannot delete: the server ignores the deletion, and every player has them at login. |
| `putbombenabled` | `true` | Whether clients may put bombs (their bomb weapon and putbomb); when off, a client's bomb is refused. |
| `spamthreshold` | `20` | How many private message or voice packets of a player may be dropped for flooding within ten seconds before the RCs are told. 0 never tells them. |
| `weaponorder` | empty | Weapons, separated by commas, that are sent first at a player's login, in this order; the player's other weapons follow in the account's order. Put weapons first that others need, such as one with GUI profiles. |

## Server flags and global settings

| Option | Default | What it does |
| --- | --- | --- |
| `dontaddserverflags` | `false` | Whether scripts are kept from adding new server flags; they may still change the ones there are. The RC is not limited. |
| `holdidlelevelnpcs` | `true` | Whether the timeout and scheduled events of level NPCs wait while no player is near their level (on a gmap the 3x3 levels around the player, kept 30 seconds), then run once. `timereverywhere()` keeps one NPC running. See [timers](runtime-timers.md). |
| `kingdomseed` | empty | The kingdoms a server with no kingdom starts with, separated by commas. Empty: none. See [kingdoms](kingdoms.md). |
| `levelsautosave` | `true` | Whether updateboard2 saves its level to the level file; needs savelevels. |
| `newnpcstorage` | `false` | Whether an NPC made with `putnpc2` that sets `this.savelocally` is kept in the level's own file, and in memory only while a player is in the level. Off: it stays in memory like the others. |
| `nickname` | empty | The nickname of the NPC-Server in the player list, shown with (Server) after it. Empty: NPC-Server. |
| `savelevels` | `false` | Whether scripts' tile changes may be saved to the level files by themselves (with levelsautosave, at each updateboard2). savelevel(name) always saves. |
| `savelevelsmessage` | `true` | Whether each save of a level by a script is reported on the RC chat. |
| `sleepwhennoplayers` | `false` | Whether the NPC-Server sleeps while no player or RC is on: timers and waiting scripts wait until someone logs in. |

## Admin and staff

| Option | Default | What it does |
| --- | --- | --- |
| `allownetworkstaff` | `false` | Whether the network's super admins may log in with a Remote Control on this server, with every right. **(admin)** |
| `disablescriptdebugger` | `false` | Whether the [script debugger](rc-commands.md#tools-of-an-editor) of the NPC-Control is off. It is on by default since GameServer 1.0.89. |
| `disableshowadmins` | `false` | Whether the showadmins chat command is turned off. |
| `disableteamediting` | `false` | Whether [editing together](rc-commands.md#tools-of-an-editor) is off. It is on by default since GameServer 1.0.89. |
| `ignorewarpto` | `false` | Whether the server leaves the warpto chat command alone, as ordinary chat, so that a script can do its own. |
| `jaillevels` | `police2.apx,police4.apx` | Jail levels, separated by commas: players in them cannot leave by unstick me and can send private messages to RCs only. |
| `normaladminscanchangerupees` | `true` | Whether staff without the right to change staff accounts may change players' rupees. |
| `onlystaff` | `false` | Whether only the accounts of staff may log in. **(admin)** |
| `staff` | `(Manager),YOURACCOUNT` | The accounts that are staff, separated by commas: only they may log in with an RC, and their admin rights apply. Entries in brackets, as (Manager), only order the list. |
| `staffguilds` | see the file | The guilds, separated by commas, whose players stand in the Staff part of the player list. |
| `warpto` | `true` | Whether staff may use the warpto chat command; when not, it answers (warping is disabled). |
| `warptoforall` | `false` | Whether every player may use the warpto chat command. |

## Guilds

| Option | Default | What it does |
| --- | --- | --- |
| `allowedglobalguilds` | empty | The global guilds, separated by commas, that players may wear when globalguilds is false. |
| `disallowedglobalguilds` | empty | The global guilds, separated by commas, that players may not wear here. |
| `globalguilds` | `true` | Whether players may wear the tag of any global guild (the list server checks that they are members). |

## Anti-cheat and security

| Option | Default | What it does |
| --- | --- | --- |
| `arrowcountserverside` | `false` | Whether the server keeps players' arrow counts itself: an arrow without one is refused, each arrow takes one, and a client cannot raise its count. |
| `bombcountserverside` | `false` | Whether the server keeps players' bomb counts itself: a bomb without one is refused, each bomb takes one, and a client cannot raise its count. |
| `clientflagsonly` | `false` | Whether a client's flag writes are accepted only for names that begin with `client.`. Off, any name is accepted except those with `this.`, `clientr.` or `serverr.`. Off is for old scripts that set flags without a prefix. |
| `disablerupeelog` | `false` | Whether the rupee log is off; otherwise every pick-up of rupees is written to logs/rupeelog.txt. |
| `disconnectifnotmoved` | `false` | Whether a player who has not moved for maxnomovement seconds is disconnected. |
| `lockplayerz` | `false` | Whether a client's changes of its player's height (player.z) are refused. |
| `maxnomovement` | `1200` | The seconds without moving after which disconnectifnotmoved disconnects a player. |
| `nohidewithoutbush` | `false` | Whether players may hide only under bushes: a client's hidden flag is passed on only while its player plays the bush-hiding animation hidden. |
| `maxtriggerspersecond` | `300` | How many triggers (`triggerserver`, `triggeraction`) a client may send in a second, with bursts of three times as many. More are dropped and written to the log; `0` is no limit. |
| `disableencryption` | `false` | Turns the encryption of players' connections off, from the next start. The key is the file `config/connection.key`, made at the first start; no RC and no script can read it. |
| `triggerownedweapons` | `false` | Whether `triggerserver("gui", weapon, ...)` runs `onActionServerSide` only for a weapon the player has. Off, it reaches any weapon of the server, so scripts must check the player either way. |

## Miscellaneous

| Option | Default | What it does |
| --- | --- | --- |
| `bigmap` | empty | The classic big map: levellistfile,mapimage,defaultx,defaulty, as setmap takes it; not sent when gmaps are configured. |
| `clientsidepushpull` | `true` | Whether blocks players push or pull stay on their client, unseen by other players. |
| `database` | not set | The SQLite databases scripts reach with requestsql: name,file[,name2,file2,...]; several database= lines add up. Not set: the main database only. |
| `duplicatecanbecarried` | `false` | Whether several players may carry the same NPC at once. |
| `eventdistance` | `64` | How far, in tiles, an event at a position of a map level reaches NPCs. |
| `gmaps` | empty | The gmaps the server loads, separated by commas; several gmaps= lines add up. |
| `groupmaps` | empty | Maps of which each group of players has its own copy, separated by commas; full file names, gmaps too. |
| `logscripterrorstofile` | `false` | Whether script errors are written to logs/scripterrors.txt instead of the RC chat. |
| `minimap` | empty | The classic minimap: levellistfile,mapimage,defaultx,defaulty, as setminimap takes it. |
| `playerlisticons` | `Online,Away,DND,Eating,Hiding,No PMs,RPing,Sparring,PKing` | The statuses players may choose in the player list, separated by commas; each needs a downloadable plisticonNAME.png. |
| `profilevars` | see the file | What a player's profile shows: Label:=variable (or Label=variable) entries, separated by commas; a variable may also be a flag of the account. |
| `debuglog` | empty | The categories of the debug log in the console: `scripts`, `files`, `triggers`, `texts`, `sql`, `logins`, `packets` (separated by commas or `+`), or `all`; empty for none. `files` names every file a script was refused and the right that is missing. A server hosted by the network ignores it: its owner switches the log on in ServerHQ. **(admin)** |
| `scriptlogfunctions` | empty | Functions, separated by commas, whose calls from server scripts are written to `logs/scriptfunctionslog.txt`. Any function name is taken. |
| `sendplayertriggers` | `true` | Whether a triggeraction no server script takes is passed on to the other players in the level. |
| `syncbydistanceinside` | `false` | Whether syncdistancex and syncdistancey apply in ordinary levels too, not only on gmaps. |
| `syncdistancex` | `192` | How far, in tiles across, players and world objects are sent to a player. |
| `syncdistancey` | `192` | How far, in tiles up and down, players and world objects are sent to a player. |

## Answers from an AI service

From the GameServer that belongs to client 7.045. These lines stand in `config/adminconfig.txt`, not in `serveroptions.txt`, since the key is secret and nobody else may choose where it is sent. Scripts cannot open that file. [`askai`](server-globals-data-network.md#askailines) uses them, and a change counts from the next question on.

| Line | Default | What it does |
|---|---|---|
| `ai_address` | none | The full web address of the service, such as `https://example.com/v1/chat/completions`. A server the network hosts reaches public addresses only, another one also a model on its own machine. |
| `ai_model` | none | The name of the model. |
| `ai_key` | none | The key, sent as `Authorization: Bearer`. Leave it out for a service without one. |
| `ai_playerhour` | `30` | The most questions of a player within an hour; questions without a player share one count. `0` allows none. |
| `ai_atonce` | `4` | The most questions under way at once, up to 32. |
| `ai_timeout` | `30` | The seconds an answer may take, 1 to 120. |
| `ai_answersize` | `4000` | The most bytes of an answer a script gets, 100 to 65536; a longer one is cut. |

## Server listing and network

| Option | Default | What it does |
| --- | --- | --- |
| `description` | set your own | The server's description in the server list. **(admin)** |
| `language` | `English` | The server's language as the server list shows it. **(admin)** |
| `listip` | the network's | The address of the list server the server registers with. **(admin)** |
| `listport` | `14900` | The port of the list server the server registers with. **(admin)** |
| `localip` | `AUTO` | The server's address in its own local network, for players there whose router cannot reach the public address from inside. AUTO: the machine's own. **(admin)** |
| `maxplayers` | `128` | The most players on the server at once. **(admin)** |
| `name` | set your own | The server's name in the server list. **(admin)** |
| `proxyfrom` | empty | Addresses that may send a PROXY protocol line with the real address of a player, separated by commas. Empty trusts no one. **(admin)** |
| `serverinterface` | `AUTO` | The local address the server listens on. AUTO: all of them. |
| `serverip` | `AUTO` | The address players are given to connect to. AUTO: the address the list server sees the server at. **(admin)** |
| `serverport` | `15002` | The port the server takes players on. **(admin)** |
| `steamport` | `27015` | The Steam query UDP port. Zero requests an available port from the operating system. Takes effect on restart. **(admin)** |
| `url` | set your own | The server's web address in the server list. **(admin)** |

## Content and files

| Option | Default | What it does |
| --- | --- | --- |
| `g3dscene` | empty | The [3D map](../formats/a3d-maps.md) (`.a3d`) or older [scene](../3d/scenes-and-assets.md) given to new 3D connections. **(admin)** |
| `disable3d` | `false` | Turns off [the 3D view](../3d/scenes-and-assets.md#switching-to-the-3d-view): no client gets a 3D connection. |
| `disablevr` | `false` | Turns off [virtual reality](../3d/vr-server.md): players cannot see the 3D maps in a headset. Counts for a player from the next time the map is sent. |
| `disablevrteleport` | `false` | Players with a headset cannot [jump from place to place](../3d/vr-server.md#jumping-from-place-to-place) and walk instead, whatever they chose and whatever a map or script says. Counts for a player from the next time the map is sent. |
| `nofoldersconfig` | `false` | Whether `config/foldersconfig.txt` is ignored. The server then finds files anywhere below `levels/` and in the `sharefolder` folders. **(admin)** |
| `personaluploadmaxsize` | `20000000` | The largest file a player may upload into its personal folder, in bytes (by default the client's own limit). |
| `rcmaxuploadsize` | `150` | The largest file an RC may upload, in MB. **(admin)** |
| `personaluploadquota` | `104857600` | The most a player's personal upload folder may hold, in bytes. |
| `personaluploadtypes` | empty | The kinds of file a player may upload into its personal folder: file extensions, separated by commas. Empty: any kind (a world's scripts decide what they take). |
| `sharefolder` | empty | With `nofoldersconfig`: folders besides `levels/` the server finds files in, separated by commas. **(admin)** |
| `staffhead` | `rciconhead.png` | The head an RC's player has on the server. |
| `unloadinactiveleveltime` | `600` | Seconds an empty loaded level stays in memory before it is unloaded. |

## Scripts

| Option | Default | What it does |
| --- | --- | --- |
| `clientsidelinks` | `false` | Whether clients handle level links themselves instead of the server. Either way a link to a level this server does not have leads nowhere. |
| `clientsidesigns` | `false` | Whether clients handle level signs themselves instead of the server. |
| `compileclientscripts` | `true` | Whether the client parts of weapons and NPCs are compiled here before they are sent to clients. Keep it on: clients run compiled client code only, so with it off no client part of any script runs. |
| `enableswagger` | `false` | Whether the documentation page of the staff web API is served. Read at the start. |
| `mudcalltimeout` | `500` | The deadline in milliseconds (50 to 2000) of a call to the `mudextension`. Read at the start. |
| `mudextension` | `off` | A program beside the server that adds the functions of a MUD library: `off`, `auto` or the name of an installed one. Read at the start. **(admin)** |
| `scripthelpurl` | `https://api.gscript.dev/` | The https address of the script help document the RC command /scripthelp searches. Empty turns /scripthelp off. **(admin)** |

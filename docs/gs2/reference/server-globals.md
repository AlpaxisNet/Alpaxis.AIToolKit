# Server globals reference (Alpaxis game server)

Every global function, variable and event that a **server-side** GS2 script can use on the Alpaxis game server, with exact signatures, parameter rules, return and failure values, restrictions and edge cases. This is the reference to read before writing NPC-Server code: database NPCs, weapon server parts, level NPCs, classes.

Where an older help text or an older page of this documentation disagrees with how the server behaves, the behaviour is documented and the difference is said in the entry. Behaviour that could not be confirmed is marked **unverified**.

The member side of objects (`player.x`, `level.npcs`, `this.image`, arrays, strings, sockets, SQL requests) is in [server objects](server-objects.md). Generic language and engine material is in [functions reference](functions-reference.md) and [events reference](events-reference.md); those pages are written for the client and server together, and this page wins on the server side.

## Pages of this reference

| Page | Topics |
| --- | --- |
| [Math, strings, arrays, encoding and crypto](server-globals-math-strings.md) | Numbers and trigonometry, `int` and `random`, the `^` operator, 3D vectors, rotations, matrices and boxes, text functions, escaping, file-name helpers, lists, arrays, `findpathinarray`, Base64, hashes, ciphers, RSA |
| [Time, files, folders and levels](server-globals-time-files.md) | `timevar` and the New World calendar, `formattimestring`, `convertstringtotime`, file rules and rights, `fileexists`, `findfiles`, `deletefile`, `movefile`, `decompressfile`, level and game asset checks, gmaps, log files |
| [Players, levels, NPCs, weapons and messaging](server-globals-game.md) | The "current player" and "current level" globals, finders, `echo` and RC commands, NPC image display, guilds, word filter, ratings, poker, GS1 commands, client-only no-ops, kingdoms |
| [SQL, network, system information and debugging](server-globals-data-network.md) | `requestsql`, HTTP and curl requests, sockets, DNS, statistics, housekeeping, call stack |
| [Events, sleep and waitfor](server-globals-events.md) | Server-wide events, login and logout, Control-NPC events, per-object events, network events, suspension rules |

## How to read this reference

**Entries.** Each function is a table row: the signature, the return value, and the behaviour. A signature lists parameters in the order the code reads them. `name?` and `[name]` are optional. A trailing `...` means any number of further arguments.

**Types.**

| Word | Meaning |
| --- | --- |
| number | A decimal number. Whole numbers are numbers too. |
| text | A string. Every character stands for one byte unless the entry says UTF-8. |
| bool | `true` or `false`, which are the numbers `1` and `0`. |
| array | A script array (`{a, b}`), also a list-text such as `"a,b,c"` where the entry says so. |
| object | An engine object (player, NPC, level, request...). |
| none | The function returns nothing useful (`0`). |

**Case.** Function names, event names and built-in property names are found **without regard to case**. Variable names, member names, class names and global object names (`server`, `serveroptions`, a weapon's name) are **exact case**. A function your script defines (or a joined class defines) is found **before** a global of the same name.

**Failure values.** A function that cannot do what it was asked normally does not raise an error. It returns `false`, `0`, `-1`, an empty text or `null`, as the entry says, and sometimes writes one line to the server log. A call with a wrong number of arguments is usually ignored.

**Where it runs.** Everything here runs on the server. A function marked "current player" needs the event to have a player; a function marked "script's level" needs the script to be in a level. Without one it does nothing and returns `0`. Functions listed under client-only do nothing on the server.

**Restrictions.**

- *Files*: paths are relative to the server folder, and need the folder rights of the NPC-Server account `(npcserver)`; see [the file rules](server-globals-time-files.md#rules-every-file-function-follows).
- *Script features*: `sql`, `statistics`, `sockets`, `http` and `kingdoms` are switched on per server. A server hosted by the Alpaxis network needs its owner's approval; a server you run yourself has all of them. A function whose feature is off does nothing and fails in its documented way.
- *Staff rights*: an entry names a staff right only where the code checks one; otherwise no staff right was found checked (a script already runs with the NPC-Server's authority). The rights of an account are read with `player.hasright(rights, file)` and `player.hasrightflag(name)`, see [server-objects-player.md](server-objects-player.md).

**Rounding.** On Alpaxis the functions `floor`, `ceil` and `round` (and `Math.floor`, `Math.ceil`, `Math.round`) return `0` with no script error, and no global `sqrt` or GS2 `pow` exists. Use `int()` and the `^` operator, see [numbers](server-globals-math-strings.md#numbers).

## Argument conversion

The game server converts every argument the same way before a function sees it. This is why `findplayer(1234)` and `addweapon(5)` work, and why a missing argument is not an error.

- A **number** parameter given **text** reads the number the text means. Text that is not a number reads as `-1`. Text that starts with a number gives that number (`"12abc"` gives `12`). `"0x1f"` gives `31`. `"true"` gives `1`. An empty text and `null` give `0`.
- A **text** parameter given a **number** reads the number's text: up to 9 decimals, trailing zeros dropped, and `"0"` if the magnitude is below 0.0001.
- A **missing** argument is an empty text or `0`. Functions that care about their argument count (most "find" functions, `findplayer`, `hasright`) still check it and return their failure value.
- An **array** given to a text parameter reads as its elements joined by commas.
- An object given to a text parameter reads as its name where it has one.
- A parameter read by name (`makevar`, `waitfor`) is converted to text by the compiler first.

## Index of names

Names in lower case, alphabetical. The topic is the section of the page where the entry is. Variables and events are included. Names that exist only as members of an object are not in this list.

| Name | Kind | Topic |
| --- | --- | --- |
| `_` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `abs` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `addgmap` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `addguildmember` | function | [Guilds](server-globals-game.md#guilds) |
| `addweapon` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `aes_decrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `aes_encrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `aindexof` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `allplayers` | variable | [Game variables](server-globals-game.md#variables) |
| `allplayerscount` | variable | [Game variables](server-globals-game.md#variables) |
| `arccos` | function | [Engine math globals](server-globals-math-strings.md#engine-math-globals) |
| `arcsin` | function | [Engine math globals](server-globals-math-strings.md#engine-math-globals) |
| `arctan` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `arraylen` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `attachplayertoobj` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `base64decode` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `base64encode` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `bintohex` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `bodyexists` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `boxcontains` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `boxcontainsvector` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `boxintersect` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `boxoverlaps` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `boxscale` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `callnpc` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `callweapon` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `changeimgcolors` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `changeimgmode` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `changeimgpart` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `changeimgvis` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `changeimgzoom` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `char` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `checksum` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `clearemptyglobalvars` | function | [Housekeeping](server-globals-data-network.md#housekeeping) |
| `contains` | function | [Text](server-globals-math-strings.md#text) |
| `convertlatintoutf8` | function | [Text](server-globals-math-strings.md#text) |
| `convertstringtotime` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `converttimetostring` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `convertutf8tolatin` | function | [Text](server-globals-math-strings.md#text) |
| `copylevel` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `copystrings` | function | [Variables by path](server-globals-math-strings.md#variables-by-path) |
| `cos` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `date` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `decompressfile` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `degtorad` | function | [Engine math globals](server-globals-math-strings.md#engine-math-globals) |
| `deletefile` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `deletefolder` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `deletelevel` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `des_decrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `des_encrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `detachplayer` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `disableweapons` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `echo` | function | [Messaging and the RC](server-globals-game.md#messaging-and-the-rc) |
| `enableweapons` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `escapefilename` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `escapestring` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `escapestring2` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `escapestringkeepnewline` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `exp` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `extractfilebase` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `extractfileext` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `extractfilename` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `extractfilepath` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `fileexists` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `fileisfolder` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `filesize` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `fileupdate` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `findareanpcs` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `findfiles` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `findimg` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `findlevel` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findlevelmarkers` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findnearestplayer` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findnearestplayers` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findnpc` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findnpcbyid` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findobject` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findpathinarray` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `findplayer` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findplayer2` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findplayerbycommunityname` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findplayerbyid` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findplayersbyguild` | function | [Guilds](server-globals-game.md#guilds) |
| `findrc` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `findweapon` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `findweaponnpc` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `fiximagetransparency` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `float` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `format` | function | [Text](server-globals-math-strings.md#text) |
| `format2` | function | [Text](server-globals-math-strings.md#text) |
| `formattimestring` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `freeallresources` | function | [Housekeeping](server-globals-data-network.md#housekeeping) |
| `freezeplayer` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `freezeplayer2` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `generatezipstring` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `getangle` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `getareanpcs` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `getascii` | function | [Text](server-globals-math-strings.md#text) |
| `getboxcenter` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `getcallstack` | function | [Debugging, logging and the call stack](server-globals-data-network.md#debugging-logging-and-the-call-stack) |
| `getcallstackinfo` | function | [Debugging, logging and the call stack](server-globals-data-network.md#debugging-logging-and-the-call-stack) |
| `getdir` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `getextension` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `getfilemodtime` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `getflagkeys` | function | [Variables by path](server-globals-math-strings.md#variables-by-path) |
| `getguildnick` | function | [Guilds](server-globals-game.md#guilds) |
| `gethttprequest` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `gethttprequestforurl` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `gethttprequests` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `getimgheight` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `getimgwidth` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `getkingdomhasright` | function | [Kingdoms](kingdoms.md) |
| `getkingdomisally` | function | [Kingdoms](kingdoms.md) |
| `getkingdomisenemy` | function | [Kingdoms](kingdoms.md) |
| `getkingdomisinkingdom` | function | [Kingdoms](kingdoms.md) |
| `getkingdomismember` | function | [Kingdoms](kingdoms.md) |
| `getkingdomrankname` | function | [Kingdoms](kingdoms.md) |
| `getkingdomrankrights` | function | [Kingdoms](kingdoms.md) |
| `getkingdomranktitle` | function | [Kingdoms](kingdoms.md) |
| `getlastwebdownloadtime` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `getlastwebrequesttime` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `getmapx` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `getmapy` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `getmemorystatsobjects` | function | [Server statistics (feature statistics)](server-globals-data-network.md#server-statistics-feature-statistics) |
| `getmemoryusage` | function | [Server statistics (feature statistics)](server-globals-data-network.md#server-statistics-feature-statistics) |
| `getmemstats` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `getnearestplayer` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `getnearestplayers` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `getnpcserveruptime` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `getplayerindex` | function | [Finders and lists](server-globals-game.md#finders-and-lists) |
| `getprocesscpuusage` | function | [Server statistics (feature statistics)](server-globals-data-network.md#server-statistics-feature-statistics) |
| `getprocessuptime` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `getscriptaccessfile` | function | [Questions about files](server-globals-time-files.md#questions-about-files) |
| `getservername` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `getstringkeys` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `getutctime` | function | [Time and dates: functions](server-globals-time-files.md#functions) |
| `getwordfiltermatches` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `getwordfiltermessage` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `getwordfilternewtext` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `getz` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `gravity` | variable | [Game variables](server-globals-game.md#variables) |
| `hash_hmac` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `hasright` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `headexists` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `hextobin` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `hideimg` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `hideimgs` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `hitobjects` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `inet_aton` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `inet_ntoa` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `int` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `isipinranges` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `isnopkzone` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `isstringutf8` | function | [Text](server-globals-math-strings.md#text) |
| `kingdomadd` | function | [Kingdoms](kingdoms.md) |
| `kingdomaddally` | function | [Kingdoms](kingdoms.md) |
| `kingdomaddenemy` | function | [Kingdoms](kingdoms.md) |
| `kingdomaddmember` | function | [Kingdoms](kingdoms.md) |
| `kingdomaddrank` | function | [Kingdoms](kingdoms.md) |
| `kingdomgetkingdom` | function | [Kingdoms](kingdoms.md) |
| `kingdomjoin` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistallies` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistenemies` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistkingdoms` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistmembers` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistrankmembers` | function | [Kingdoms](kingdoms.md) |
| `kingdomlistranks` | function | [Kingdoms](kingdoms.md) |
| `kingdommessage` | function | [Kingdoms](kingdoms.md) |
| `kingdommessage2` | function | [Kingdoms](kingdoms.md) |
| `kingdomprofilekingdom` | function | [Kingdoms](kingdoms.md) |
| `kingdomprofilemember` | function | [Kingdoms](kingdoms.md) |
| `kingdomprofilerank` | function | [Kingdoms](kingdoms.md) |
| `kingdomremove` | function | [Kingdoms](kingdoms.md) |
| `kingdomremoveally` | function | [Kingdoms](kingdoms.md) |
| `kingdomremoveenemy` | function | [Kingdoms](kingdoms.md) |
| `kingdomremovemember` | function | [Kingdoms](kingdoms.md) |
| `kingdomremoverank` | function | [Kingdoms](kingdoms.md) |
| `kingdomrenamemember` | function | [Kingdoms](kingdoms.md) |
| `kingdomrenamerank` | function | [Kingdoms](kingdoms.md) |
| `kingdomsetrank` | function | [Kingdoms](kingdoms.md) |
| `kingdomsetrankparent` | function | [Kingdoms](kingdoms.md) |
| `kingdomsetrankrights` | function | [Kingdoms](kingdoms.md) |
| `kingdomsetranktitle` | function | [Kingdoms](kingdoms.md) |
| `kingdomsettitle` | function | [Kingdoms](kingdoms.md) |
| `levelexists` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `loadclass` | function | [Other system functions](server-globals-data-network.md#other-system-functions) |
| `log` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `lowercase` | function | [Text](server-globals-math-strings.md#text) |
| `makevar` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `matrixcreate` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `matrixcreatefromeuler` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `matrixmulpoint` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `matrixmultiply` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `matrixmulvector` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `max` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `md5` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `min` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `movefile` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `mudavailable` | function | [Kingdoms](kingdoms.md) |
| `n_` | function | [Text](server-globals-math-strings.md#text) |
| `noplayerkilling` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `npcs` | variable | [Game variables](server-globals-game.md#variables) |
| `nwday` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwhour` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwmin` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwmonth` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwtime` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwweek` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwweekday` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `nwyear` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `onActionPlayerOnline` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onActionProjectile` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onActionServerSide` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onAllRCChat` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onBodyChanges` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onClassLoaded` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onCompusdied` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onCreated` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onExploded` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onHeadChanges` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onInitialized` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onItemDrop` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onLevelFileUpdated` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onLoadedAccount` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onLoadedLevelNPCs` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onMovementFinished` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onNickChanges` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onNpcWarped` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerChats` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerDies` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerDrops3d` | event | [VR on the server](../3d/vr-server.md#events) |
| `onPlayerEnters` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerGrabs3d` | event | [VR on the server](../3d/vr-server.md#events) |
| `onPlayerHurt` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerKilled` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onPlayerLanguageChanges` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onPlayerLaysItem` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerLeaves` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerLogin` | event | [Login and logout events](server-globals-events.md#login-and-logout-events) |
| `onPlayerLogout` | event | [Login and logout events](server-globals-events.md#login-and-logout-events) |
| `onPlayerNickChanges` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onPlayerTouchsMe` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerTouchsOther` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onPlayerVREnd` | event | [VR on the server](../3d/vr-server.md#events) |
| `onPlayerVRStart` | event | [VR on the server](../3d/vr-server.md#events) |
| `onPM` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onRCChat` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onReceiveText` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onRemoteControlLogin` | event | [Login and logout events](server-globals-events.md#login-and-logout-events) |
| `onServerListConnect` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onServerListerConnect` | event | [Server-wide events](server-globals-events.md#server-wide-events) |
| `onServerUpdatePushed` | event | [Events of the Control-NPC only](server-globals-events.md#events-of-the-control-npc-only) |
| `onSwordChanges` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onTimeout` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onUpdateAni` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onWasHit` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onWasPelt` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onWasShot` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onWasThrown` | event | [Events raised per object](server-globals-events.md#events-raised-per-object) |
| `onwater` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `onwater2` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `onwaterpath` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `parsejson` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `pi` | variable | [Numbers](server-globals-math-strings.md#numbers) |
| `players` | variable | [Game variables](server-globals-game.md#variables) |
| `playersays` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `playersays2` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `pokereval` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `printf` | function | [Text](server-globals-math-strings.md#text) |
| `putbomb` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `putexplosion` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `putexplosion2` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `puthorse` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `putnpc` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `putnpc2` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `radtodeg` | function | [Engine math globals](server-globals-math-strings.md#engine-math-globals) |
| `random` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `randomstring` | function | [Text](server-globals-math-strings.md#text) |
| `rc4_cipher` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `regexescape` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regexmatch` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regexmatchall` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regexpos` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regexreplace` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regexsplit` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `regextest` | function | [Regular expressions](../basics/strings.md#regular-expressions) |
| `removeescapesfromfilename` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `removeguild` | function | [Guilds](server-globals-game.md#guilds) |
| `removeguildmember` | function | [Guilds](server-globals-game.md#guilds) |
| `removeweapon` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `requestcurl` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `requesthttp` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `requestsql` | function | [SQL (feature sql)](server-globals-data-network.md#sql-feature-sql) |
| `requestsql2` | function | [SQL (feature sql)](server-globals-data-network.md#sql-feature-sql) |
| `requesturl` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `resolvehost` | function | [Network functions](server-globals-data-network.md#network-functions) |
| `rotationadd` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `rotationaddeuler` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `rotationfromeuler` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `rotationsub` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `rotationtoeuler` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `rsa_decrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `rsa_encodesignature` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `rsa_encrypt` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `rsa_sign` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `rsa_verify` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `rungarbagecollector` | function | [Housekeeping](server-globals-data-network.md#housekeeping) |
| `sarraylen` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `savelevel` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `savelog` | function | [Logs](server-globals-time-files.md#logs) |
| `savelog2` | function | [Logs](server-globals-time-files.md#logs) |
| `say` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `say2` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `sendpm` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `sendrpgmessage` | function | [Messaging and the RC](server-globals-game.md#messaging-and-the-rc) |
| `sendtonc` | function | [Messaging and the RC](server-globals-game.md#messaging-and-the-rc) |
| `sendtorc` | function | [Messaging and the RC](server-globals-game.md#messaging-and-the-rc) |
| `server` | variable | [Game variables](server-globals-game.md#variables) |
| `serveroptions` | variable | [Game variables](server-globals-game.md#variables) |
| `serverr` | variable | [Game variables](server-globals-game.md#variables) |
| `serverwarp` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setani` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setarray` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `setbeltcolor` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setbody` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setcoatcolor` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setgender` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `sethead` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setlevel` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setlevel2` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setmap` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setminimap` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setplayerdir` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setplayerx` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setplayery` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `setpm` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setshield` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setshoecolor` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setshootparams` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `setskincolor` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setsleevecolor` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setsword` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `setx` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `sety` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `sha1` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `sha256` | function | [Encoding, hashes and crypto](server-globals-math-strings.md#encoding-hashes-and-crypto) |
| `shieldexists` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `shoot` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `showani` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showani2` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showimg` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showimg2` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showpoly` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showpoly2` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showtext` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `showtext2` | function | [NPC image display commands](server-globals-game.md#npc-image-display-commands) |
| `sin` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `sleep` | function | [sleep and waitfor](server-globals-events.md#sleep-and-waitfor) |
| `sqlitedefragment` | function | [SQL (feature sql)](server-globals-data-network.md#sql-feature-sql) |
| `sqliteenablefilesynchronization` | function | [SQL (feature sql)](server-globals-data-network.md#sql-feature-sql) |
| `strcmp` | function | [Text](server-globals-math-strings.md#text) |
| `strequals` | function | [Text](server-globals-math-strings.md#text) |
| `strpos` | function | [Text](server-globals-math-strings.md#text) |
| `swordexists` | function | [Levels and game assets](server-globals-time-files.md#levels-and-game-assets) |
| `tan` | function | [Engine math globals](server-globals-math-strings.md#engine-math-globals) |
| `testnpc` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `tiletype` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `timevar` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `timevar2` | variable | [Time and dates: variables](server-globals-time-files.md#variables) |
| `touchfile` | function | [Changing files](server-globals-time-files.md#changing-files) |
| `toweapons` | function | [GS1 commands that still work](server-globals-game.md#gs1-commands-that-still-work) |
| `trace` | function | [Messaging and the RC](server-globals-game.md#messaging-and-the-rc) |
| `triggeraction` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `triggerclient` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `unfreezeplayer` | function | [Functions of the current player](server-globals-game.md#functions-of-the-current-player) |
| `unset` | function | [Lists and arrays](server-globals-math-strings.md#lists-and-arrays) |
| `updateboard` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `updateboard2` | function | [Functions of the script's level](server-globals-game.md#functions-of-the-scripts-level) |
| `updateratingdeviation` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `updateratings` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |
| `uppercase` | function | [Text](server-globals-math-strings.md#text) |
| `urldecode` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `urlencode` | function | [Escaping and file-name helpers](server-globals-math-strings.md#escaping-and-file-name-helpers) |
| `vectoradd` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectorcross` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectordist` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectordot` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectorlen` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectornormalize` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectororthobasis` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectorscale` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vectorsub` | function | [3D math helpers](server-globals-math-strings.md#3d-math-helpers) |
| `vecx` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `vecy` | function | [Compiled math built-ins](server-globals-math-strings.md#compiled-math-built-ins) |
| `waitfor` | function | [sleep and waitfor](server-globals-events.md#sleep-and-waitfor) |
| `waterheight` | variable | [Game variables](server-globals-game.md#variables) |
| `wordfiltertext` | function | [Word filter, address ranges, ratings, poker](server-globals-game.md#word-filter-address-ranges-ratings-poker) |

## Not implemented on Alpaxis

Names that the NPC-Server help lists (as recorded in the game server's generated function inventory) but that the Alpaxis game server does **not** implement as a server-side global, or implements differently. A call of a missing function is logged as a missing function and returns nothing.

| Name | State on Alpaxis |
| --- | --- |
| `floor`, `ceil`, `round` (and `Math.floor`, `Math.ceil`, `Math.round`) | Return `0` with no script error. Do not use; use `int()`. |
| `sqrt(x)` | No such global. Use `x ^ 0.5`. |
| `pow(x, y)` | GS1 only; not available in GS2. Use `x ^ y`. |
| `base64urlencode`, `base64urldecode` | Not registered. Only `base64encode` and `base64decode` exist. The exact help names of the URL-safe variants were not found on this machine (unverified). |
| `setactivelanguage`, `getactivelanguage`, `getstring`, `loadtranslation` | Not implemented. `_()` returns its text because the server has no translation provider. |
| `eval`, `calljavascript` | Not implemented. |
| `compilescriptstream`, `generatescriptstream` | Not implemented. |
| `encryptpassword`, `encryptpassword2`, `passwordmatches` | Not implemented. |
| `rsa_generateprivatekey`, `rsa_getpublickey` | Not implemented. The other `rsa_` functions are. |
| `getgamesubversion`, `getlicenseexpirationtime` | Not implemented. |
| `preloadimage`, `resetimageanimation`, `allowedimageanimations`, `jpegquality` | Not implemented. |
| `addtiledef`, `addtiledef2`, `removetiledefs` | Client only: a call on the server does nothing. |
| `adddnsentry`, `requesturlasgamefile` | Not implemented. |
| `canspin`, `carries*` as globals | Not implemented as globals; the player has members of those names. |
| `loadstring`, `savestring`, `loadlines`, `savelines` as globals | They are members of any variable. A bare `loadstring(file)` is `this.loadstring(file)`: it loads into the NPC's own text and **returns nothing**. Use `temp.data.loadstring(file)`. |
| `ignoreevents`, `loadini` (members) | Not implemented. `timershow` is a client command and does nothing. |
| `freeallresources` | Registered, but does nothing. |
| Events `onPlayerShoots`, `onSwitchPlayerToObserver`, `onSwitchObserverToPlayer`, `onFileDownloaded`, `onLogMessage` | Never raised on Alpaxis. |
| Most client display, sound, input and window functions (`play`, `setfocus`, `keydown`, `screenx`, `openurl`, `triggerserver`, `wraptext`, ...) | Client only. See [client-only functions](server-globals-game.md#client-only-functions-do-nothing-on-the-server). |

## Differences from other pages of this documentation

Where another page of this repository describes a server function differently from the game server's code, the code is right on Alpaxis:

| Page | Claim | What actually happens |
| --- | --- | --- |
| [functions-reference.md](functions-reference.md), [math.md](../basics/math.md) | `randomstring(length)` returns a random alphanumeric string | `randomstring(list)` returns a random **entry of a comma list or array**. |
| [functions-reference.md](functions-reference.md) | `escapestring` escapes for MySQL | It prepares text for double quotes in script source (backslash before `"` and `\`, `'` doubled). `escapestring2` is the SQLite one. |
| [math.md](../basics/math.md), [functions-reference.md](functions-reference.md) | `sqrt(x)` and `pow(x, y)` exist | Neither exists in GS2. Use `^`. |
| [math.md](../basics/math.md) | `floor`, `ceil`, `round` are listed as rounding functions | They return `0` silently on Alpaxis. `int()` is the floor of `x + 0.0001`, so it also rounds negative values down. |
| [math.md](../basics/math.md) | `int(x)` truncates | `int(-1.5)` is `-2`: the engine floors `x + 0.0001`. |
| [functions-reference.md](functions-reference.md) | `servername` is a system variable | There is no such variable; call `getservername()`. |
| [events-reference.md](events-reference.md) | `onPlayerLogin(account, communityname)` and `onPlayerLogout(account, communityname)` take an account and a name, scope "Client (RC)" | The parameter is **one player object**. They are raised for game clients (RCs raise `onRemoteControlLogin`) and are received by database NPCs, weapons and level NPCs that have the function. |
| [advanced-features.md](advanced-features.md) | `getstringkeys` needs an object in scope; reading another player's keys needs `with (player)` | The argument is a path `object.prefix`; with no dot it reads the **player's** variables. Names come back sorted, without the prefix, skipping empty values. |
| [advanced-features.md](advanced-features.md) | `requestsql` is asynchronous; call `waitfor` before reading rows | The request is already finished when the script gets it (`completed` is always true). `waitfor` returns true at once. |

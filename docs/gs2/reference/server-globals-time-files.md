# Server globals: time, files, folders and levels

Part of the [server globals reference](server-globals.md). This page covers date and time, the New World calendar, the file and folder functions, level files and game asset checks. Read the legend and the argument conversion rules in [server-globals.md](server-globals.md#how-to-read-this-reference) first.

## Time and dates

### Variables

| Name | Type | Behaviour |
| --- | --- | --- |
| `timevar` | number | New World time: `(unix seconds - 981048814) / 5`, whole number. One unit is 5 real seconds (a "minute" of the New World calendar). Also a member of the `server` object (`server.timevar`). |
| `timevar2` | number | Unix time in seconds with a fraction. Also `server.timevar2`. |
| `nwtime` | number | `timevar % 1440`: the minute inside the New World day. |
| `nwmin` | number | `timevar % 60`. |
| `nwhour` | number | `timevar / 60 % 24`. |
| `nwday` | number | `timevar / 1440 % 28 + 1`: day of the month, 1 to 28. |
| `nwweekday` | number | `timevar / 1440 % 7 + 1`: 1 to 7. |
| `nwweek` | number | `timevar / 10080 % 40 + 1`: 1 to 40. |
| `nwmonth` | number | `timevar / 40320 % 10 + 1`: 1 to 10. |
| `nwyear` | number | `timevar / 403200 + 1000`. |

All are read-only values computed when read. The divisions are whole-number divisions.

### Functions

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `getutctime()` | number | Current Unix time in whole seconds (UTC), cast to an unsigned 32-bit number. |
| `date()` | text | Current UTC time as an ISO-style text: `yyyy-MM-ddTHH:mm:ss.fffffffK` (seven decimals and a `Z`). |
| `formattimestring(format, time)` | text | Formats `time` (Unix seconds) like the C library `strftime` in the **C locale and the server's local time zone**. Supported conversions: `a A b B h c C d D x e F g G H I j k l m M n p P r R s S t T X u U V w W y Y z Z %`. Flags `_ - 0 ^ #` and a field width are accepted; the `E` and `O` modifiers are ignored. An unknown conversion is copied as written. The result is an empty text when it would be longer than 255 characters or the time is invalid. |
| `converttimetostring(time)` | text | Like `Wed Apr  8 20:53:13 2009` (no newline, day padded with a space), in the server's time zone. |
| `convertstringtotime(format, text)` | number | `strptime` plus `mktime`: reads `text` as the `format` says, in the server's zone unless the format uses `%Z` with a zone name. Returns `0` when the text does not match. Missing fields default to the year 1900, and a two-digit `%y` below 69 means 20xx. Note the order: format first, text second. |
| `getprocessuptime()` | number | Whole seconds since the server process started. |
| `getnpcserveruptime()` | number | Deprecated alias: the same whole seconds as `getprocessuptime()`. |
| `getservername()` | text | The server's name as the server list shows it. (There is no `servername` variable.) |

```gs2
// "2026-12-16 18:30:00" in server time to a Unix timestamp
temp.t = convertstringtotime("%Y-%m-%d %H:%M:%S", "2026-12-16 18:30:00");
// and back, as text for a log line
echo(formattimestring("%Y-%m-%d %H:%M", temp.t));
```

`sleep(seconds)` and `waitfor(...)` also deal with time; they are in [server-globals-events.md](server-globals-events.md#sleep-and-waitfor).

## File and folder functions

### Rules every file function follows

- A path is **relative to the server folder**. A rooted path, a path containing `:`, an empty part, a `.` or `..` part, or a path that passes through a symbolic link is refused.
- `/` and `\` both work; `\` is turned into `/`.
- The folder `levels/` is read as the server's game files folder of that name. Before 2026-12-24 it could be called `world/`: the server renames such a folder to `levels/` when it starts, with the folder rights and the lines of `config/foldersconfig.txt` that name it. It does **not** change scripts: a path such as `"world/uploads/a.txt"` has to become `"levels/uploads/a.txt"`, and the console names the scripts that have one.
- Access is checked against the **folder rights of the NPC-Server account** (shown as `(npcserver)`): `r` to read, `w` to change. A right covers **one folder**: `rw levels/*` does not cover `levels/scripts/x.txt`. A new server gives the account rights for a few folders only, and a changed right counts after the NPC-Server starts again; see [rights of the scripts](server-files.md#rights-of-the-scripts). If the NPC-Server player does not exist, or has no right, the function fails the same way a missing file does (false, 0 or empty).
- The folder `scriptfiles/` is the script's own folder: reading and writing there needs no folder right.
- For the functions that read, write, delete, rename, copy or touch **a single file** (marked "access file" below) this rule applies: if the path has a folder and the rights allow it, that path is used; if the rights refuse it, or the name has no folder at all, the file of that name inside `scriptfiles/` is used instead. So `savelines("levels/x/y.ini")` without a right writes `scriptfiles/y.ini`, and loading the same name reads it back from there. No extension is refused.
- These functions are not the same as the `loadlines`, `savelines`, `loadstring`, `savestring` members. Those belong to the object model, see [server objects](server-objects.md).

### Questions about files

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `fileexists(name)` | bool | True when the file exists and read access is allowed. A **plain name without a folder** is looked up the way a level is found: in the game files folder, then anywhere the file index has it. |
| `fileisfolder(name)` | bool | True when it is a folder the script may read. |
| `filesize(name)` | number | Size in bytes, `0` when missing or not readable. Plain names are resolved like `fileexists`. |
| `getfilemodtime(name)` | number | Last write time in Unix seconds, `0` if missing. Plain names are resolved like `fileexists`. |
| `findfiles(pattern, flags)` | array | Files matching the pattern (`*` and `?` in the file name part). Flag `1` searches sub-folders. Only files that the script may read are listed, in ordinal (code point) order. Only the game files folder is searched (`levels/`); any other folder gives an empty array. A call that started with `levels/` gets its paths back starting with `levels/`. |
| `getscriptaccessfile(name, forwriting)` | text | The path the file functions would really use for that name (the rule above): the name itself, or `scriptfiles/<name>` when the rights refuse it (and for a plain name). An **empty text** when the path is unsafe or the script may not use it. `forwriting` true checks the `w` right, otherwise `r`. Implemented on Alpaxis. |

### Changing files

All of these return `true` on success and `false` on any refusal or I/O error.

| Signature | Behaviour |
| --- | --- |
| `deletefile(name)` | Deletes a file (access file, right `w`). |
| `deletelevel(name)` | Deletes a level or any other file in the game files folder (right `w`). The name is relative to the levels folder; one that starts with `levels/` is taken as it is. |
| `deletefolder(name)` | Deletes a folder, **only if it is empty** (right `w` on `folder/*`). |
| `movefile(from, to)` | Moves or renames a file. Both names follow the access-file rule. It **does not overwrite** an existing target. |
| `copylevel(from, to)` | Copies a level file. **Both** names are relative to the levels folder; a name that already starts with `levels/` is taken as it is: `copylevel("house.nw", "houses/house_5.nw")`. |
| `touchfile(name)` | Sets the last write time to now (access file, right `w`). |
| `fileupdate(name)` | Reloads a file the server uses and offers its new version to the players: registers the file again in the file index and raises the file-changed event (so `onLevelFileUpdated` fires). Needs read access. |
| `decompressfile(file, pattern, folder, flags)` | Unzips a zip file. `pattern` is matched against each file name **without its folders**, ignoring case. Flag `1` keeps the folders below the destination; flag `2` keeps the files' times. Without write right on the destination folder the files go to `scriptfiles/`. Entries with unsafe paths are skipped and make the call return false. Limits of the hosted server: 256 MB written and 10,000 files per call; past either limit the call stops and returns false (files already written stay). |
| `generatezipstring(array)` | Builds a zip file in memory from an array `{name1, content1, name2, content2, ...}` and returns it as a byte text. |
| `fiximagetransparency(file)` | For a **PNG** file only: every pixel with the colour of the upper-left pixel becomes transparent, and the file is rewritten as RGBA PNG. Returns true if the file was written. GIF and other types, broken files, and files the script may not write give false and are left alone. |

### Levels and game assets

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `levelexists(name)` | bool | True for a loaded level, or a file in the game files folder (or the file index) with a level extension `.nw`, `.graal`, `.zelda` or `.tmx`. The name's folders are ignored. |
| `headexists(name)`, `bodyexists(name)`, `swordexists(name)`, `shieldexists(name)` | bool | Whether the named game image exists. The name must be a plain file name (no `/`, `\`, `:`, no NUL, not `.` or `..`). |
| `getimgwidth(name)`, `getimgheight(name)` | number | Pixel size of a game image, `0` when it cannot be read. |
| `savelevel(name)` | none | Saves the level of that name to its file (a gmap level is saved without reloading it). |
| `addgmap(name)` | none | Adds a gmap (by its file name) to the server options and loads it. |
| `getmapx(level)`, `getmapy(level)` | number | Position of a level in its gmap, `-1` when the level is on no map. |
| `levelexists`, `savelevel` and the level members | | The level object model is in [server-objects-level.md](server-objects-level.md). |

### Logs

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `savelog(text)` | none | One argument: appends a line to `logs/npclog.txt`. Two arguments: the `server.savelog(file, text)` form. |
| `savelog2(file, text)` | none | Appends a line to `logs/<file>`. An empty file name writes nothing. Each line gets a `[yyyy-MM-dd HH:mm:ss]` stamp in the server's local time. Text is written byte per character (Latin-1) unless it holds a character above U+00FF, then UTF-8. |

`savelog` and `savelog2` stay inside `logs/`; a name that would leave it is refused.

## See also

- [Server globals: system, data and network](server-globals-data-network.md) for memory and CPU statistics.
- [Server objects](server-objects.md) for `server.loadstring`, `savestring` and the file members of arrays.

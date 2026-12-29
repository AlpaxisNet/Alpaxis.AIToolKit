# Client globals: sound, images, files, downloads, web, time, text and crypto

Global functions of client-side GS2 that are not about the player or the screen. Checked against the client's script machine. Index, argument rules and traps: [client globals](client-globals.md). Functions that the NPC-Server also has (strings, math, vectors, crypto, URL) are listed here with the client's behaviour; the server's version is in [server globals](server-globals.md).

## Sound and music

World positions are tiles. The listener is the main player. Sound effects obey `$pref::audio::sfxvolume` (0 turns effects off).

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `play(file)` | Plays a sound at the **middle of the current NPC**: panned by its x distance from the listener (`(x - listenerX) / 20`, clamped -1..1) and quieter with distance (volume `(100 - 1.5 * distance) / 100`, minimum 0). Without an NPC it plays centred at full volume. | none |
| `playlooped(file)` | Same, repeating until `stopsound(file)`. | none |
| `play2(file, x, y, volume)` | Plays at tile position (x, y), panned by x. `volume` is 0..1; a `volume` of **1 or more** is replaced by the distance volume computed from (x, y). | none |
| `playlooped2(file, x, y, volume)` | Same, looping. | none |
| `play3d(file, looped, position, velocity)` | 3D sound. `position` and `velocity` are texts `"x,y,z"` (the help writes `{x,y,z}`). Nothing while the effects volume is 0. | none |
| `stopsound(file)` | Stops the sound effect of that file (nothing if it is not loaded). | none |
| `stopsounds(stopLooping)` | Stops all effects; looping ones too only when `stopLooping` is `true`. | none |
| `issoundplaying(file)` | Is the effect of that file playing. | boolean |
| `setsoundpitch(file, pitch)` | Pitch factor of the effect (1 normal; useful 0.5..1.5). | none |
| `setsoundpitchbynote(file, baseNote, wantedNote)` | Pitch from two notes written like `cn2`: two letters for the tone (`an as bn cn cs dn ds en fn fs gn gs`; `s` is sharp, `n` natural) and the octave digit. Pitch = 2^((wanted - base) / 12). `baseNote` is the note the file was recorded at. Nothing if either text is not a note. | none |
| `stopmusic()`, `stopmidi()` | Stop the music (the two are the same). | none |
| `ismusicplaying()` | Is music playing. | boolean |
| `getmusicfilename()` | Playing music file, lower case, without folder; empty if none. | text |
| `setmusicvolume(left, right)` | Left and right volume of the music, 0..1. The quieter side sets the pan. | none |
| `getmusictags()` | Array of `"name=value"` lines of the stream tags (title, artist...). `0` when the music is not a stream or has no tags. | array |
| `getmusicstatus()` | Open state of the stream: `buffering`, `connecting`, `failed`, `opening`, `invalid`, `ok`; empty when there is no stream. | text |
| `musicpos`, `musiclen` (variables) | Position / length of the music; `-1` when no music player exists. | float |
| `disabledsoundeffects` (variable) | Comma-separated list of sound files that must not play. Read and write. | text |

### Voice chat

The functions below belong to the microphone and the other players' voices; the preferences are in [client variables](client-globals-variables.md#audio). How it works as a whole, with examples and the server side: [voice chat](voice-chat.md).

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `setmicrokeypressed(pressed)` | Holds (`true`) or releases (`false`) the push-to-talk key. It sends only while `$pref::audio::microactivatebyvolume` is `false`. No key does it by itself. | none |
| `getmicrogain()` | The loudest microphone level, 0..100, since the last call. `0` while the microphone is off. | integer |
| `getmicroinputdevices()` | The names of the microphones, in the order `$pref::audio::microinputdevice` numbers them from 0. | array |
| `getvoiceoutputdevices()` | The names of the sound outputs, in the order `$pref::audio::voiceoutputdevice` numbers them from 0. | array |
| `mutevoice(account, muted)` | Mutes (`true`) or unmutes (`false`) an account's voice for this player only, until the program ends. | none |
| `isvoicemuted(account)` | Whether this player muted that account with `mutevoice`. | boolean |

## Images and animations

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `getimgwidth(name)`, `getimgheight(name)` | Size in pixels. Only the file name counts (no folder, any case). `0` for an image that is not loaded/found. | integer |
| `getimgpixel(name, x, y)` | Colour of a pixel as an array of **three numbers 0..1**, from the low byte of the pixel word upward. All `0` when the pixel does not exist. The channel order is the engine's pixel order and not verified. | array |
| `isimgpixeltransparent(name, x, y)` | Is the pixel transparent. | boolean |
| `isimgrectangletransparent(name, x, y, w, h)` | Is **every** pixel of the rectangle transparent. | boolean |
| `preloadimage(name, keep)` | Loads the image now. With `keep` the image stays loaded until `freeallresources()`. | none |
| `preloadanimation(name)` | Loads an animation and its sprite images (those named directly, not by parameter) and keeps them. Nothing if the animation does not exist. | none |
| `resetimageanimation(name)` | Sets a GIF/MNG back to its first frame. | none |
| `freefileresources(name)` | Frees the image and the sound effect of that name. | none |
| `freeallresources()` | Frees all loaded images and sounds. | none |
| `findani(name)` | Loaded animation object, or `0`. | object |
| `convertlatintoutf8(text)`, `convertutf8tolatin(text)` | Convert between the client's single-byte letters and UTF-8. | text |
| `isStringUTF8(text)` | Is the text valid UTF-8. | boolean |
| `addUTF8FontRange(file, from, to)` | Gives code pages `from`..`to` a font file. Ignored when `to` is below 1 or below `from`. | none |
| `clearUTF8FontRanges()` | Forgets those ranges. | none |

The `showimg` family (images shown by an NPC or weapon) is in [client objects](client-objects.md#showing-things-on-the-screen).

## Files

Rules every file function follows (the same rules apply to `savestring`, `savelines`, `loadstring`, `loadlines` and the other file members of a variable).

### Where script files live

- A name **without a folder** in `fileexists`, `filesize` and `getfilemodtime` refers to the game's resource files (including downloaded ones and the files of packages). A name **with a folder** is a script-accessible file.
- A path needs an extension. Paths with no extension, or with the extensions `.exe .dll .sh .so .bat .cmd .com .inf .lnk .mdb .msi .ocx .pif .reg .scr .sys .app` are refused (the function returns empty / `false` / does nothing). Client 7.038 refuses more; see [restrictions](client-restrictions.md#files).
- **Reading**: `.plist` files and files whose first folder is one of `levels/ levels3d/ translations/ offline/ tileobjects/ updatepackages/ profiles/ maps/ abuse/ cocotofish/ cocotokartdata/ dinosmashdata/ minigolf/ scorched3ddata/` come from the user folder (or the data folder when the resource list knows the file there). Everything else is read from the script area.
- **Writing**: only the script area, or the folder `tileobjects/` (or the whole user folder for a script with full access).
- The **script area** is `<user folder>/scriptfiles/<escaped account name>/<folder>/<file>`. The folder part is kept only when its name is made of letters, digits and `_-/:%` (and a package extension followed by `/`); an unsafe folder name is dropped. A path whose folder is exactly `scriptfiles/` skips the account folder.

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `fileexists(name)` | Does the file exist (see above for name rules). | boolean |
| `filesize(name)` | Size in bytes. `-1` when not found or not readable by scripts. | integer |
| `getfilemodtime(name)` | Modification time (seconds since 1970, same scale as `timevar2`). `0` when not found. | unsigned |
| `getscriptaccessfile(name, forWriting)` | The real path scripts get for `name`, or empty when not allowed. | text |
| `deletefile(name)` | Deletes a file the script may write. `false` when it did not exist or is not allowed. | boolean |
| `findfiles(pattern, flags)` | Resource files matching the wildcard pattern as an array; flag `1` searches the folders below too. | array |
| `fileupdate(name)` | Asks the server for the file: if the client already has it, for a newer version; otherwise for the file. | `true` if the file was already there |
| `fileupdateignore(file)` | Tells the client to ignore the update of `file`. | none |
| `extractfilename(path)`, `extractfilepath(path)`, `extractfileext(path)` / `getextension(path)`, `extractfilebase(path)` | Split a path: file name, folder, extension, name without extension. | text |
| `escapefilename(name)`, `removeescapesfromfilename(name)` | Escape a name for a file system / undo it. | text |
| `decompressfile(file, pattern, folder, flags)` | Unpacks a zip (`.zip .wba .ods`) from the resource files into a download folder. `pattern` is a wildcard (`*` for all). Flags: `1` keep the zip's folders, `2` give files their archive times. `true` when handled, even if nothing matched. Prints `Unzipped file/pattern into folder.` to the console. | boolean |
| `uploadfile(file)` | Sends a file to the server (the scripted RC file browser must be open). A file the player dropped on the window is sent as given; anything else goes through the script file rules. Raises `onFilesUploaded` when done. Nothing while disconnected. | none |
| `selectfileforupload()` | Opens the system file dialog; raises `onSelectedFileForUpload(path)`; then call `uploadfile(path)`. | none |
| `selectfilefordownload(path)` | Opens the folder dialog for a download target. | none |
| `downloadfiletofolder(file, folder)` | Asks the server to send `file` (from the folder open in the scripted RC) and save it as the file name at the end of `folder`, inside the folder if scripts may use it. Nothing for an empty name, a forbidden folder or while disconnected. | none |

### Download state

| Name | Behaviour |
| --- | --- |
| `downloadfile` (variable) | Name of the file the server is sending; empty when not connected. |
| `lastdownloadfile` (variable) | The file the server started before the current one. |
| `downloadpos`, `downloadsize` (variables) | Bytes received / announced size of the file in transit (`0` when none). |
| `getdownloadprogress(file)` | 0..1 (0 not started, 1 finished). Falls back to the web download progress of a game file when the server is not sending it. |
| `isdownloading(file)` | Is the file being fetched from the server or the web. |
| `isdownloadingfiles()` | Any server request pending or any web request unfinished. |
| `getLastFileRequestTime()`, `getLastFileDownloadTime()` | Times (seconds) of the last file request to the game server and of the last data received. In the code the two names read the opposite internal counters: treat the pair as unverified and measure it before relying on it. |
| `getLastWebRequestTime()`, `getLastWebDownloadTime()` | Same for web servers. |
| `getpackagesdownloaded()`, `getpackagesdownloadcomplete()` | [Update packages](update-packages.md): some / all downloaded. |
| `getbasepackage()`, `getupdatepackage(name)`, `getdownloadingpackage()` | Package objects (see events `onUpdatePackageDownloaded`). |
| `getdownloadedupdatepackagesize()`, `gettotalupdatepackagesize()`, `getdownloadingpackagescount()` | Byte counts and count. |

## Web requests

All need a connection to the network; `requesturl` accepts only addresses starting with `http://` or `https://` (anything else returns `0`). Since client 7.038 addresses of the player's own computer and home network fail; see [restrictions](client-restrictions.md#web-requests).

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `requesturl(url)` | GET request. The returned `THTTPRequest` object raises `onReceiveData` when the answer arrives. See [server objects: HTTP request](server-objects-other.md). | object or `0` |
| `requesthttp(host, port, path)` | Request for `host:port/path`; made if it does not exist yet. Port `443` uses TLS. `0` when no more requests may be made. | object or `0` |
| `requesturlasgamefile(url, name, modtime, force)` | Downloads `url` and treats it like a game file named `name` (only its file name counts; `connector`, an empty name and forbidden extensions are refused and return `0`). `modtime` 0 means now. Without `force` it only downloads when the web file changed. Raises `onFileDownloaded(name, size)`. | object or `0` |
| `gethttprequest(host, port, path)`, `getHTTPRequestForURL(url)` | An existing request, or `0`. | object |
| `getHTTPRequests()` | The list of running requests. | array |
| `urlencode(text)`, `urldecode(text)` | Encode / decode a `?param` value. | text |
| `resolvehost(host)` | Dotted IPv4 of a host name. | text |
| `adddnsentry(name, ip)` | Fixes the address of a host name for the session. Since client 7.038 only in scripts of the Login server. | none |

## Time

| Name | Behaviour |
| --- | --- |
| `timevar` (variable, integer, read only) | Server time while connected (the server's value); otherwise `(utc seconds - 0x3A799DEE) / 5`. |
| `timevar2` (variable, number, read only) | Seconds as a number with fraction, from the program's timer. |
| `getutctime()` | Seconds since 1970 UTC (unsigned). Same scale as `getfilemodtime`. |
| `formattimestring(format, time)` | `strftime`-style text of `time` (seconds since 1970) in the computer's local time zone. Empty when the time is negative or beyond year 3000 or the result is longer than 255 characters. |
| `converttimetostring(time)` | `Www Mmm dd hh:mm:ss yyyy` without a newline; empty when out of range. |

## Text, arrays and objects

| Function | Parameters and behaviour | Returns |
| --- | --- | --- |
| `lowercase(text)`, `uppercase(text)` | ASCII letters only. | text |
| `strcmp(a, b)` | Case-insensitive comparison, negative / 0 / positive. | integer |
| `strequals(a, b)` | Equal after trimming blanks at both ends and ignoring case. | boolean |
| `contains(text, word)` | Does `word` occur as a **whole word** (neighbours are word delimiters), ignoring case. Empty word is never found. | boolean |
| `getascii(text)` | Code (0..255) of the first character; `0` for empty. | integer |
| `format2(format, array)` | `format()` with the values taken from the elements of an array. | text |
| `randomstring(list)` | One random entry of a comma-separated list (one trailing comma ignored); empty for an empty list. A **list**, not a length. | text |
| `escapestring(text)` | Backslash before `"` and `\`, a single quote becomes `''`, characters below 0x1E are dropped. | text |
| `escapestringkeepnewline(text)` | Same but keeps line feeds. | text |
| `aindexof(value, array)` | Position of a **number** in an array; `-1` if absent; `0` when `array` is not an array. | integer |
| `arccos(v)`, `arcsin(v)` | Radians; `0` when `v` is outside -1..1. | number |
| `degtorad(d)`, `radtodeg(r)` | Angle conversion. | number |
| `findpathinarray(grid, walk, noWalk, stop, noStop, startX, startY, maxNodes)` | Breadth-first path search in a grid held as **columns**: `grid[x][y]` holds a number. Moves are up, left, down, right. `walk` lists values a cell may have to be walked on, `noWalk` values it must not have (at least one of the two arrays must be given); `stop` / `noStop` the same for the goal cell (at least one of the two). The start cell is not tested. `maxNodes` is capped at 10000. Returns an array of `{x, y}` pairs from the start to the goal, or `0` when nothing was searched or no goal was found. Cell values are rounded down; a column that is not an array counts as `-1`. | array |
| `findobject(name)` | A global variable by name. | object or `0` |
| `isobject(name)` | Is the global variable an object (has members, array items, or is a link). | boolean |
| `getstringkeys(path)` | Names of the members of an object that start with a prefix. `path` is `object.prefix`; with no dot the object is the player. Sorted, prefix removed; empty and game-object members left out. | array or `0` |
| `getcallstack()` | Array of the call stack, innermost first. | array |
| `parsejson(var, json)` | Fills a variable from JSON. Deprecated: use `var.loadjsonfromstring(json)`. | none |
| `clearemptyglobalvars()` | Removes empty non-static global variables. | none |
| `copystrings(a, b)` | Does nothing visible. | none |
| `echo(text)`, `trace(text)` | Write `text` to the console in magenta, **only if** the main player has feature bit `0x8000` (set by default, since a player starts with features `0xFFFF`; `enablefeatures()` without that bit silences echo). | none |
| `savelog(text)` | Same as `echo` in this client (it does not write a file). `savelog2` does not exist on the client. | none |
| `sendrpgmessage(text)` | Same as `echo`. | none |

The vector, rotation, matrix and box functions (`vectoradd`, `vectorsub`, `vectorscale`, `vectornormalize`, `vectordot`, `vectorcross`, `vectordist`, `vectorlen`, `vectororthobasis`, `rotationadd`, `rotationsub`, `rotationaddeuler`, `rotationtoeuler`, `rotationfromeuler`, `matrixcreate`, `matrixcreatefromeuler`, `matrixmultiply`, `matrixmulvector`, `matrixmulpoint`, `getboxcenter`, `boxscale`, `boxcontainsvector`, `boxcontains`, `boxoverlaps`, `boxintersect`) exist on the client with the same code as on the server; see [server math, strings and vectors](server-globals-math-strings.md).

## Encoding and crypto

Same functions and results as the server's; see [server math, strings, crypto](server-globals-math-strings.md#encoding-hashes-and-crypto).

| Function | Parameters | Returns |
| --- | --- | --- |
| `base64encode(text)`, `base64decode(text)` | | text |
| `md5(text)` | MD5 as hexadecimal text. | text |
| `sha256(text)` | SHA-256 as the **32 raw bytes** (not hexadecimal). | text |
| `checksum(text)` | CRC32 number. | number |
| `des_encrypt(key, data)`, `des_decrypt(key, data)` | DES. | text |
| `rc4_cipher(key, data)` | RC4, encrypts and decrypts. | text |
| `aes_encrypt(key, iv, data)`, `aes_decrypt(key, iv, data)` | AES; `iv` is 16 bytes; `data` must be a multiple of 16 bytes or it is filled with zero bytes. | text |
| `rsa_encrypt(publicKey, data)`, `rsa_decrypt(privateKey, data)` | RSA. | text |
| `rsa_sign(privateKey, data)`, `rsa_verify(publicKey, data, signature)`, `rsa_encodesignature(sig)` | Signature (usually of a hash); `rsa_encodesignature` makes the DER form with a SHA1 container. | text / boolean |

## System and settings functions

| Function | Behaviour |
| --- | --- |
| `getmemoryusage()` | Working set in bytes. |
| `getutctime()`, `timevar`, `timevar2` | See Time. |
| `rungarbagecollector()` | Makes the script universe collect the script objects nobody refers to. Ordinary function, no arguments. |
| `loadtranslation(domain)` | See [translations](translations.md). |

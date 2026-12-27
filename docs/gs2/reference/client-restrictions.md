# What client scripts may not do

**Since client 7.038.** The scripts of a server cannot reach the player's programs, files outside the game or home network. These rules need no change in most scripts; a refused call gives no error.

## Links

`openurl(url)`, `openurl2(url, a, b)`, `opengameurl(url)` and links in texts ask the player first. The question shows the whole address and the site it leads to, and the address only opens when the player says so. The function returns at once, and a script cannot tell what the player answered.

- Only addresses that begin with `http://`, `https://`, `mailto:` or `alpaxis://` count; anything else does nothing.
- One question is open at a time. While it is, and for three seconds after a "No", further calls do nothing: open a link from a click, not from a timer.

```gs2
function Forum_Button.onAction() {
  openurl("https://example.com/forum");
}
```

## Files

- Functions that write a file, unpack an archive, download a file or open one with the system's program refuse programs, scripts and shortcuts of the system: besides `.exe`, `.bat` and the like also `.js`, `.vbs`, `.ps1`, `.url`, `.jar`, `.hta`, `.apk`, `.desktop` and similar.
- A path may not leave the folder it starts in: with `..`, a drive letter or a folder name that ends in a dot or a space it counts as empty.
- Files the server sends count by their bare name; a folder in the name is left out.

## Web requests

`requesturl` and the other web requests of a server's scripts reach public addresses only. An address on the player's own computer (`127.0.0.1`) or in the home network (`10.`, `172.16.` to `172.31.`, `192.168.`, `169.254.`) fails, also under a host name that leads there. In a browser the gateway decides instead.

## Only on the Login server

In scripts of other servers these do nothing:

- `adddnsentry`
- `new GuiAccountPasswordCtrl(...)`; the field's text no longer comes with its `onAction` either
- `setmicrokeypressed`, `setvoicerecognitionkeypressed` and writing `$pref::audio::microactivatebyvolume`, `microactivationlevel` and `voicerecognitionopen` ([Voice chat](voice-chat.md))

## Functions that look around the computer

The `adventure_` disk functions (`adventure_getfolder`, `adventure_getfilecontent`, `adventure_fileexists`, `adventure_fileisfolder`, `adventure_filesize`, `adventure_getfilemodtimeglobal`, `adventure_setfilemodtimeglobal`) work only inside the client's own folders, `adventure_getapplicationfolder(0)` to `(2)`. A path outside them is treated as if nothing were there. The functions that listed the windows of other programs (`adventure_setcheatwindows`, `adventure_getwindowlist`, `tclient_getwindowlist`, `tclient_gethavewindow`) are gone; calling one does nothing.

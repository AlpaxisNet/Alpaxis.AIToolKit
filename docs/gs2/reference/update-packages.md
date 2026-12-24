# Update packages (.gupd)

A package is a list of files that a server offers to its players. The client fetches them in one go and keeps them, so pictures, sounds and animations are there before the game needs them. Read from the code of the client and the server.

- [Quick start](#quick-start)
- [The file](#the-file)
- [Installing](#installing)
- [Package objects](#package-objects)
- [Traps](#traps)

## Quick start

1. Put the lines into `config/foldersconfig.txt`. A new server has them.

   ```text
   file packages/*.gupd
   file packages/files/*
   ```

2. Write `levels/packages/basepackage.gupd`. The client asks for this name on every server, and it names the others:

   ```text
   GRPKG001
   NAME My server
   VERSION 1
   PLATFORM any
   SUBPACKAGE world.gupd
   ```

3. Write `levels/packages/world.gupd`. The files can lie in any folder of the folder configuration, for example `levels/images/`:

   ```text
   GRPKG001
   NAME World pictures
   VERSION 1
   PLATFORM any
   MODE required
   DESCRIPTION
   The pictures of the world.
   DESCRIPTIONEND
   FILE levels/images/downloads/tree.png
   FILE levels/images/downloads/house.png
   ```

4. Install it with a weapon that every player has:

   ```gs2
   //#CLIENTSIDE
   function onPackagesDownloaded() {
     for (temp.package : getbasepackage().packages)
       if (temp.package.mode == "required" && temp.package.localversion < temp.package.version)
         temp.package.update();
   }
   ```

When a file changes, raise `VERSION` in its package. Only the files that changed are sent.

## The file

The first line is exactly `GRPKG001`. Keywords are upper case with one space after them; other lines are ignored without a message.

| Line | Meaning |
| --- | --- |
| `NAME text` | The name players see |
| `VERSION number` | Compared with the version the player has |
| `PLATFORM any` | Which client takes the lines after it. Use `any`, before the `FILE` lines |
| `MODE optional` | `optional` (default), `required` or `base`. Only an `optional` package can be uninstalled. The rest is up to the script that installs |
| `DESCRIPTION` to `DESCRIPTIONEND` | Lines of text |
| `SUBPACKAGE name.gupd` | Another package, lower case |
| `FILE path` | Where the client stores the file. The server looks for it by its **name alone** |
| `USECHECKSUM` | Compare the contents and not the time of the files. Only the bare word counts |
| `ACCOUNTS a,b` | Kept as `accounts` for scripts; the server does not check it |
| `FLAG name=value` | A variable on the package object, for scripts |

Store a file where the client would put it anyway, or it is found only on this server: heads in `levels/heads/`, `.wav` in `sounds/`, other pictures in `levels/images/downloads/`. A picture with an underscore after its second letter goes to `levels/images/<the part before the underscore>/`.

## Installing

The client fetches the lists by itself and then raises `onPackagesDownloaded`, also when a `.gupd` changes on the server. It installs nothing alone. The window "Install Packages" of the login server installs `required` packages with a new version, and `base` packages at every login. To be independent of it, use the script of the quick start.

The other [events](client-globals-events.md) are `onUpdatePackageDownloaded(package)` and `onPackagesDownloadComplete()`.

## Package objects

`getbasepackage()` and `getupdatepackage(name)` give a package:

| Member | Meaning |
| --- | --- |
| `packages` | The packages of its `SUBPACKAGE` lines |
| `mode`, `version` | As in the file |
| `localversion` | The version this player has, 0 for none |
| `update()`, `reinstall()`, `uninstall()` | Return whether it began |
| `name`, `filename`, `platform`, `parent` | Its name, its `.gupd`, its platform, the package that names it |
| `filecount`, `totalsize`, `downloadedsize` | Files and bytes |
| `lastdownloadfile`, `filetotalsize`, `filedownloadedsize` | The file on its way |
| `downloadcomplete`, `isuninstalled` | States |

All except the functions are read only.

The [functions for sizes and progress](client-globals-files-sound-net.md) are on the client page.

## Traps

- The server finds a file by its name, so two files with one name anywhere in `levels/` cannot both be in packages.
- Use only plain ASCII in the names of files.
- Without `USECHECKSUM` the **time** of the file decides. A changed file with an old time is not sent to players who have a copy.
- A package cannot bring a file that a package of the login server already lists, and no programs.
- The server reads every file of a package at each request. Keep packages with the mode `base` small.

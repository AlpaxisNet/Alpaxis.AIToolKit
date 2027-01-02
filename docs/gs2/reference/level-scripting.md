# Level scripting: spots, areas, markers, zones, marks, settings

What server and client scripts can do with [`.apx` levels](../formats/apx-levels.md), [`.apm` maps](../formats/apm-maps.md), [`.apt` tilesets](../formats/apt-tilesets.md) and [`.apa` animations](../formats/apa-animations.md).

- [Names and warps](#names-and-warps)
- [Settings of a level](#settings-of-a-level)
- [Zones of a map](#zones-of-a-map)
- [Marks on the map screen](#marks-on-the-map-screen)
- [Areas of a level](#areas-of-a-level)
- [Markers of a level](#markers-of-a-level)
- [Named NPCs](#named-npcs)
- [Roads and walls](#roads-and-walls)
- [Tileset files](#tileset-files)
- [Tile layers](#tile-layers)
- [Names of animations](#names-of-animations)
- [Animations: points and events](#animations-points-and-events)

## Names and warps

From client 7.031 and the server release that belongs to it. Only levels that are `.apx` files have these. On an older level the names belong to the script, as before: `level.isapx` and `level.findspot("door")` give nothing, so a script can ask without checking first. Always write `level.` in front; on the client `light = 0.5` alone sets a variable of the script.

| Name | Gives |
| --- | --- |
| `level.isapx` | whether the level is an `.apx`; of a map, whether it is an `.apm` |
| `level.floor` | the [floor](../formats/apm-maps.md#floors) of its `.apm` map the level is on: 0 for the ground and without floors, 1 for the one above, -1 for the one below. Read only |
| `level.findspot(name)` | the [named spot](../formats/apx-levels.md#named-spots) of that name in any case of its letters, or `null` |
| `level.findtilelayer(name)` | the [tile layer](tile-layers.md#layers-of-apx-levels) of that name, or `null`; the server can change its colour for everyone |
| `link.at` | the spot a link leads to, empty without one |

A spot has `name`, `x`, `y`, `dir` (0 up, 1 left, 2 down, 3 right, -1 when a player keeps their own) and `layer`. On a map, `x` and `y` are in the tiles of the map, as they are for NPCs.

- The server can write `x`, `y` and `dir`. Links and warps lead to the new place at once, for everyone, until the level is loaded again. The file stays as it is.
- On the client a spot is read only.
- `findspot` of a map looks in the levels that are loaded; on the client, in those the player has been sent.

A warp leads to a spot when the level's name is followed by `#` and the name of the spot. The position counts when there is no such spot:

```gs2
function onActionServerSide() {
  player.setlevel2("town.apx#front_door", 30, 12);
}

function onMoveDoor() {
  temp.door = level.findspot("front_door");
  if (temp.door != null) temp.door.x += 2;
}
```

## Settings of a level

| Name | Gives |
| --- | --- |
| `level.music` | the song that counts in the level, empty for none |
| `level.light` | its brightness, 0 to 1 |
| `level.weather` | `rain`, `snow`, `fog` or a word of your own, empty for none |

They give what the level's [settings](../formats/apx-levels.md#settings), its zone and its map say, in this order, and all three can be written:

- On the server the change reaches everyone in the level and those who come later, until the level is loaded again.
- On the client it is for that player only. It ends when the server changes something in the level.
- On a map `level` is the whole map, so they are the map's `defaults`. On the client `player.level` is the single level the player is in.
- Writing one on an older level only sets a variable of that name, which reads back as written and changes nothing in the game. The server log or the client's console says so once: `town.nw: "music" needs an .apx level`.
- Rules are not among them on the client. `level.isnopkzone` on the server still overrides `pk=` of the settings.

A thunderstorm with a weather word of its own, which the client's script sees:

```gs2
function onStorm() {
  level.weather = "storm";
  level.light = 0.5;
}

//#CLIENTSIDE
function onCreated() {
  setTimer(1);
}

function onTimeout() {
  if (level.weather == "storm" && random(0, 10) < 1) play("thunder.wav");
  setTimer(1);
}
```

## Zones of a map

| Name | Gives |
| --- | --- |
| `player.zone` | the name of the [zone](../formats/apm-maps.md#zones) the player is in, empty outside of one; on the client for the own player only |
| `level.findzone(name)` | the zone of that name in any case of its letters, or `null` |
| `onZoneChanges(oldzone, newzone)` | event for the player's weapons and the NPCs of the level when the player comes into another zone, on both sides |

A zone has `name`, `music`, `light` and `weather`. The server can write all four, for everyone on the map. The client can write all but `name`, for its own player.

The event also comes when the player enters a map inside a zone, with an empty `oldzone`, and when they leave the last one, with an empty `newzone`. Renaming a zone raises it for the players in it.

```gs2
function onZoneChanges(oldzone, newzone) {
  if (newzone == "Dark Forest") {
    temp.zone = level.findzone(newzone);
    temp.zone.weather = "fog";
  }
}
```

## Marks on the map screen

| Name | Gives |
| --- | --- |
| `level.marks` | an array of the [marks](../formats/apm-maps.md#marks-on-the-map-screen) on the map screen, empty for a level that is on no `.apm` map |
| `level.findmark(name)` | the mark of that name in any case of its letters, or `null` |
| `level.addmark(name, x, y, icon)` | adds a mark and gives it. `icon` can be left out for the usual pin |
| `level.removemark(mark)` | takes a mark away; `true` when the map had it |

A mark has `name`, `x`, `y`, `icon` and `visible`. `x` and `y` are in the tiles of the map, like the `x` and `y` of a player on it.

- What the server changes reaches everyone on the map and those who come later, until the map is loaded again. The file stays as it is. Clients are told nothing of a mark with `visible = false`.
- A client can add marks for its own player, and change and remove those. They stay until the player leaves the server. Of the server's marks it can only change `visible`.
- When the server changes a mark that a client has hidden, the client shows it again.

A quest that shows its place on the map of one player:

```gs2
//#CLIENTSIDE
function onQuestStarts(x, y) {
  this.goal = level.addmark("Lost ring", x, y, "quest.png");
}

function onQuestEnds() {
  level.removemark(this.goal);
}
```

## Areas of a level

| Name | Gives |
| --- | --- |
| `level.findarea(name)` | the [named area](../formats/apx-levels.md#named-areas) of that name in any case of its letters, or `null` |
| `player.areas` | an array of the areas the player is in, empty outside of all; on the client for the own player only |
| `onPlayerEntersArea(area)` | event for the player's weapons and the NPCs of the area's level when the player comes into an area, on both sides |
| `onPlayerLeavesArea(area)` | the same when they leave it |

An area has `name`, `x`, `y`, `width`, `height`, `z2` and `active`. On a map, `x` and `y` are in the tiles of the map.

- The server can write all but `name`. The change reaches everyone in the level and those who come later, until the level is loaded again. The file stays as it is.
- An area with `active = false` has nobody in it: whoever was inside leaves it, and comes in again when it is switched on.
- `z2` is the height among the [tile layers](tile-layers.md#links-and-npcs-on-a-layer) at which the area counts, a whole number from 0 to 200, or -1 for none: then it counts at every height. Only players whose `player.z2` is the same are in an area with a `z2`. So a change of `player.z2` or of the area's `z2` can bring a player into it or out of it, with the same events. Writing -1 takes it away. Client 7.048 and GameServer 1.0.239 or newer.
- On the client an area is read only.
- A player who leaves the level or the server leaves its areas too, with the event on the server. On the client the events are for the own player only.
- `findarea` of a map looks in the levels that are loaded; on the client, in those the player has been sent.
- `player.areas` is already up to date when an event comes. When a player enters two areas at once, both are in it in the first event.

A shop that closes, and says so to those who are still in it:

```gs2
function onCloseShop() {
  temp.shop = level.findarea("shop");
  if (temp.shop != null) temp.shop.active = false;
}

function onPlayerLeavesArea(area) {
  if (area.name == "shop" && !area.active) player.chat = "The shop is closed.";
}
```

## Markers of a level

Server side only, from GameServer 1.0.171. The [markers](../formats/apx-levels.md#markers) of `.apx` levels. Clients get nothing of them, so there are no client functions: send a player what they may know.

| Name | Gives |
| --- | --- |
| `level.findmarkers(type)` | an array of the level's markers of that type, in the order of the file; without a type all of them; empty without any |
| `level.findmarkersat(x, y, type)` | the markers at a position: rectangles that hold it and points in the same tile. `type` can be left out |
| `findlevelmarkers(file, type)` | the markers of an `.apx` level or `.apm` map by its file name, without loading it. `type` can be left out. `null` without such a file |

A marker has `type`, `name`, `x`, `y`, `width`, `height` (both 0 for a point), `layer` and your own values as members, which are texts. `marker.data` holds your values alone, so one named like another member is found there: `marker.data.data`.

- Types are found in any case of their letters.
- On a map, `x` and `y` are in the tiles of the map. `findmarkers` of a map looks in the levels that are loaded, `findlevelmarkers` of an `.apm` in all of its levels. `findmarkersat` in a level of a map also finds the markers of the map's other loaded levels.
- `findlevelmarkers` reads the file at every call. Keep its answer when you need it often.
- Every call makes new objects. Changing one changes neither the level nor its file.

```gs2
function onSpawnMonsters() {
  for (temp.m: level.findmarkers("monster_spawn")) {
    if (level.findmarkersat(temp.m.x, temp.m.y, "nobugspawn").size() > 0) continue;
    temp.kinds = temp.m.monsters.tokenize(",");
    for (temp.i = 0; temp.i < temp.m.max; temp.i++) putnpc2(temp.m.x, temp.m.y, "join(\"" @ temp.kinds[int(random(0, temp.kinds.size()))] @ "\");");
  }
}
```

## Named NPCs

Server side. `level.findnpc(name)` gives the NPC that the level's file [gives this name](../formats/apx-levels.md#names-and-classes-of-npcs), in any case of its letters, or `null`:

```gs2
function onOpenGate() {
  temp.guard = level.findnpc("guard");
  if (temp.guard != null) temp.guard.chat = "Come in.";
}
```

- On a map it looks in the levels that are loaded, and the first one with such an NPC counts. `findlevel("town.apx").findnpc("guard")` asks one level.
- The function `findnpc(name)` without a level finds database NPCs only.
- In the NPC's own script `this.name` is the name from the file.

## Roads and walls

From client 7.045 and GameServer 1.0.179. `level.findstructure(name)`, `level.structures`, `level.structureat(x, y, z)`, `level.heightat(x, y, z)`, `level.isblockedat(x, y, z)` and `player.structure` read the roads, bridges and walls of a level or map on both sides. The server can also change, add and remove them. See [Roads and walls in scripts](roads-and-walls.md).

## Tileset files

| Name | Does |
| --- | --- |
| `loadtiledef(file, levelstart)` | gives all `.apx` levels whose names begin with `levelstart` a [tileset file](../formats/apt-tilesets.md), such as `valley.apt`; `""` means all of them |
| `removetiledefs(levelstart)` | takes back what `loadtiledef` gave levels whose names begin so; `""` means everything. On the client also what `addtiledef` and `addtiledef2` set |
| `level.tileset` | the name of the tileset file or picture that counts for the level: the one a script loaded, its own or its map's. Empty without any of them, also when `addtiledef` sets a picture. Read only |
| `level.tiletypename(x, y)` | the name of the type of the tile there on the first layer: `mud`, when the tileset file defines such a type, or `water`. `tiletype(x, y)` still gives the number, for `mud` that of the built-in type it is like |

- On the server the two functions count for everyone, also for players who come later, until `removetiledefs` or the end of the server. On the client they count for its own player.
- The loaded file goes before the `tileset` line of the level and of its map. Of several that fit, the one with the longest `levelstart` counts.
- `loadtiledef` changes nothing on an older level. The server log or the client's console says so once: `town.nw: "loadtiledef" needs an .apx level`. Such levels keep `addtiledef`.

A valley that is covered in snow for a while, with the same tiles in another picture:

```gs2
function onWinter() {
  loadtiledef("valley_winter.apt", "valley_");
}

function onSpring() {
  removetiledefs("valley_");
}
```

A sound for walking through mud:

```gs2
//#CLIENTSIDE
function onCreated() {
  setTimer(0.4);
}

function onTimeout() {
  if (player.ani == "walk" && player.level.tiletypename(player.x + 1.5, player.y + 2) == "mud") play("mud.wav");
  setTimer(0.4);
}
```

## Tile layers

`level.findtilelayer(name)` and the look of a layer are in [Tile layers](tile-layers.md#layers-of-apx-levels).

## Names of animations

From client 7.031 and the server release that belongs to it. Every function and property that takes the name of an animation takes it with its ending or without one: `setani`, `showani`, `showani2`, `replaceani`, `setcharani`, `.ani` and all others. These two lines do the same:

```gs2
setani("walk", "");
setani("walk.apa", "");
```

- The animation is played from `walk.apa`. How files in the older format are found is in [The Alpaxis formats](../formats/alpaxis-formats.md#animations).
- `player.ani` reads as the bare name, `walk`.
- Text that may also name a picture needs the ending: `player.attr[1] = "sparkle.apa,3"`.
- Levels and maps are always named with their own ending: `town.apx` and `town.nw` are two levels.

The formats `.apx`, `.apa`, `.apm` and `.apt` are described in [The Alpaxis formats](../formats/alpaxis-formats.md).

## Animations: points and events

Client side. Points and events of [`.apa` animations](../formats/apa-animations.md#frames).

### anipoint(name)

Client side. Where a named point of the animation is now that a player, an NPC or an image plays: an object with `x` and `y` in tiles, in the same place as the `x` and `y` of the player or NPC. Both follow the direction and, in an animation with `smooth`, slide with the picture. `null` when no frame up to the one that is shown has the point. Changing `x` or `y` changes nothing.

```gs2
//#CLIENTSIDE
function onTimeout() {
  temp.hand = player.anipoint("hand");
  if (temp.hand != null) {
    with (findimg(200)) {
      image = "torch.png";
      x = temp.hand.x;
      y = temp.hand.y;
    }
  }
  setTimer(0.05);
}
```

A player or NPC with a height (`z`) is drawn that much higher than the point says.

### onAniEvent(event)

Client side. Called at the moment a frame with an `event` begins; `event` is its name. It reaches the script of the animation itself, the NPC that plays the animation, and, for the player's own animations, the player's weapons. An animation that loops calls it in every round.

```gs2
//#CLIENTSIDE
function onAniEvent(event) {
  if (event == "step") {
    play("steps.wav");
  }
}
```

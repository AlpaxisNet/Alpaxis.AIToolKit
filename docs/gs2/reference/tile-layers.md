# Tile layers

> The members `z2` of a layer and of a player are Alpaxis additions (client 7.0.1.8 and 7.0.1.9). `blocks`, `onwall`, and the `z2` of links, NPCs and areas are from client 7.048.

A level can have several layers of tiles, drawn one over the other. Scripts reach them as `level.tilelayers[n]`; `level.tilelayercount` is how many there are. Layer 0 is the ground.

- On a gmap, the gmap's own layers come first in the list.
- In a script with a level, a bare `tilelayers` or `tilelayercount` is the level's.
- An empty cell of an upper layer is really empty: what is under it shows through and it blocks nothing.

## Members of a layer (client side)

| Member | Kind | Meaning |
| --- | --- | --- |
| `x`, `y` | read, write | Moves the drawn layer, in tiles. |
| `z` | read, write | Moves the drawn layer up by this many tiles. A layer above `0` no longer blocks movement or light, and neither do the layers after it. It does **not** change the draw order. |
| `z2` | read, write | Above `0` the layer is drawn **over the players and NPCs**, but under names, chat and images shown over the player. Its tiles stay where they are and stop neither movement nor light, except for a player with the same `z2` (below). |
| `red`, `green`, `blue`, `alpha` | read, write | Colour and opacity, `0` to `1`. |
| `shader` | read, write | A [shader](client-shaders.md#tile-layers) the tiles are drawn with. From client 7.045. |
| `offset` | read, write | `x`, `y` and `z` as one text. |
| `layerindex` | read | The layer's number. |
| `tiles[x, y]` | read, write | The tile number at a position (**x first**). |
| `blocks` | read, write | `false`: the blocking tiles of the layer stop neither movement nor light, and the layer is drawn where it always was. From client 7.048. |
| `dontblock()`, `blockagain()` | functions | Set `blocks` to `false` and back to `true`. From client 7.048. |
| `onwall(x, y)`, `onwall2(x, y, width, height)` | functions | Whether a blocking tile of this layer alone is at that place, or in that rectangle. From client 7.048. |
| `updateboard(x, y, width, height)` | function | Applies and sends the changed tiles of a rectangle. |

Layers over the players are drawn from the lowest `z2` to the highest; layers with the same `z2` in the order of their numbers.

These settings belong to the client that sets them: other players do not get them, and they are gone when a level is loaded. Set them again in `onPlayerEnters`.

```gs2
//#CLIENTSIDE
// Draw layer 2 over the player on every level.
function onPlayerEnters() {
  if (tilelayers[2] != null)
    tilelayers[2].z2 = 1;
}
```

A roof that fades while the player stands under it:

```gs2
//#CLIENTSIDE
function onPlayerEnters() {
  tilelayers[1].z2 = 1;
  setTimer(0.05);
}

function onTimeOut() {
  temp.inside = player.x in |20, 30| && player.y in |10, 18|;
  tilelayers[1].alpha = temp.inside ? 0.3 : 1;
  setTimer(0.05);
}
```

## Walk through a layer, and ask one layer for walls

Walk through the bushes of layer 1, which stay under the player, while a potion works:

```gs2
//#CLIENTSIDE
function onDrinkPotion() {
  tilelayers[1].dontblock();
  scheduleevent(10, "onPotionEnds");
}

function onPotionEnds() {
  tilelayers[1].blockagain();
}
```

Ask one layer for walls, here whether a fence of layer 1 is right in front of the player:

```gs2
//#CLIENTSIDE
function onPlayerTouchsMe() {
  temp.ahead = tilelayers[1].onwall2(player.x + 0.5 + vecx(player.dir), player.y + 1 + vecy(player.dir), 2, 2);
  if (temp.ahead) player.chat = "A fence!";
}
```

- `onwall` and `onwall2` of a layer count only its own tiles of the types 4, 20, 21 and 22: no NPCs, chests or players, and nothing of other layers. The height of the layer (`z`, `z2`) makes no difference.
- They give `false` while the layer does not block (`blocks = false`, `dontblock()`). Where there is no tile, and beyond the edge, only layer 0 counts as wall.
- The positions are those of the layer's `tiles`: of the map for a layer of a map, of the level for a layer of one level.
- Only the types that block stop counting: 4, 20, 21 and 22. Water, lava, swamp, chairs, lower halves of beds and the walking speed of the layer work as before, and `tiletype(x, y)` still gives the type of the tile.
- What another layer has at the same place still blocks. With `dontblock()` on layer 0 the players also cross places without a tile, but not the edge of the level.
- `z` and `z2` of a layer count as before: a layer over the players blocks nobody on the ground either way.

## Putting a player among the layers: `player.z2`

`player.z2` is the height level of a player, a whole number from `0` to `200` (other values are rounded and kept in that range).

| `player.z2` | Drawing | Walls |
| --- | --- | --- |
| `0` (default) | under every layer whose `z2` is above 0 | the ground layers block as usual |
| above `0` | over every layer whose `z2` is **not above** it | only the tiles of the layers whose `z2` **equals** it block |

From client 7.048 chairs, beds, water, lava and swamp follow the same rule as walls, see [On which layer](../formats/apt-tilesets.md#types-of-tiles).

Set it on your own player. The other players receive it, so they see you over or under the layers too (they need the layer's `z2` set on their own client, as every client running the same script has).

Raise it when the player climbs onto a layer, lower it when they come down. In an NPC placed on the stairs:

```gs2
//#CLIENTSIDE
function onPlayerEnters() {
  tilelayers[1].z2 = 1;          // the bridge
}

function onPlayerTouchsMe() {
  player.z2 = 1 - player.z2;     // up on the bridge, or back down
}
```

## Links and NPCs on a layer

Without a `z2` a link works and an NPC meets players at every height. With one (client 7.048 and the GameServer that belongs to it) they are only there for players whose `player.z2` is exactly the same, where 0 means the ground:

- A link with a `z2` takes only those players along.
- An NPC with a `z2` blocks and is touched, grabbed and hit only by those players, and it is drawn among the layers as a player with that `z2` is.

A bridge over a road, in an [`.apx` level](../formats/apx-levels.md) whose layer 1 has `above=1`. The house is entered only from the bridge, the guard stands on it, and the merchant below is not in the way of those who cross:

```
link x=40 y=20 width=1 height=3 to="house.apx" newx=30 newy=50 z2=1
npc guard x=34 y=20 image=guard.png class=npc_guard z2=1
npc merchant x=32 y=20 image=merchant.png class=npc_merchant z2=0
```

Thrown pots and bushes, arrows, shots, bombs, explosions and laid or dropped items such as hearts are drawn at the height of the player or NPC they come from, without a setting. They still hit and can be picked up at every height.

Where the server makes drops into NPCs (`itemclassnpcs`), such an NPC gets the height as its `z2`. Where it raises `onItemDrop(level, x, y, item, z2)` in the Control-NPC (`itemdropevents`), the height is the last parameter.

The NPCs on the stairs that change `player.z2` have no `z2` of their own, so that they meet players on both heights.

Scripts read and change it as `z2` of the NPC or the link, on both sides. On the client it changes for that player alone. On the server an NPC changes for everyone at once; a link that is changed there reaches players when the level is loaded for them again. It is a whole number from 0 to 200, and -1 for none; writing -1 takes it away again:

```gs2
function onLowerBridge() {
  this.z2 = 0;
}
```

[Areas](../formats/apx-levels.md#named-areas) follow the same rule (client 7.048 and GameServer 1.0.239): without a `z2` an area counts at every height, and with one a player is in it only while the middle of the body is inside and `player.z2` is the same. Here one area is on the bridge and one is on the road below it:

```
area bridge x=30 y=19 width=12 height=4 z2=1
area road x=30 y=19 width=12 height=4 z2=0
```

A player who climbs up or down inside the rectangle enters the one area and leaves the other. `onPlayerEntersArea` and `onPlayerLeavesArea` come as when the player walks in or out, and `player.areas` is up to date, on both sides:

```gs2
function onPlayerEntersArea(area) {
  if (area.name == "bridge") player.chat = "What a view!";
}
```

Scripts read it as `z2` of the area, -1 for none. The server can change it, also to -1, for everyone at once and until the level is loaded again. On the client it is read only, as everything of an [area](level-scripting.md#areas-of-a-level).

## Layers of .apx levels

In an [`.apx` level](../formats/apx-levels.md#names-and-looks-of-layers) the file can give a layer a name, a colour, an opacity, a height and `blocks=no`, and the server can change them for everyone. From client 7.031 and the server release that belongs to it.

| Name | Gives |
|---|---|
| `level.findtilelayer(name)` | The layer of that name in any case of its letters, or `null`; on both sides. |
| `name` of a layer | Its name (read only), empty for none. |
| `red`, `green`, `blue`, `alpha`, `z2` on the server | How the layer looks for everyone. Writing one changes it for the players in the level and for those who come later, until the level is loaded again. |
| `blocks`, `dontblock()`, `blockagain()` on the server | Whether the blocking tiles of the layer stop players, NPCs, shots and light, for everyone and as long as the colours. From client 7.048. |
| `onwall(x, y)`, `onwall2(x, y, width, height)` of a layer on the server | Whether tiles of that layer block there, as on the client. On levels of every format. |

The tiles of these levels can be [turned](../formats/apx-levels.md#turned-tiles). A turned tile has 4096 added to its number for each step of its turn (1 mirrored left to right, 2 mirrored top to bottom, 4 a quarter clockwise, and sums of them), in `tiles[x, y]` of the level and of its layers, on both sides:

```gs2
temp.place = level.tiles[12, 7] % 4096;
temp.turn = int(level.tiles[12, 7] / 4096);
level.tiles[13, 7] = temp.place + 1 * 4096;  // the same tile, mirrored
```

A roof that everyone sees glow in the evening, on the server:

```gs2
function onSunset() {
  temp.roofs = level.findtilelayer("roofs");
  if (temp.roofs == null) return;
  temp.roofs.green = 0.7;
  temp.roofs.blue = 0.5;
}
```

A gate on layer 1 that opens for everyone for five seconds, on the server:

```gs2
function onOpenGate() {
  level.tilelayers[1].dontblock();
  scheduleevent(5, "onCloseGate");
}

function onCloseGate() {
  level.tilelayers[1].blockagain();
}
```

Walls of the server itself (`onwall` of the level, moving NPCs, its shots) come from layer 0 alone, so there `dontblock()` on a higher layer changes only what the clients do. A script that needs the walls of a higher layer asks it: `level.tilelayers[1].onwall(x, y)`.

- The later change counts. When the server changes `green`, a client keeps the `alpha` its own script has set.
- On a map `level` is the whole map. `level.tilelayers[1]` then changes layer 1 on all its levels at once, on the server only on an `.apm` map. Colour and opacity of the map and of the level are multiplied, and a layer blocks only when neither of the two says it does not.
- `findtilelayer` of a map looks in the levels that are loaded and gives the layer of one level: on the client first of the level the player is in, on the server of the first one on the map. `findlevel("town_b.apx").findtilelayer("roofs")` asks one level.
- On older levels `findtilelayer` finds nothing, and `name` of a layer is a variable of the script, as before. What a server script writes to a layer there stays with the script as before, and the server log says once: `town.nw: "tilelayers.red" needs an .apx level`.

## Server side

On levels other than `.apx`, a server script reads and changes the tiles of a layer and sends them with `updateboard`; the drawing members (`x`, `y`, `z`, `offset`, the colours) are only kept for the script there. See [Server objects: level](server-objects-level.md#tile-layers).

## See also

- [Client objects: the level](client-objects.md#the-level-tserverlevel-level)
- [Shaders and lights](client-shaders.md)
- Level files: [.apx](../formats/apx-levels.md), [.nw](../formats/nw-levels.md)

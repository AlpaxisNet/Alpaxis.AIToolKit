# Tile layers

> The members `z2` of a layer and of a player are Alpaxis additions (client 7.0.1.8 and 7.0.1.9).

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

## Layers of .apx levels

In an [`.apx` level](../formats/apx-levels.md#names-and-looks-of-layers) the file can give a layer a name, a colour, an opacity and a height, and the server can change them for everyone. From client 7.031 and the server release that belongs to it.

| Name | Gives |
|---|---|
| `level.findtilelayer(name)` | The layer of that name in any case of its letters, or `null`; on both sides. |
| `name` of a layer | Its name (read only), empty for none. |
| `red`, `green`, `blue`, `alpha`, `z2` on the server | How the layer looks for everyone. Writing one changes it for the players in the level and for those who come later, until the level is loaded again. |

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

- The later change counts. When the server changes `green`, a client keeps the `alpha` its own script has set.
- On a map `level` is the whole map. `level.tilelayers[1]` then changes layer 1 on all its levels at once, on the server only on an `.apm` map. Colour and opacity of the map and of the level are multiplied.
- `findtilelayer` of a map looks in the levels that are loaded and gives the layer of one level: on the client first of the level the player is in, on the server of the first one on the map. `findlevel("town_b.apx").findtilelayer("roofs")` asks one level.
- On older levels `findtilelayer` finds nothing, and `name` of a layer is a variable of the script, as before. What a server script writes to a layer there stays with the script as before, and the server log says once: `town.nw: "tilelayers.red" needs an .apx level`.

## Server side

On levels other than `.apx`, a server script reads and changes the tiles of a layer and sends them with `updateboard`; the drawing members (`x`, `y`, `z`, `offset`, the colours) are only kept for the script there. See [Server objects: level](server-objects-level.md#tile-layers).

## See also

- [Client objects: the level](client-objects.md#the-level-tserverlevel-level)
- [Shaders and lights](client-shaders.md)
- Level files: [.apx](../formats/apx-levels.md), [.nw](../formats/nw-levels.md)

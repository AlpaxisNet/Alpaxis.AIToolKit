# VR: players with a headset (server)

Players with a headset see the 3D maps of a server in virtual reality, and everybody near them sees their head turn and their arms move. No script is needed for it. This page is the server side; [VR](vr-client.md) has the client side.

## Contents

- [Turning it off](#turning-it-off)
- [Jumping from place to place](#jumping-from-place-to-place)
- [What others see](#what-others-see)
- [Scripts](#scripts)
- [Taking parts](#taking-parts)
- [Events](#events)

## Turning it off

VR is on. The server option `disablevr = true` turns it off for all maps of the server ([server options](../reference/server-options.md)). It counts for a player from the next time the map is sent, so usually from the next visit.

## Jumping from place to place

Players with a headset can choose to get around by jumps instead of walking, which also takes them over gaps and low walls. Where that is an advantage, turn it off; they walk with the stick then, whatever they chose:

| Where | What |
| --- | --- |
| server option `disablevrteleport = true` | no player, in no map |
| `settings vrteleport=no` in a [map](../formats/a3d-maps.md#other-elements) | no player in this map |
| `player.vrteleport3d(false)` | not this player, until the player leaves the map or `player.vrteleport3d()` makes it as the map says again |

`player.vrteleport3d(true)` allows it to one player in a map with `vrteleport=no`. The server option counts more than all of them. An invisible box around a race track that takes the jumps away, client 7.048 and later:

```
box track size=60,60,10 at=0,0,5 solid=no visible=no:
	function onPlayerEnter3d() {
	  player.vrteleport3d(false);
	}
	function onPlayerLeave3d() {
	  player.vrteleport3d();
	}
end
```

## What others see

The head of the character looks where the player looks, and its hands are where the player's hands are, also while it walks or sits. Parts that hang on `right_hand`, `left_hand` or `head` follow. The model needs the bones for it: `head`, and for each arm the upper arm, the lower arm and the hand ([bones](map-players.md#things-in-the-hand)). A model without them walks as always.

Players within 60 meters see it. Within 20 meters the hands are sent up to 20 times a second, farther away up to 7 times. The players who watch need client 7.048 or newer; older clients see the character without it.

## Scripts

| Script | What it does |
| --- | --- |
| `player.vractive` | whether the player sees the map in a headset now. Read only |
| `player.vrhead()` | where the head is: an object with `x`, `y`, `z`, `turnx`, `turny` and `turnz`; `null` without a headset |
| `player.vrhand("right")` | where a hand is, `"left"` or 0, `"right"` or 1, as `vrhead()` gives it; `null` while the headset does not know |

Places are in the map, in meters, and turns in degrees. Without a turn a head or hand looks along Y.

The client sends these places and can say anything that is within 3 meters of its character. Scripts use them for what players see, never for money, damage or rights. The server finds shots and clicks as for every other player.

This script of a bell in a 3D map rings when a player touches it with the right hand:

```gs2
function onCreated() {
  setTimer(0.1);
}
function onTimeOut() {
  temp.near = false;
  for (temp.pl : players) {
    temp.hand = temp.pl.vrhand("right");
    if (temp.hand != null && vectordist({temp.hand.x, temp.hand.y, temp.hand.z}, {this.x, this.y, this.z}) < 0.3) temp.near = true;
  }
  if (temp.near && !this.touched) playsound3d("bell.wav", this.x, this.y, this.z);
  this.touched = temp.near;
  setTimer(0.1);
}
```

## Taking parts

A part with `grab=yes` can be taken by every player with a headset: the grip or the trigger closes while the hand touches it, or the grip while the hand points at it from up to 3 meters away. The part is in that hand until the same button opens, and one with a `mass` then flies the way the hand threw it. It needs no script, and everybody sees it. In the [map file](../formats/a3d-maps.md#parts):

```
ball apple at=2,3,1 size=0.1 color=#C02020 mass=0.2 grab=yes
model sword at=2,4,0.9 file=sword.glb mass=1.5 grab=yes gripat=0,0,0 gripturn=0,0,0
```

Scripts read and write the same three properties, also on parts they add:

| Property | What it is |
| --- | --- |
| `part.grab` | whether the part can be taken. Writing `false` while a hand has it lets go of it |
| `part.gripat` | where the part is seen from the grip of the hand, as the text `"x,y,z"` in meters. X is to the right, Y ahead out of the hand, Z up |
| `part.gripturn` | how it is turned there, as the text `"turnx,turny,turnz"` in degrees |

Without `gripat` and `gripturn` a part that is touched stays as it is to the hand, and one the hand points at comes into the hand with its middle. With one of them the other is 0. Use them for what is held in one way only, such as a sword or a bow.

- The part hangs on `right_hand` or `left_hand`, as after [attach3d](map-players.md#things-in-the-hand): it is not solid and does not fall meanwhile, and `part.holder3d` is the player.
- Let go, it stays where it is and is solid again. With a `mass` it flies on with the speed of the hand, at most 15 meters a second, and falls. When a wall is between the player and that place, it ends up on the near side of the wall.
- The other hand of the same player can take it over. Other players, and parts that a script attached to something, cannot be taken from.
- It is let go where it was last when the player leaves the map, puts the headset away or loses the connection, when a script writes its place or turn or calls `move3d`, `turn3d` or `detach3d`, and when `disablevr` is turned on.
- The server decides: the part has to be visible to the player, near the character, and free, and one hand takes at most 10 parts a second. With `setvrscale()` far above 1 the hands are farther away from the character than it gives parts.

This part of a map says who has it, and comes back to its place when it is let go far away:

```
ball torch at=0,2,1 size=0.2 color=#FFB040 light=6 mass=0.5 grab=yes:
	function onPlayerGrabs3d(hand) {
	  this.label = player.nick;
	}
	function onPlayerDrops3d(hand) {
	  this.label = "";
	  if (vectordist({this.x, this.y, this.z}, {0, 2, 1}) > 20) {
	    this.x = 0;
	    this.y = 2;
	    this.z = 1;
	  }
	}
end
```

## Events

| Event | When |
| --- | --- |
| `onPlayerVRStart()` | a player sees the map in a headset now; `player` is that player |
| `onPlayerVREnd()` | a player put the headset away and stays in the map |

They run in every script of the map. These two run in the script or class of the part alone:

| Event | When |
| --- | --- |
| `onPlayerGrabs3d(hand)` | a player took the part with a hand, `"left"` or `"right"`; `player` is that player |
| `onPlayerDrops3d(hand)` | that hand let go of it. `player` is that player, and `null` when the player is no longer in the map |

When the other hand takes the part over, `onPlayerDrops3d` runs for the first hand and then `onPlayerGrabs3d` for the second.

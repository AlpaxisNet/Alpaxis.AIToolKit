# Multiplayer

How players see each other in an Alpaxis 3D scene. The server does not simulate players: each client **reports its own pose**, and the server turns the reports into objects on the other clients. This page was **not run** in a live world.

## What a client sends

```gs2
sendtext("g3dplayer", "state", sequence @ "," @ x @ "," @ y @ "," @ z @ "," @ heading @ "," @ pose);
```

The game server accepts it as a message to `-G3D/Player`, command `setg3dplayer`, parameter `state`. A script sends it with `sendtext("g3dplayer", "state", text)`.

What the client's code shows about `sendtext(type, option, text)`: it only sends **from a weapon script** (nothing is sent for an NPC, for the engine's own weapon or without a connection), and it sends the weapon's name, the type, the option and the text. **Where the 3D build turns that into the `-G3D/Player` message was not found in the client's code**, so this is the one link of the chain not confirmed here. The server takes the account from the connection, not from the text.

The text is **six numbers separated by commas**:

| Field | Type | Rule |
| --- | --- | --- |
| `sequence` | unsigned integer | Must rise with every report. A report whose sequence is the same or older (counted with wrap-around) is ignored. |
| `x`, `y`, `z` | number | Each with an absolute value **below 64**. Reports outside that are ignored. |
| `heading` | number | Radians, `-π` to `π` (up to `0.001` over is tolerated). |
| `pose` | unsigned integer | Below the scene's `PlayerPoseCount`. |

Limits the server applies, silently (a report that fails is dropped, with no answer):

- The scene must have a `PlayerModel` ([manifest](scenes-and-assets.md#the-scene-manifest)); without one the reports are ignored.
- The message payload is at most **160 bytes**.
- At most one report every **50 ms** per client; more are dropped.
- The text is read with the invariant culture: use `.` as the decimal point, never `,`. `format("%.6f", value)` produces a safe number.
- It is a bounded client-reported pose, **not authoritative physics**: the server does not check that the move was possible.

## What the other clients see

For every other player in the same scene the server keeps one ghost object on each client:

- The object is a `GameObject` named **`G3DPlayer_<id>`**, where `<id>` is the player's owner id as 32 hex digits without dashes.
- Its `shape` is the scene's `PlayerModel` (the shared **pose atlas**), set when the object is created.
- Its `position` is the reported `x y z`; its rotation is the reported `heading` turned by π (the wire angle has the opposite sign to the `eulerrotation` the script sees, as the server's code notes).
- Its **scale x is `1 + pose / 128`**; y and z are `1`. The pose is carried in the scale; how the atlas model uses that value was not read for this page.
- Its `movetype` is empty and its nickname is the player's nickname (at most 100 characters), in white. [`GuiShapeNameHud`](controls-and-editors.md#guishapenamehud) draws a nickname over objects the network update flagged as named.
- When the player leaves, the server removes the object.

A script finds a remote player by looping over `MissionGroup` for names that start with `G3DPlayer_`. Objects can be replaced (a reconnect, a resource reload), so find the object again by name instead of keeping a reference.

Player ghosts have ids from 64 up to 4095; the server stops adding when the queue of pending updates is full, so a very crowded scene may show a player late.

## Other things shared

- **The clock.** The shared day and night is a server flag, see [the world clock](sky-sun-and-shaders.md#the-world-clock).
- **Chat.** The events `onRCChat` and `onRPGMessage` reach the script universe ([events](objects-and-events.md#events)).
- **One session per account.** A new login disconnects the account's earlier session.

## Checklist for a scene with players

1. Put `PlayerModel` and `PlayerPoseCount` in the manifest.
2. On each client, send the pose with a rising `sequence` at no more than about 20 reports a second.
3. Read remote players from the `G3DPlayer_` objects the server gives you; their pose is in the scale.
4. Keep x, y and z inside ±64 in the scene's coordinates.

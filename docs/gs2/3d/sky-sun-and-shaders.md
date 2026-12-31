# Sky, sun, fog and shaders

The atmosphere objects the server preloads (`Sky`, `Sun`), their members, GLSL on shapes, and the world clock. Not run in a live world.

Find the objects by name in `MissionGroup` (see [objects](objects-and-events.md#finding-an-object-by-name)). `Sky` exists only when the scene's manifest has `SkyMaterials`.

## Sun

| Member | Type | Access | Meaning |
| --- | --- | --- | --- |
| `direction` | text `"x y z"` | read, write | Direction of the light. |
| `color` | color | read, write | Directional light color. |
| `ambient` | color | read, write | Ambient light color. |

The server's initial sun is direction `0 0.707 -0.707`, color `0.7 0.7 0.7`, ambient `0.3 0.3 0.3`.

```gs2
temp.sun.direction = "0.3 0.5 -0.8";
temp.sun.color = "0.9 0.85 0.7 1";
temp.sun.ambient = "0.3 0.3 0.4 1";
```

## Sky

| Member | Type | Meaning |
| --- | --- | --- |
| `fogColor` | color | Fog tint. |
| `skysolidcolor` | color | Color of a sky without textures. |
| `windVelocity` | text `"x y z"` | Wind. |
| `materialList` | text | File listing the sky's pictures. |
| `skyfadetime` | number | Seconds a sky change fades over. |
| `useskytextures` | boolean | Draw the sky pictures. |
| `norenderbans` | boolean | Leave out the fog bands. |
| `renderbottomtexture` | boolean | Draw the bottom picture. |
| `windeffectprecipitation` | boolean | Wind moves rain and snow. |
| `cloudHeight1` .. `cloudHeight3` | number | Height of each cloud layer. |
| `cloudSpeed1` .. `cloudSpeed3` | number | Speed of each cloud layer. |
| `fogStorm1` .. `fogStorm3` | boolean | Whether each storm transition is on. |
| `fogVolume1` .. `fogVolume3` | text | `"visibledistance minheight maxheight"`. |
| `fogVolumeColor1` .. `fogVolumeColor3` | color | Color of each fog volume. |

| Function | Meaning |
| --- | --- |
| `stormClouds(on, time)` | Brings the storm clouds in or out over `time` seconds. |
| `stormFog(share, time)` | Moves the storm fog to `share` over `time`. |
| `realFog(on, maximum, minimum, speed)` | Switches the fog layer that follows these limits. |
| `stormCloudsShow(on)` | Shows or hides storm clouds. |
| `stormFogShow(on)` | Shows or hides storm fog. |

`fogVolume1`..`3` only work for the slots the manifest reserved with `ScriptFogVolumeCount` ([scenes](scenes-and-assets.md#the-scene-manifest)): the server preloads them switched off (`-1 0 0`), and a scene with none has no fog volume to set.

```gs2
temp.sky.fogColor = "0.55 0.6 0.7 1";
temp.sky.cloudSpeed1 = 0.002;
temp.sky.windVelocity = "1 0 0";
temp.sky.stormCloudsShow(true);
temp.sky.stormClouds(true, 10);
temp.sky.stormFog(0.8, 10);
// and back
temp.sky.stormClouds(false, 10);
temp.sky.stormFog(0, 10);
```

## Shaders on shapes

`vertexshader` and `pixelshader` of a `GameObject` take **GLSL source as text**. They use the compatibility profile: `gl_Vertex`, `ftransform`, `gl_MultiTexCoord0`, `texture2D`, `gl_FragColor`.

```gs2
temp.shape.pixelshader = "void main() { gl_FragColor = vec4(1.0, 0.2, 0.2, 1.0); }";
temp.shape.pixelshader = "";   // back to the normal look
```

Notes:

- A resource reload can replace an object's shape, and with it the shaders. Compare the shader's source with the one you want and set it again when it differs; setting the same source does not recompile.
- Keep shader source in `this.` or `temp.` variables. A `client.` variable would be sent to the server on every change.
- On phones and in the browser the engine translates the GLSL (a rewrite to GLSL ES 3.00 and an OpenGL translation layer), so test shaders on a computer first.
- Shapes stay **without pixel shaders** until the world clock below is being published. This is a statement about the sample world; the cause is not known.

These are the 3D shaders, in GLSL. The pixel shaders of the 2D client, written in GS2, are a different system: [Shaders and lights (client)](../reference/client-shaders.md).

## The world clock

**Convention**, not enforced by the engine: the sample world's scripts keep a shared day and night.

- A server script publishes `serverr.g3dclock` as the text `"time,hour,rate"`: the server's `timevar2`, the hour of the day, and hours per second. In a server script: `server.flags.("serverr.g3dclock") = timevar2 @ "," @ hour @ "," @ rate;`.
- Client scripts read `serverr.g3dclock`, split it with `tokenize(",")` and drive `Sun` and `Sky` from it.
- A world NPC publishes this flag once a second through the normal flag path, and clients only interpolate the samples.

```gs2
// Server part: a clock of 24 hours in 1200 seconds
function onCreated() {
  this.start = timevar2;
  onTimeout();
}

function onTimeout() {
  temp.hour = (12 + (timevar2 - this.start) * 24 / 1200) % 24;
  server.flags.("serverr.g3dclock") = timevar2 @ "," @ temp.hour @ "," @ (24 / 1200);
  setTimer(1);
}

//#CLIENTSIDE
// Client part: the sun follows the hour
function onTimeout() {
  setTimer(0.25);
  temp.clock = serverr.g3dclock.tokenize(",");
  if (temp.clock.size() != 3 || !isobject("MissionGroup")) return;
  for (temp.object : MissionGroup) {
    if (temp.object.name != "Sun") continue;
    temp.angle = (temp.clock[1] - 6) * 3.141592653589793 / 12;
    temp.day = max(0, min(1, sin(temp.angle) * 3));
    temp.object.direction = format("%f %f %f", cos(temp.angle), 0.3, -sin(temp.angle));
    temp.object.color = format("%f %f %f 1", temp.day, temp.day * 0.9, temp.day * 0.8);
  }
}
```

The example compiles and was not run in a live world.

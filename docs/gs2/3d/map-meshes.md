# Meshes made by scripts (3D maps)

The functions are the same for server scripts and, for one player alone, [for client scripts](map-clientside.md). Client 7.045 and GameServer 1.0.173 or newer.

## Building a mesh

A script can build a mesh out of points and triangles, or out of ready shapes, and change it while the map runs: walls that break, ground that is dug, ropes, roads, vehicles of the players. It needs GameServer 1.0.173 and client 7.045 or newer; older clients do not see such parts.

```gs2
function onCreated() {
  this.wall = newmesh3d();
  this.wall.surface = "outside";
  this.wall.box3d(0, 0, 1.5, 8, 0.4, 3);
  temp.part = addmesh3d(this.wall, 10, 20, 0);
  temp.part.name = "wall";
  temp.part.materials = "outside:brick.png;inside:#806050";
}
function onPlayerClicks3d() {
  temp.aim = player.aim3d(20);
  if (temp.aim == null || temp.aim.part == null || temp.aim.part.name != "wall") return;
  temp.at = temp.aim.part.tomesh3d(temp.aim.x, temp.aim.y, temp.aim.z);
  temp.hole = newmesh3d();
  temp.hole.surface = "inside";
  temp.hole.ball3d(0, 0, 0, 1.2, 1.2, 1.2, 10);
  this.wall.cut3d(temp.hole, temp.at[0], temp.at[1], temp.at[2]);
}
```

- **`newmesh3d(data)`** gives a new mesh, empty or that of a text from its `data`. Nobody sees it yet.
- **`addmesh3d(mesh, x, y, z)`** adds a part that shows it and returns the part. Several parts can show one mesh, each with its own place, turn, size, color and materials. `part.mesh` is the mesh of a part, and `part.mesh = other` gives it another one.
- What a script changes on the mesh later shows on all of its parts, for everybody, also for players who come later. Players walk on it, rays hit it and falling parts lie on it as it is now. Only the points and triangles that changed are sent.
- **`part.tomesh3d(x, y, z)`** turns a place of the map into one of the mesh, for a part that was moved, turned or sized.
- Places in a mesh are in meters around the origin of its part, Z up. They are kept in steps of about a millimeter.

### Point by point

Arrays can be flat (`{0,0,0, 1,0,0}`) or nested (`{{0,0,0}, {1,0,0}}`). Points and triangles are counted from 0. `first` says where to begin; without it that is 0. New ones are added at the end: `mesh.setpoints3d(list, mesh.pointcount)`.

| Function | What it does |
| --- | --- |
| `setpoints3d(points, first)` | places of points: `x, y, z` each |
| `settriangles3d(triangles, first)` | three numbers of points each, counterclockwise from outside; two equal ones make an empty place |
| `setnormals3d(normals, first)` | `x, y, z` each; points without one get it from their triangles, so shared points look round and points of their own give edges |
| `setcoords3d(coordinates, first)` | place in the pictures, two numbers each; without them a picture repeats every meter |
| `setcolors3d(colors, first)` | red, green, blue and alpha from 0 to 255 each; they multiply the color of the part |
| `setcolor3d(color, first, count)`, `setsurface3d(surface, first, count)` | one color for points, one surface for triangles; without numbers for all of them |
| `removetriangles3d(first, count)` | takes triangles away; the numbers of the others stay |
| `getpoints3d(first, count)`, `gettriangles3d(first, count)` | flat arrays; `-1` for an empty place |
| `clear3d()` | takes everything out |

### Ready shapes

Each adds to the mesh, in the present `surface` and `color`.

| Function | What it does |
| --- | --- |
| `box3d(x, y, z, sizex, sizey, sizez)` | a box around its middle; one size counts for all |
| `ball3d(x, y, z, sizex, sizey, sizez, sides)` | a ball, 16 sides when left out |
| `cylinder3d(x, y, z, sizex, sizey, sizez, sides, top)` | a cylinder; `top` is how wide its upper end is, `0` for a cone |
| `extrude3d(outline, path, open)` | draws an outline (to the right and up, two numbers each) along a path (`x, y, z` each); with `true` for `open` the outline is a line, such as `{-3,0, 3,0}` for a road. A path that ends where it began is a ring |
| `tube3d(path, radius, sides)` | a rope or pipe along a path; `0.05` and `8` when left out |
| `revolve3d(profile, sides, angle)` | turns a profile (from the axis and up, two numbers each) around Z: a vase, a wheel, a tower |
| `grid3d(heights, columns, cell, bottom)` | a net of heights, row after row; its points come first, so a script can change them by number. With `bottom` it is closed down to that height, which cutting needs |

### Changing and cutting

| Function | What it does |
| --- | --- |
| `place3d(x, y, z, turnx, turny, turnz, size)` | sizes, turns and moves all points |
| `push3d(x, y, z, radius, movex, movey, movez)` | moves the points in a ball, those in its middle the most: a dent, a hill |
| `append3d(mesh, x, y, z)` | adds the triangles of another mesh as they are |
| `copy3d(mesh)` | makes it the same as another mesh; only what is different is sent |
| `cut3d(mesh, x, y, z, turnx, turny, turnz, size)` | cuts another mesh out; the walls of the hole have the surfaces of that mesh |
| `join3d(...)`, `common3d(...)` | the same numbers; makes one shape of both, or leaves what is in both |
| `pieces3d(count, seed)` | gives a list of new meshes, the mesh broken like stone; at most 64 |
| `split3d()` | gives a list of new meshes, one for each part that hangs on nothing else, the largest first |
| `clone3d()` | gives a new mesh that is the same |

Values: `pointcount`, `trianglecount`, `volume` (cubic meters), `closed`, `low` and `high` (arrays with the corners), `data` (the whole mesh as text), and to write `surface`, `color` and `twosided`.

A wall that falls apart:

```gs2
function breakWall(temp.wall) {
  for (temp.piece : temp.wall.mesh.pieces3d(10, int(random(0, 1000)))) {
    temp.part = addmesh3d(temp.piece, temp.wall.x, temp.wall.y, temp.wall.z);
    if (temp.part == null) break;
    temp.part.materials = temp.wall.materials;
    temp.part.mass = temp.piece.volume * 200;
  }
  temp.wall.destroy();
}
```

A rope that moves: build it anew in a second mesh and take it over with `copy3d`, so that only points that moved are sent.

### Limits

- A mesh has at most 32000 points, 16000 triangles and 32 surfaces, and reaches 4096 meters from its origin. A map has at most 512 meshes with 500000 triangles. An outline has at most 512 corners.
- Scripts of a map can change 20000 points and triangles a second, and up to 150000 at once after a pause. What is more is refused.
- When something is refused, the script gets the reason as an error, the function gives `false` (or `null`) and the mesh stays as it was.
- `cut3d`, `join3d`, `common3d` and `pieces3d` need closed shapes: `closed` says whether a mesh is one. A mesh that is cut may be open, but not the one that cuts it. Large meshes take long to cut; a wall of many small meshes is quicker than one of 16000 triangles, and every cut adds triangles. Cracks of about a millimeter can stay where two surfaces nearly lie on each other.
- A part with a `mass` collides as if wrapped tightly in cloth, without its hollows.
- `save3d` leaves these parts out, and they are gone when the server starts again. Keep them with `server.savestring("wall", mesh.data)` and `newmesh3d(server.loadstring("wall"))`.

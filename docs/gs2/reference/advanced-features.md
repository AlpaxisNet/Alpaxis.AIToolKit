# Advanced GS2 Features

## GS2 Constraints

GS2 is a legacy/proprietary language. Do NOT assume patterns from JavaScript, Python, Lua, or other languages work.

| Constraint          | Detail                                 |
| ------------------- | -------------------------------------- |
| Reserved names      | `name` (no variable called `name`: `temp.name`, `this.name`... cannot be created) and `this.id`; both are read-only members |
| No object literals  | `{key: val}` syntax doesn't work       |
| Dynamic vars        | Use `this.(@varname)` or `this.("string")` |
| getstringkeys scope | Requires object in scope               |

## `import`, `join`, and function visibility

GS2 has two different mechanisms for reusing scripts. They are not interchangeable:

- `import` exposes a script as a named type so another script can instantiate it with `new` and call its public API.
- `join` merges a script's functions and variables into an existing object at runtime. It does not instantiate a separate object.

### `import`: named types and public APIs

Use `import` when the consumer needs to construct a type or access its public methods through an object:

```gs2
// classes/class_gsorm.orm.gs2
public function ORM(dbName) {
    this.database = dbName;
    return this;
}

public function table(entityName) {
    // Public API used by consumers.
}

private function createMigrationTable() {
    // Internal implementation detail.
}
```

```gs2
// NPC consumer
import class_gsorm.orm;

function onCreated() {
    this.ORM = new ORM("testing");
    temp.query = this.ORM.table("records");
}
```

An imported type runs as a separate object. Inside its methods, `this` refers to the imported instance, and `thiso` does not refer to the weapon or script that imported it. If an imported method must call back into that script, pass the script object explicitly from the consumer. For example, pass `this` to a method that registers an event:

```gs2
// Imported class method
public function bindEvent(parentScript, target, eventName, callbackName) {
    parentScript.catchEvent(target, eventName, callbackName);
    return this;
}

// Importing weapon
import class_ui_helpers;

function onCreated() {
    temp.helper = new UIHelpers();
    temp.helper.bindEvent(this, temp.button, "onAction", "onButtonAction");
}

function onButtonAction(obj) {
    player.chat = obj;
}
```

The explicit `parentScript` parameter gives the imported method access to the correct callback scope. Do not rely on the imported instance's `thiso` to locate its importer.

Visibility rules for an imported type:

- A constructor used with `new TypeName(...)` must be available as a public type constructor.
- A method called from another script through an instance, such as `this.ORM.table()`, must be declared `public function`.
- A `private function` is internal to the type/script and cannot be invoked by another script by instantiating the object.
- `import` does not merge all functions into the consumer and does not make private functions public.

### `join`: runtime composition

Use `join` when an existing object should receive the functions and state of another script:

```gs2
temp.builder = new TStaticVar();
temp.builder.join("class_gsorm.query");
temp.builder.initialize(this.ORM, "records");
```

After the join, the joined script is part of the target object's runtime behavior. Its functions can access the target object's variables and functions as if they were defined on that object. This is composition, not construction of a separate `Query` instance.

Visibility rules for a joined script:

- Functions used only internally by the joined implementation may remain `private`.
- Functions that the host script or another external script must call through the joined object must be `public`.
- The script being joined has access to its own private implementation details; `private` is not a way to hide code from the joined implementation itself.
- `join` does not require `import` when the class is joined by name into a runtime object. Use `import` only when the consumer needs a named type such as `new ORM(...)`.

### Choosing between them

| Need | Mechanism |
|------|-----------|
| `new ORM("testing")` | `import class_gsorm.orm;` |
| `this.ORM.table(...)` from another script | Public method on the imported type |
| Add Query Builder behavior to `TStaticVar` | `join("class_gsorm.query")` |
| Keep helper implementation inaccessible to consumers | `private function` |
| Expose a reusable service method | `public function` |

Do not add `public` indiscriminately. Keep implementation helpers private and expose only the API that other scripts must call. Conversely, do not mark a constructor or cross-script method private when it must be used through `new` or an object instance.

## Dynamic Variable Access

### Syntax

```gs2
// Dynamic variable access using @ operator
temp.key = "myvar";
this.(@temp.key) = "value";  // Equivalent to: this.myvar = "value"

// Static string access
this.("statickey") = "value";  // Equivalent to: this.statickey = "value"

// Reading dynamic variables
temp.val = this.(@temp.key);
```

### Practical Examples

```gs2
// Setting player-specific data
temp.accountVar = "player_" @ player.account @ "_score";
this.(@temp.accountVar) = 100;

// Iterating through numbered variables
for (temp.i = 0; temp.i < 10; temp.i++) {
    this.(@"slot_" @ temp.i) = "item" @ temp.i;
}

// Conditional variable names
temp.prefix = player.guild;
this.(@temp.prefix @ "_buff") = true;
```

## getstringkeys

Returns an array of key suffixes matching a given prefix. Works on both client and server side. Use it to discover dynamic/unknown keys.

### Return Value

Returns an array of **suffixes** (the part AFTER the prefix).

Example: If prefix is `"client.marker_dungeon"` and key is `client.marker_dungeon_normal_123`, returns `{"_normal_123"}`.

### Prefix Scopes

Use the prefix matching where the data lives:

| Prefix | Scope | Use Case |
|--------|-------|----------|
| `client.` | Client-writable flags | Map markers, GUI positions, loadouts, hotkeys |
| `clientr.` | Server-writable/client-readable | Inventory items, stats, buff data |
| `this.` / `thiso.` | NPC/object vars | Object-specific dynamic data |

### Scope Rules

**Server-side**: Accessing another player's keys requires `with (player)` block.

**Client-side**: `player` is already in scope.

### Examples

```gs2
// Server side: find player's stale flags
temp.pl = findplayer2("Name");
with (temp.pl) {
    temp.keys = getstringkeys("client.marker_dungeon");
    for (temp.key : temp.keys) {
        client.(@"marker_dungeon" @ temp.key) = null;  // Clear it
    }
}

// Client side: player already in scope
temp.keys = getstringkeys("client.marker_" @ this.island);

// Server side: reading server-written player data
with (temp.pl) {
    temp.items = getstringkeys("clientr.mud_item");
    for (temp.item : temp.items) {
        echo("Item: " @ temp.item @ " = " @ clientr.(@"mud_item" @ temp.item));
    }
}
```

### Common Use Cases

- Cleaning up stale dynamic flags
- Iterating inventory items
- Discovering loadout slots
- Finding unknown timestamped keys

## Client-Server Communication

### triggerclient

Sends event from server to specific client:

```gs2
// Server-side
triggerclient("gui", weaponname, action, params...);

// Example
triggerclient("gui", "InventorySystem", "refreshUI", player.account);
```

### triggerserver

Sends event from client to server:

```gs2
// Client-side
triggerserver("gui", weaponname, action, params...);

// Example
triggerserver("gui", "InventorySystem", "useItem", temp.itemId);
```

### Flag Communication

| Prefix | Write Access | Read Access |
|--------|--------------|-------------|
| `client.` | Both sides | Both sides |
| `clientr.` | Server only | Client reads |
| `server.` | Server only | Server only |
| `serverr.` | Server writes | Client reads |

## Image Layers (`showimg`, `showtext`)

Every image created with `showimg`, `showtext`, `showpoly` and friends has a `layer`, and the layer also decides which coordinate space the image uses:

| Layer | Space | `x` / `y` are |
|-------|-------|---------------|
| 0-3 | Level | tile coordinates of the level; the image moves with the camera |
| 4 and above | GUI | screen pixels from the top-left corner; drawn above the level and not affected by the camera |

```gs2
// Level space: a label over an NPC, follows the NPC
showtext(210, this.x + 1.5, this.y - 3, "Arial", "bc", "Hello");
findimg(210).layer = 1;

// GUI space: a HUD label fixed on the screen
showtext(211, 20, 20, "Arial", "b", "HP");
findimg(211).layer = 5;
```

- Use a level layer (0-3) for anything that belongs to the world: names, icons or effects over an NPC or a player. `layer = 1` is the usual choice for labels.
- Setting a level coordinate on a layer 4+ image does not move it with the world: the text shows up in the top-left corner of the screen (a tile position such as `30, 30` is read as pixel `30, 30`). When texts or icons are piled at 0,0, check the layer first.
- Image ids `>= 200` are local to the client, ids `< 200` are public and visible to nearby players (see `showimg` in `definitions.json`).

## Class System

### join()

Imports a class into the current script:

```gs2
// Server-side
join("door_serverside");
join("npc_movement");

// Client-side
join("door_clientside");
join("gui_helpers");
```

**Each side needs its own call on the Alpaxis GServer.** On legacy servers, a server-side `join()` also joined the class on the client side, while a client-side `join()` only affected the client. On Alpaxis, a server-side `join()` does not reach the client, so a class with code on both sides must be joined in both:

```gs2
function onCreated() {
  join("my_class");
}

//#CLIENTSIDE
function onCreated() {
  join("my_class");
}
```

Check this when bringing scripts over from a legacy server.

### isinclass()

Check if an object has joined a class:

```gs2
if (isinclass("DoorClass")) {
    // Object has DoorClass functionality
}

if (player.isinclass("health_functions")) {
    // Player has health_functions class
}
```

### leave()

Remove a previously joined class:

```gs2
leave("DoorClass");
```

## Object Scopes

| Scope | Description |
|-------|-------------|
| `this.` | Current NPC/weapon object |
| `thiso.` | Original object when called from another scope |
| `player.` | Triggering player (found with `findplayer2()`) |
| `temp.` | Function-local temporary |
| `level.` | Level object (found with `findlevel()`) |

## with() Blocks

Execute code in context of another object:

```gs2
// Modify another player
with (findplayer2("TargetName")) {
    hearts -= 1;
    chat = "I was hit!";
}

// Modify an NPC
with (findnpc("BossNPC")) {
    x = 30;
    y = 40;
    chat = "I moved!";
}

// Access player flags on server
temp.pl = findplayer2("Name");
with (temp.pl) {
    temp.keys = getstringkeys("client.someprefix");
}
```

## Finding Objects

```gs2
// Find player by account or community name
temp.pl = findplayer("account");
temp.pl = findplayer2("name");  // Also works with community names
temp.pl = findplayerbyid(123);
temp.pl = findplayerbycommunityname("DisplayName");

// Find NPCs
temp.npc = findnpc("NPCName");
temp.npc = findnpcbyid(456);

// Find weapons
temp.weapon = findweapon("WeaponName");

// Find levels
temp.lvl = findlevel("levelname.nw");
```

## Event System

### scheduleevent()

Schedule a custom event to fire after a delay:

```gs2
// Schedule event
this.scheduleevent(delay, "EventName", params...);

// Handle event
function onEventName(params...) {
    // Handle event
}
```

### trigger()

Invoke an event immediately (non-blocking):

```gs2
this.trigger("onCustomEvent", param1, param2);
```

### triggeraction()

Trigger an `onAction...` handler on NPCs at a specific level position. The action name is appended to `onAction`, so `"OpenDoor"` calls `onActionOpenDoor()`.

```gs2
function onPlayerTouchsMe() {
    triggeraction(this.x + 0.5, this.y + 0.5, "OpenDoor", player.account);
}

function onActionOpenDoor(account) {
    this.last_opened_by = account;
    this.open = true;
}
```

Use `triggeraction()` for position-based level interactions. Use `trigger()` when you already have the object reference and want to call an event on that object directly.

## SQL Requests

`requestsql()` and `requestsql2()` run server-side SQL asynchronously and return a request object. When reading rows, call `waitfor(request, "onReceiveData", timeout)` before inspecting the result.

### requestsql()

Runs against the default database:

```gs2
function findPlayerRow(account) {
    temp.safeAccount = account.escape();
    temp.request = requestsql(
        "SELECT * FROM players WHERE account = '" @ temp.safeAccount @ "'",
        true
    );

    waitfor(temp.request, "onReceiveData", 60);
    return temp.request.rows;
}
```

### requestsql2()

Runs against a named database:

```gs2
function findScore(account) {
    temp.safeAccount = account.escape();
    temp.request = requestsql2(
        "secondary_db",
        "SELECT score FROM stats WHERE account = '" @ temp.safeAccount @ "'",
        true
    );

    waitfor(temp.request, "onReceiveData", 60);
    return temp.request.rows;
}
```

### SQL Safety Notes

- Use `.escape()` before placing string values into SQL.
- Pass `true` when you expect rows back.
- Pass `false` for writes where you do not need returned rows.
- Read `request.rows`, `request.error`, `request.lastinsertid`, and `request.completed` from the returned request object after the receive event.

## Array Operations

### Method Name Collisions

GS2 resolves some method names as native array operations during compilation. Avoid using these names for public methods on custom objects or fluent APIs:

- `insert` is interpreted as `array.insert(index, object)`.
- `delete` is interpreted as `array.delete(index)`.
- `remove` is interpreted as `array.remove(object)`.

This can produce errors such as `not enough parameters for array.delete(index)` even when the receiver is intended to be a custom object returned by another function. Use domain-specific names instead, such as `create`, `eraseRows`, `addRecord`, or `deleteRecord`.

```gs2
// Unsafe for a custom query object because insert/delete/remove
// can be resolved as array methods by the compiler.
temp.query.insert(data);
temp.query.delete();

// Safe domain-specific names.
temp.query.create(data);
temp.query.eraseRows();
```

```gs2
// Create array
temp.arr = {1, 2, 3};

// Add element
temp.arr.add(4);

// Remove element by value
temp.arr.remove(2);

// Delete by index
deletestring(temp.arr, 0);

// Get size
temp.size = temp.arr.size();
temp.size = arraylen(temp.arr);

// Find index
temp.idx = temp.arr.index("value");

// Clear
temp.arr.clear();

// Sort
temp.arr.sortascending();
temp.arr.sortdescending();
```

## String Operations

```gs2
// Concatenation
temp.str = "Hello" @ "World";  // "HelloWorld"
temp.str = "Hello" SPC "World"; // "Hello World"

// Methods
temp.len = "Hello".length();
temp.upper = "hello".upper();
temp.lower = "HELLO".lower();
temp.sub = "Hello".substring(0, 3);  // "Hel"
temp.pos = "Hello".pos("ll");  // 2

// Tokenize
temp.tokens = "a,b,c".tokenize(",");  // {"a", "b", "c"}

// Trim whitespace
temp.clean = "  text  ".trim();

// Check starts with
if (temp.str.starts("prefix")) { }

// Escape for SQL
temp.safe = player.account.escape();
```

## Reserved Properties

`name` is a reserved word for variables. No variable called `name` can be created, with any prefix: not `temp.name`, `this.name`,
`params.name` or `player.name`, and not a function parameter or loop variable called `name`. Pick another word (`temp.title`,
`temp.playerName`).

`name` still exists, but only as a **read-only member the engine puts on objects**: `this.name` on an NPC, weapon or class script,
`temp.npc.name`, `level.name`. You can read it (`if (temp.object.name == temp.wanted)`), never assign it and never declare it.

- `name` - the object's name, read-only
- `this.id` - the object's ID, read-only

Never assign to these directly; they are managed by the engine. See [Variables](../basics/variables.md#the-reserved-name-name).

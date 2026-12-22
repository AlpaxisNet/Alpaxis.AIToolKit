# GS2 Good Practice

Coding habits that keep GS2 predictable. These are conventions for writing new code, not engine requirements. Add new rules as separate sections.

## Always Declare the Scope of `temp` Variables

Every time a `temp` variable is read or written, spell out `temp.`. Never write the bare name, even when the variable was assigned with `temp.` a line earlier.

```gs2
// Bad
function onCreated() {
    temp.nome = "Ruan";
    echo(nome);          // bare name
}

// Good
function onCreated() {
    temp.nome = "Ruan";
    echo(temp.nome);
}
```

### Why

A bare `nome` does not say where it lives. It may happen to resolve to the `temp` value today, but the name can also exist in another scope, such as a global or an object variable. Then the same line silently reads or writes the wrong variable, and the bug only shows up in some scripts or at some moments.

Writing `temp.nome` makes the scope explicit, so the reader and the engine agree on which variable is meant, and a later global named `nome` cannot change what the line does.

### Rules

- Declare with `temp.` and read with `temp.`. This applies to function parameters and `for`/`while` counters too.
- Use `this.`, `client.`, `server.` and the other prefixes the same way: always write the prefix.
- A bare identifier in a script should only ever be a function name, a built-in, or an object such as `player`.

See [Variables](basics/variables.md) for the full list of prefixes and their lifetimes.

## Never Use `id` as a Name of Your Own

`id` is a built-in keyword. Never create a variable, parameter or property named `id`, whatever the scope: not `temp.id`, `this.id` or `something.id`.

```gs2
// Bad: id is built in
function createWindow(id) {
  new GuiWindowCtrl(temp.id @ "_Window") {
  }
}

// Good: a name that says what the value is
function createWindow(windowName) {
  new GuiWindowCtrl(temp.windowName @ "_Window") {
  }
}
```

Use a descriptive name such as `windowName`, `itemId` or `questKey`. Reading the engine's own `id` of an object is fine; the rule is about creating your own.

## Refer to New GUI Controls by Name

When building controls with a block, do not store the result in a variable, as in `temp.tabs = new GuiTabCtrl(...) { ... };`. A server refused a script written that way. Give the control a name and use that name afterwards, in parentheses when it is built at runtime.

```gs2
new GuiTabCtrl(temp.windowName @ "_Tabs") {
  width = 300;
}

(temp.windowName @ "_Tabs").addrow(1, "Runes");
```

A refused script can fail silently: the write reports success while the server keeps the old version, and no error appears in the RC Chat read through the MCP. After saving, read the script back from the server and compare it. To find the bad part, save smaller versions of a test script until one is accepted. In the observed case, removing the assignments and switching to names were done together, so which of the two lines caused it was not isolated.

A name taken from an array element alone may be ignored. On Alpaxis, `new GuiBitmapButtonCtrl(temp.tool[1])` in a loop did not apply the name: every pass reused one control called `GuiControl`, which ended in the last parent, with no error. Concatenating the name worked:

```gs2
new GuiBitmapButtonCtrl("Toolbar_" @ temp.tool[1]) {
}
```

## Do Not Declare Global Variables Unless Asked

Do not create global variables on your own initiative. Declare one only when the user explicitly asks for it.

A global variable is a name with no scope prefix. Variables with a prefix (`temp.`, `this.`, `server.`, `serverr.`, `client.`, `clientr.` and the others) are scoped, so they are not globals and this rule does not apply to them.

```gs2
// Bad: a global, no prefix
isRoundActive = true;

// Good: scoped to the object
this.isRoundActive = true;

// Good: scoped to the function
temp.roll = random(1, 100);
```

### Why

- A global is visible to every script that can reach it, so any of them can overwrite it or depend on it. A name collision between unrelated systems is a hard bug to trace.
- It is not clear where a global lives or who owns it, unlike a scoped variable whose prefix says so.
- Adding a global is a design decision about shared state. That decision belongs to the user, not to the script that happens to need a variable.

### Rules

- Always write a scope prefix. See [Always Declare the Scope of `temp` Variables](#always-declare-the-scope-of-temp-variables).
- Default to `temp.`. If the value must survive the function, use `this.`.
- If you think a global is needed, say so and ask. Do not add it silently.
- Reading or updating a global the user already has is fine. This rule is about creating new ones.

## Indent With 2 Spaces

Indent with exactly 2 spaces per level. Do not use tab characters and do not use 4 spaces. If your editor's Tab key is set to a width of 2, make sure it inserts spaces, not a tab character.

```gs2
// Good
function onCreated() {
  if (temp.ready) {
    echo(temp.ready);
  }
}
```

## Use camelCase

Name variables, functions and parameters in camelCase: first word lowercase, each following word capitalized, with no underscores.

```gs2
// Bad
temp.player_health = 100;
function get_player_health() { }

// Good
temp.playerHealth = 100;
function getPlayerHealth() { }
```

Names the engine or an existing script already defines (events such as `onCreated`, built-ins, existing public functions called through `findnpc`) keep their current spelling. Do not rename them just to match this rule.

## Name Scripts by Type

camelCase is for variables, functions and parameters. Scripts follow their own naming by type.

| Type | Format | Examples |
|------|--------|----------|
| Class | `snake_case` | `auction_finance`, `auction_items` |
| NPC | `CamelCase`, or kebab/snake with a hyphen or underscore | `ArchetypeGenerator`, `Control-NPC`, `Control_NPC` |
| Weapon | `Topic/Name` | `Staff/Tools`, `GUI/Inventory` |

### Weapons: `Topic/Name`

A weapon is named with a topic or generic name, a slash, and the real name of the weapon. The topic groups related weapons and the name says what this one is.

```
Staff/Tools        // topic "Staff", name "Tools": tools for the staff team
GUI/Inventory      // topic "GUI", name "Inventory"
```

A weapon may also use a symbol prefix to mark a category, for example `$Shock`. The symbol is up to the project. Pick one and keep using it for the same kind of weapon.

In file names the `/` is stored as `%047`, so `Staff/Tools` is saved as `Staff%047Tools.gs2`. Write the weapon name with `/` in code and docs.

### Rules

- Use the format of the type you are creating. Do not mix them, for example no `CamelCase` class names.
- Keep one style per project for the same type. Look at the existing names before choosing.
- Do not rename existing scripts to match this. Other scripts call them by name through `join()`, `findweapon()` and `findnpc()`.

## Put the Opening Brace on the Same Line

Write the opening brace `{` on the same line as the `function` declaration, separated by one space. Do not move it to its own line.

```gs2
// Good
function abc() {

}

// Bad
function abc()
{

}
```

The same style applies to `if`, `for`, `while` and other blocks.

## Understand the Codebase Before Writing Code

Do not rewrite code that already exists. Before creating a function, class or helper, read the current codebase and search for something that already does the job.

- Search for the behavior first: existing functions, joined classes, systems and NPCs that already cover it.
- Call or extend what exists instead of writing a parallel version. Duplicates drift apart and one of them ends up wrong.
- Only write new code when nothing existing fits, and follow the conventions of the code around it.
- If an existing function almost fits, say what is missing and ask before changing shared behavior.

This applies to every project, not just the one you are currently in.

## Keep Critical Logic Server-Side

When creating new features, anything that matters to the game must run and be validated on the server. The client may draw UI, play effects and request actions, but it must not decide the result.

Critical logic includes:

- Damage, healing, buffs and any combat result.
- HP, MP and other stats, inventory, currency, items and rewards.
- Trades, purchases, drops, progression and persistent data.
- Permission and access checks.

Never trust a value or a check that comes from the client. Validate it again on the server.

### Existing Systems With This Flaw

Some existing systems already break this rule. For example, a project may calculate damage client-side. Do not fix, move or refactor those systems as a side effect of other work, because they may be relied on by other scripts and changing them can break the game.

- Use the existing system as it is, through its current interface.
- Do not copy its flawed approach into new code. New features follow the server-side rule above.
- If you notice a flaw like this, mention it to the user. Change it only if the user asks.

## Keep New Scripts Under 3000 Lines

A script that you create must never reach 3000 lines. Whatever you write from scratch stays under the limit, and when a feature would outgrow it, you split it into classes.

This rule is about scripts you make. It does not block edits to legacy scripts (see below).

While building a script, check the line count and estimate the count after each change. If your script would reach 3000 lines or more:

1. Stop and tell the user. Do not grow the script past the limit.
2. Ask whether the user already has a class that fits, or whether you may create new class scripts to hold part of the code.
3. Suggest names for the classes before creating any of them (see below).
4. Wait for the answer. Only create the classes and move code after the user agrees.

### Suggest Class Names

Do not create classes silently and do not pick names without asking. Propose a short list of names that match the split, one per module, in `snake_case` with the feature name as prefix. Example for an `AuctionHouse` weapon that is growing past the limit:

> In case you don't have a class created, I can create these, or you can. Here are some suggested classes:
>
> - `auction_finance`
> - `auction_items`
> - `auction_ui`

Each name should say what the module owns. If the user already has a class that fits, use that one instead.

### Legacy Scripts

Legacy scripts are scripts that already existed before your work, written by the user or others. The 3000-line limit does not apply to edits in them, and it never stops you from editing one.

When you edit a legacy script that is at or over 3000 lines, or that your edit pushes to 3000 or more, add a short note in your reply, for example:

> Note: `Staff/Tools` is a legacy script with 3200 lines. I edited it as asked.

The note is only a heads-up. Do not ask for approval, do not refuse, and do not refactor or split the script on your own. Prefer putting entirely new behavior in a new class or script instead of making a legacy script bigger, but only when that is the simpler path.

### Splitting Rules

Splitting a large script into modules (classes joined with `join()`) keeps each file readable and limits the damage of a bad edit. When moving code into a class, keep the public function names and signatures that other scripts call, so nothing that depends on them breaks.

## Write GS2, Not GS1

Never write new code in GS1. Always write GS2.

When asked to change code that is written in GS1, do not edit it straight away. Ask the user first whether they want to convert it to GS2. Edit it in GS1 only if the user says no.

### How to Recognize GS1

GS1 is the older syntax. Signs that code is GS1 include:

- Property commands with `#` codes, such as `setcharprop #C0,orange;` or `setcharprop #8,body13.png;`.
- Old property names, such as `this.headimg`. In GS2 this is `this.head`.
- `if (created) {` and `timeout = ...;` style event handling instead of `function onCreated()` style events.

```gs1
// GS1: do not write this
this.headimg = "head129.png";
setcharprop #C0,orange;
setcharprop #C1,darkblue;
setcharprop #8,body13.png;
setcharprop #2,no-shield.png;
```

Some GS1 lines still run in the engine, which is why they can look fine. Working is not the same as being GS2. Do not copy GS1 forms into new code just because they run.

### Rules

- New code is always GS2.
- Found GS1 while editing: stop, say so, and ask whether to convert it to GS2.
- User says yes: convert it, keeping behavior and public function names the same.
- User says no: edit it in GS1 and do not convert anything else.
- Do not convert GS1 code the user did not ask you to touch.

## Only Use `"" @` and `(@ ...)` for Dynamic Values

The `@` operator is for dynamic values: names or text that are only known at runtime. Do not add it when the value is already known and already a string.

### Redundant `"" @`

Do not write `"" @ value` to force a value into a string when it already is one. Use the value directly.

```gs2
// Bad: player.chat is already a string, the wrapper adds nothing
temp.msg = ("" @ player.chat).trim();
temp.parts = temp.msg.tokenize(" ");
if (("" @ temp.parts[0]).lower() != ":bid") return;

// Good
temp.msg = player.chat.trim();
temp.parts = temp.msg.tokenize(" ");
if (temp.parts[0].lower() != ":bid") return;
```

`"" @ x` is noise when `x` is already text. It makes the reader wonder what the type is, and repeating it on every line makes the code longer and harder to scan.

### What Dynamic Means

A value is dynamic when its name or content is built at runtime, so you cannot write it literally in the script. The typical case is a variable or control name made from another value, using `(@ ...)`:

```gs2
temp.a = {"Button", "Window", "List"};

for (temp.i : temp.a) {
  // temp.i is each element in turn: "Button", then "Window", then "List"
  temp.guiName = (@temp.i @ "_Guictrl");
}
```

Here `temp.guiName` ends up as `Button_Guictrl`, `Window_Guictrl` and `List_Guictrl`, one per pass. The name cannot be written by hand because it depends on the loop.

Other dynamic cases from [Dynamic Variable Access](reference/advanced-features.md):

```gs2
temp.key = "myvar";
this.(@temp.key) = "value";                  // same as this.myvar = "value"
this.(@"slot_" @ temp.i) = "item" @ temp.i;  // slot_0, slot_1, ...
```

### Rules

- A fixed name is written directly: `this.myvar`, not `this.("myvar")` and not `(@"myvar")`.
- Check what a value really is before adding a conversion. Built-in properties that hold text, such as `player.chat`, are already strings.
- Use `"" @` only for values that are genuinely dynamic, and use `(@ ...)` only when the name is built at runtime.
- Do not add either "just in case" or copy it from another script without checking.

## Document Custom Functions, Keep Comments Minimal

Every custom function gets a short GSDoc comment. Everything else is commented only when it really needs it. Be direct and minimal: a few useful lines beat many obvious ones.

### Document Custom Functions

Put a `/** ... */` block right above each function you create. State what it does in one line, then list `@param` and `@return` when they apply.

```gs2
/**
 * Heals the player without going above max hearts.
 * @param amount Hearts to add.
 * @return The player's hearts after healing.
 */
function healPlayer(amount) {
  temp.newHearts = min(player.hearts + temp.amount, player.fullhearts);
  player.hearts = temp.newHearts;
  return temp.newHearts;
}
```

- First line: what the function does, in one sentence.
- `@param name description` for each parameter. Do not write types in braces. If the type matters, say it in the description, for example `@param fields Array of existing column names.`
- `@return description` only if the function returns something.
- Skip `@param` and `@return` lines that would only repeat the name. A one-line description is enough for a trivial function.

Built-in event functions such as `onCreated()`, `onPlayerEnters()` or `onActionServerside()` do not need a GSDoc block, because their purpose is already defined by the engine.

### Keep Other Comments Rare

Comment only what the code cannot say by itself:

- The reason behind a non-obvious decision or workaround.
- A formula, magic number or format that is not self-explanatory.
- A warning, such as a public signature that other scripts call.

Do not comment what is obvious from reading the line, and do not narrate every step.

```gs2
// Bad: repeats the code
// Add 1 to the counter
temp.count++;

// Good: explains why
// Server rounds down, so add 1 to match what the client shows
temp.shown = temp.count + 1;
```

### Rules

- Every new custom function has a GSDoc block. Event functions do not.
- Keep GSDoc short. No filler, no restating the function name.
- Do not add comments to code you did not change.
- Never leave commented-out code behind. Delete it.

## Prefer the Simplest, Shortest Code

Always choose the path with fewer lines and less complexity. Do not write a complex algorithm when a simpler one reaches the same result.

Before writing, ask: is there a shorter or simpler way to get the same result, without errors, and at least as fast? If yes, use it. The goal is to avoid spaghetti code: tangled branches, deep nesting and logic that is hard to follow.

```gs2
// Bad: manual loop and flag for something a built-in already does
temp.found = false;
for (temp.i = 0; temp.i < temp.names.size(); temp.i++) {
  if (temp.names[temp.i] == temp.target) {
    temp.found = true;
    break;
  }
}

// Good: .index() already returns the position, or -1 if missing
temp.found = temp.names.index(temp.target) >= 0;
```

### Rules

- **Fewer lines wins**, as long as the result is the same, correct and not slower. Do not shorten code in a way that makes it unreadable or wrong.
- **Simple over clever.** If two approaches give the same result, pick the one a new reader understands first.
- **Use what exists.** Built-in functions, existing helpers and joined classes are shorter and already tested. See [Understand the Codebase Before Writing Code](#understand-the-codebase-before-writing-code).
- **Return early.** Handle the failing case first with `return` instead of nesting the whole function inside an `if`.
- **Keep functions small and single-purpose.** If a function does several jobs, split it. Do not stack deep nested loops and conditions.
- **No duplicated blocks.** If the same lines appear twice, make one function.
- **Do not over-engineer.** Do not add layers, options or generality that nobody asked for.
- Correctness comes first. Never trade a working result for fewer lines.

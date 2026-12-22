# TScriptVar Members, Strings and Arrays (server side)

Members that **every object and variable** has on the server (`this`, `player`, `level`, plain objects made with `new`, static variables), plus the methods of strings and arrays. Back to the [overview](server-objects.md).

## Properties

| Member | Kind | Notes |
|--------|------|-------|
| `name` | RW | the variable's name. Can be **set only** when the variable is nameless, a plain object, or a named variable. Unnamed `new` objects are named `__anonymous:<n>` |
| `timeout` | RW | on script objects: seconds to the next `onTimeOut` |
| `initialized` | R | true until the script's first lines (its main code) have run |
| `ispaused` | R | a paused script gets no events and its timers stay due |
| `scripterrors` | R | array of at most 20 error texts, `null` when none |
| `scriptlogmissingfunctions` | RW | log calls to functions that do not exist |
| `maxlooplimit` | RW | loop limit, `100..100000`; only on script objects |
| `joinedclasses` | R | the classes joined by the object |

## Variable and member management

| Function | Behaviour |
|----------|-----------|
| `getdynamicvarnames()`, `getstaticvarnames()`, `getvarnames()` | names of the members, sorted case-insensitively |
| `clearvars()` | removes all dynamic members |
| `clearemptyvars()` | removes only members whose value is `0` or the empty text |
| `copyfrom(object)` | copies the members of another object |
| `getfunctions()` | the object's functions |
| `geteditvarnames()` | names set for the editor |
| `hasfunction(name)` | whether the function exists |
| `isinclass(name)` | exact-case check of joined classes |
| `join(class)`, `leave(class)` | join or leave a class (class names are exact) |
| `objecttype()` | `TScriptVar` or `TStaticVar` |
| `degtorad(deg)`, `radtodeg(rad)` | angle conversion |
| `addarraymember(...)`, `addnamedstring(...)`, `getarraymember(...)` (case-insensitive), `subarray2(...)` | helper members for objects holding array data; unverified details beyond the names |
| `addarray(array)`, `insertarray(index, array)` | append or insert all elements of another array; a variable that was never set, or is empty, becomes an array first (see [arrays](runtime-values.md#9-arrays)) |

## Events

| Function | Behaviour |
|----------|-----------|
| `scheduleevent(delay, eventName, args...)` | calls the event after `delay` seconds |
| `cancelevents(eventName)` | cancels scheduled events of that name |
| `trigger(eventName, args...)` | raises the event on the object; `on` is added when missing |
| `catchevent(object, eventName, handlerName?)` | runs a handler when the **other** object raises the event |
| `ignoreevent(object, eventName)` | stops catching it |

`ignoreevents` (plural, in some help versions) is not implemented.

## Saving and loading data

Files live in the NPC-Server's folders: the script file access applies the folder rights, maps a plain name or a refused file to the folder `scriptfiles/`, and rejects unsafe paths (relative parts `.`/`..`, drive letters, `:` and symbolic links). Modes and flags are truncated to integers.

| Function | Notes |
|----------|-------|
| `loadvars(path)`, `savevars(path, mode)` | members as a text file. `mode` 1 appends |
| `savevarstoarray(sorted)`, `loadvarsfromarray(array)` | members as an array |
| `loadjsonfromstring(text)`, `loadjson(path)` | load JSON into the object |
| `savejsontostring(flags)`, `savejson(path, mode, flags)` | flags `+1` beautify, `+2` force an array for comma text. `mode` 1 appends |
| `loadxmlfromstring(text)`, `loadxml(path)`, `savexmltostring()`, `savexml(path)` | the same for XML |
| `loadstring(path)`, `savestring(path, mode)` | text file as one value (a variable that holds no object) |
| `loadlines(path)`, `savelines(path, mode)` | text file as an array of lines |
| `loadfolder(pattern, recursive)` | the file names that match |

`loadini` is not implemented.

## String methods

Registered on every text value.

| Method | Behaviour |
|--------|-----------|
| `length()` | number of characters |
| `lower()` / `lowercase()`, `upper()` / `uppercase()` | case conversion |
| `trim()` | removes whitespace at both ends |
| `charat(i)` | one character, `""` outside the string |
| `substring(start, len)` | **second argument is a length**, not an end index. `start` is clamped; a negative `len` or one that goes past the end means "to the end"; the default is `-1` (to the end) |
| `pos(text)` / `index(text)` | ordinal, **case-sensitive**; `-1` on a miss. `positions(text)` returns all positions |
| `starts(text)`, `ends(text)` | **case-insensitive** on the server (culture-ignoring-case compare) |
| `tokenize(delims)` | default delimiters are a space and a comma (`" ,"`). Items are trimmed; a quoted item runs to its closing quote; an empty item appears only before a trailing `\n`, `:` or `,` |
| `replace(search, replacement)` / `replaceall(...)` | replaces **all** occurrences; an empty `search` returns the text unchanged |
| `objecttype()` | the empty text |

```gs2
temp.s = "Hello World";
echo(temp.s.substring(6, 5));         // World  (start 6, length 5)
echo(temp.s.starts("hello"));         // 1: case-insensitive
echo(temp.s.pos("world"));            // -1: pos is case-sensitive
```

A text that reads as a quoted comma list gets array-like elements.

## Array methods

| Method | Behaviour |
|--------|-----------|
| `size()` | number of elements. Arrays have **no `size` property** |
| `add(v)` | appends a copy |
| `insert(index, v)` | inserts; an index out of range appends |
| `insertarray(index, array)` | inserts all elements |
| `addarray(array)` | appends all elements |
| `delete(i)` | removes by index; ignored when out of range |
| `remove(v)` | removes the first element equal to `v` |
| `replace(i, v)` | replaces; an index out of range appends |
| `clear()` | empties |
| `index(v)` | position of the first match or `-1` |
| `indices(v)` | all positions |
| `subarray(start, len)` | a **copy**; `start` clamped to `0..size`, `len < 0` or one argument means "to the end" |
| `sortascending()`, `sortdescending()` | by the element's text, case-insensitive |
| `sortbyvalue(name, type, ascending)` | sorts elements that have a member `name`; `type "string"` compares as text, anything else as numbers |
| `new[n]` | an array of `n` elements; the size is clamped to `0..10000` |

Array assignment **copies**; assigning an object stores a reference. Array elements can carry members.

## Static variables

`new TStaticVar()` objects have `destroy()` besides the members above. `objecttype()` returns `TStaticVar`.

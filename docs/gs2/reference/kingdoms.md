# Kingdoms

> Server side. A hosted server needs the script feature `kingdoms`; without it every function does nothing and answers as for an unknown kingdom.

A library for kingdoms (or guilds, clans, factions): members, a tree of ranks with rights, allies and enemies. The server keeps the data and saves every change at once.

## Contents

- [What a kingdom is](#what-a-kingdom-is)
- [Rights](#rights)
- [Asking: the getters](#asking-the-getters)
- [Changing: the statements](#changing-the-statements)
- [Lists and profiles](#lists-and-profiles)
- [Objects: `TKingdom`, `TKingdomRank`, `TKingdomMember`](#objects)
- [The player's kingdom](#the-players-kingdom)
- [Example](#example)
- [The option `kingdomseed`](#the-option-kingdomseed)

## What a kingdom is

| Part | |
| --- | --- |
| id | Names the kingdom in every call: letters, digits, `_` and `-` (`dustari`). |
| title | The name shown to players (`Crescent Pirates`). |
| ranks | A tree. A rank has a **name** (used in calls), a **title** (shown), **rights** (letters) and a parent. The top rank is always named `king`. |
| members | Stored under the player's community name, each with a rank, the time they joined and the time of the rank. A player is in **at most one** kingdom. Guests can never be members. |
| allies, enemies | Two lists of other kingdoms. They are one-sided: `a` may list `b` as an ally while `b` does not list `a`. |

Names of kingdoms, ranks and members are compared without regard to case. Names and titles have at most 100 characters and no `|`, comma or line break.

## Rights

A rank's rights are letters. The library itself asks for six; any other letter is yours to use with `getkingdomhasright`.

| Letter | Allows |
| --- | --- |
| `T` | change the kingdom's title |
| `A` | add and rename members |
| `D` | remove members |
| `G` | give a member a rank |
| `K` | change allies and enemies |
| `R` | add, change and remove ranks |

Rights are **not** inherited in the tree, and no letter includes another. The `king` rank of a new kingdom has `TADGKRMHSPL`.

## Asking: the getters

| Function | Returns |
| --- | --- |
| `getkingdomismember(kingdom, name)` | whether the name is a member of that kingdom |
| `getkingdomisinkingdom(name)` | whether the name is a member of any kingdom |
| `getkingdomhasright(name, letter)` | whether the member's rank has the letter (all of them, when several are given); false for someone in no kingdom |
| `getkingdomisally(kingdom, name)` | whether `kingdom` lists the name's kingdom as an ally |
| `getkingdomisenemy(kingdom, name)` | the same for its enemies |
| `getkingdomrankname(name)`, `getkingdomranktitle(name)`, `getkingdomrankrights(name)` | the name, title and rights of the member's rank; empty for someone in no kingdom |

`name` is a member's name (the community name). A player object may be given instead.

## Changing: the statements

Most statements act on **the kingdom of the current player** (`player`, or the player of a `with (somePlayer) { }` block) and need a right of that player's rank. Without a player, in a timer for example, they do nothing; put them in `with (findplayer("account")) { ... }`.

**A refused call is silent.** Ask a getter afterwards to know whether it worked.

| Statement | What it does | Right |
| --- | --- | --- |
| `kingdomadd(kingdom)` | Makes a kingdom: its title is its id, it has the `king` rank and no members. Nothing if the id is taken or not allowed. | none, no player needed |
| `kingdomremove(kingdom)` | Deletes the kingdom; its members belong to none and other kingdoms' lists forget it. | none, no player needed |
| `kingdomjoin(kingdom)` | The player becomes a member with the default rank. Nothing for a guest or someone already in a kingdom. | none |
| `kingdomsettitle(title)` | The kingdom's title. | `T` |
| `kingdomaddmember(name)` | Adds a member with the default rank. They need not be online; the name is not checked. | `A` |
| `kingdomrenamemember(old, new)` | Changes the name a member is stored under. | `A` |
| `kingdomremovemember(name)` | Removes a member. Anyone may remove **themselves**. | `D` for another |
| `kingdomsetrank(name, rank)` | Gives a member a rank (its name, or a title only one rank has). | `G` |
| `kingdomaddrank(rank)` | A new rank below `king`, titled like its name, without rights. | `R` |
| `kingdomremoverank(rank)` | Removes a rank; its members and child ranks go to its parent. Not `king`. | `R` |
| `kingdomrenamerank(old, new)` | Renames a rank. Not `king`. | `R` |
| `kingdomsetranktitle(rank, title)` | The rank's title. | `R` |
| `kingdomsetrankrights(rank, letters)` | The rank's rights, letters only. | `R` |
| `kingdomsetrankparent(rank, parent)` | Moves a rank in the tree. Not `king`, and not below itself. | `R` |
| `kingdomaddally(kingdom)`, `kingdomaddenemy(kingdom)` | Puts the kingdom on that list and takes it off the other. | `K` |
| `kingdomremoveally(kingdom)`, `kingdomremoveenemy(kingdom)` | Takes it off the list. | `K` |
| `kingdommessage(text)` | Sends `<rank title> <account>: <text>` to every online member of the player's kingdom, in the F2 window. | none |
| `kingdommessage2(kingdom, text)` | Sends the text as it is to the online members of the named kingdom. | none, no player needed |

- **The default rank**: the first member of a kingdom gets `king`. Later ones get the kingdom's default rank, or else the lowest rank of the tree. A new kingdom has only `king`, so **everyone who joins is a king** until a rank is added.
- **The last king stays**: the only holder of `king` cannot be removed or given another rank.
- Statements that ask for no right check nothing about who calls them. Guard `kingdomadd`, `kingdomremove` and `kingdomjoin` in your script.

## Lists and profiles

Each of these gives its answer in two ways: as **variables of `this`**, and as the **value** of the call. The value of a list is an array of [objects](#objects); the value of a profile is the same array of texts as its variable. An empty kingdom argument means the player's own kingdom.

The `this.` variables of a list are numbered from 0 and each is an array of texts. The ones of an earlier call are removed first, so loop until one is empty.

| Function | Variables | Each one holds |
| --- | --- | --- |
| `kingdomlistmembers(kingdom)` | `this.member0`, `this.member1`, ... | account, rank name, rank title, join date |
| `kingdomlistrankmembers(rank)` | `this.member0`, ... | the same, only of that rank (`"rank"` or `"kingdom.rank"`) |
| `kingdomlistranks(kingdom)` | `this.rank0`, ... | name, title, rights, parent's name, number of members, depth in the tree (`king` is 0); parents come first |
| `kingdomlistallies(kingdom)` | `this.ally0`, ... | kingdom id, title, number of members |
| `kingdomlistenemies(kingdom)` | `this.enemy0`, ... | the same |
| `kingdomlistkingdoms()` | `this.kingdom0`, ... | the same, for every kingdom |

| Function | Variable | Holds |
| --- | --- | --- |
| `kingdomprofilemember(name)` | `this.profile` | name, kingdom id, kingdom title, join date, rank name, rank title, rights, rank date. Empty texts for someone in no kingdom |
| `kingdomprofilekingdom(kingdom)` | `this.kingdomprofile` | id, title, members, ranks, (empty), allies, (empty), enemies |
| `kingdomprofilerank("kingdom.rank")` | `this.rankprofile` | name, title, rights, parent's name. Without a dot, a rank of the player's kingdom |

Dates are texts of the form `yyyy-MM-dd HH:mm`, in UTC.

```gs2
function listMembers(kingdom) {
  kingdomlistmembers(kingdom);
  for (temp.i = 0; this.("member" @ temp.i) != ""; temp.i++) {
    temp.m = this.("member" @ temp.i);
    echo(temp.m[0] @ " is " @ temp.m[2]);
  }
}
```

The same with the call's value:

```gs2
function listMembers(kingdom) {
  for (temp.m : kingdomlistmembers(kingdom))
    echo(temp.m.account @ " is " @ temp.m.rank.title);
}
```

## Objects

`kingdomgetkingdom(kingdom)` returns a `TKingdom`, or nothing for an unknown one.

| Object | Members |
| --- | --- |
| `TKingdom` | `name` (the id), `title` (read and write), `allies`, `enemies`, `members`, `ranks` (arrays) |
| `TKingdomRank` | `name`, `title` and `rights` (read and write), `kingdom`, `parent` (nothing for `king`) |
| `TKingdomMember` | `account`, `kingdom`, `rank`, `kingdomjointime`, `rankjointime` (Unix times, like `timevar2`) |

- There is one object per kingdom, rank and member, so they can be compared: `if (player.kingdom == other.kingdom)`, `if (a.kingdom in b.kingdom.allies)`.
- Every read asks for the current data. The object of a rank that was removed or renamed reads empty.
- Assigning `title` or `rights` asks for **no right**: check it yourself first.

## The player's kingdom

| Member | |
| --- | --- |
| `player.kingdom` | The player's `TKingdom`, nothing (`null`) when in none |
| `player.rank` | Their `TKingdomRank` |
| `player.kingdommember` | Their `TKingdomMember`, for the join times |

## Example

```gs2
// A database NPC or weapon, server side. Players make a kingdom, join it and talk in it.
function onPlayerChats() {
  temp.words = player.chat.tokenize();
  if (temp.words[0] == "/found" && !getkingdomisinkingdom(player.communityname)) {
    temp.id = temp.words[1].lower();
    if (kingdomgetkingdom(temp.id) != null) {
      player.chat = "That kingdom exists already";
      return;
    }
    kingdomadd(temp.id);
    kingdomjoin(temp.id);               // the first member is the king
    kingdomaddrank("member");           // so that later members are not kings
    kingdomsetranktitle("member", "Member");
    if (getkingdomismember(temp.id, player.communityname))
      player.chat = "You founded " @ temp.id;
  }
  else if (temp.words[0] == "/k") {
    kingdommessage(player.chat.substring(3));
  }
}
```

## The option `kingdomseed`

The server option `kingdomseed = dustari,forest` makes the named kingdoms when the server has none at its start. Each gets the ranks `king` and `member` (`pirates` gets a larger tree of its own). Once any kingdom exists the option does nothing. While it is set, the flag `serverr.kingdomnames` is filled with the ids if it is empty.

## See also

- [Server objects: player](server-objects-player.md)
- [Server globals: game](server-globals-game.md)

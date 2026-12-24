# Discord bots (`TDiscordBot`)

> Alpaxis addition, server side.

A server-side script can run a Discord bot: answer slash commands, post to channels, react to what happens on a Discord server, and tie it all to the game. It covers slash and context-menu commands, buttons, select menus, modals and autocomplete, messages with embeds and files, reactions, threads, polls, webhooks, scheduled events, direct messages, roles and moderation, the bot's presence, and any other route of Discord's API through [`request`](#any-route-of-discords-api).

## Contents

- [Quick start](#quick-start)
- [Where a bot runs](#where-a-bot-runs)
- [Things to know first](#things-to-know-first)
- [Properties](#properties)
- [Functions](#functions): [connection](#the-connection), [any route](#any-route-of-discords-api), [messages](#messages), [members and moderation](#members-and-moderation), [commands](#commands), [interactions](#interactions), [polls](#polls), [webhooks](#webhooks), [scheduled events](#scheduled-events), [channels and roles](#channels-and-roles), [forum posts, announcements, reactions, members, invites](#forum-posts-announcements-reactions-members-invites), [waiting](#waiting-for-an-answer), [permissions, cooldowns and the cache](#permissions-cooldowns-and-the-cache), [builders](#builders-and-helpers)
- [Events](#events)
- [Intents](#intents)
- [Permissions](#permissions)
- [Requests (`TDiscordRequest`)](#requests-tdiscordrequest)
- [Examples](#examples)
- [Limits](#limits)

## Quick start

1. **Make the bot on Discord.** In the [Developer Portal](https://discord.com/developers/applications): New Application, then
   **Bot**: Reset Token and copy it (it is the bot's password: whoever has it controls the bot). On the same page, switch on the
   **privileged intents** the bot needs: *Message Content* to read what people write (not needed for slash commands), *Server
   Members* for joins, leaves and member lists, *Presence* for online states. Then **OAuth2 → URL Generator**: the scopes `bot` and
   `applications.commands`, the permissions the bot needs (Send Messages, Embed Links, Attach Files, Add Reactions, Manage Roles,
   Kick Members ...), and open the link to invite the bot to your Discord server.
2. **Keep the token out of scripts.** A token written in a script's source is seen by everyone who may read scripts. Put it in a
   file the server's scripts may read and players may not download, and read it when the bot connects. Scripts read only folders
   the account `(npcserver)` has a read right for: on a new server that is `databases/*` (and `levels/*`, which
   players can download: never there). So: in the RC's file browser make the folder `databases` and upload `discord-token.txt`
   with the token alone in it (your RC account needs `rw databases/*`), then:

   ```gs2
   temp.token.loadstring("databases/discord-token.txt");
   this.bot.connect(temp.token.trim());
   ```

   Another folder works once `(npcserver)` has a read right for it (RC: Accounts, `(npcserver)`, Folder Rights, a line such as
   `r data/discord/*`). A file the scripts may not read reads as empty text, and `connect` then says *no bot token was given*.

3. **Write the bot** in a server-side script: a database NPC (the Control-NPC or one of its own) is the usual place, because it
   lives as long as the server does.

   ```gs2
   function onCreated() {
     this.bot = new TDiscordBot("Bot");
     this.bot.intents = this.bot.intentsof("guilds, guild_messages, message_content");
     temp.token.loadstring("databases/discord-token.txt");
     this.bot.connect(temp.token.trim());
   }

   function Bot.onReady(bot) {
     sendtorc("Discord: logged in as " @ bot.username);
     bot.createcommand("online", "Who is online in the game");
     bot.setpresence("online", "Playing with " @ allplayers.size() @ " players", 0);
   }

   function Bot.onSlashCommand(bot, id, token, command, channelid, userid, username, optionsjson) {
     if (command == "online")
       bot.replyinteraction(id, token, allplayers.size() @ " players and staff are on the server.", false);
   }

   function Bot.onDisconnected(bot, reason) {
     sendtorc("Discord: the bot stopped: " @ reason);
   }
   ```

4. **On a hosted server**, ask for the script feature **Web requests** (`http`) on the ServerHQ tab first; see [Where a bot runs](#where-a-bot-runs).

## Where a bot runs

- **The script that makes it owns it.** `new TDiscordBot("Bot")` makes a global object named `Bot`; its events call that script's `function Bot.onEvent(bot, ...)`. A class the bot joined (`bot.join("x")`) gets them too, with `this` the bot. When the script is saved again or removed, its bot disconnects without an event: connect it again in `onCreated`. When the server restarts, the bot connects again with the script.
- **One bot per token.** Discord lets one connection run a token; a second `connect` with the same token on another server makes the two take turns being thrown off. A bot that should serve several game servers runs on one of them.
- **Hosted servers** need the script feature **`http`** ("Web requests"). Without it `connect` raises `onDisconnected` with *this server does not have the script feature 'http'*. A bot counts as one of a hosted server's 32 open sockets. Servers the network does not host have every feature.

## Things to know first

**Ids are texts.** Discord's ids (users, channels, guilds, messages, interactions) are numbers of 17 to 20 digits, more than a
script's numbers keep exactly. They come to the script as texts and go back as texts: keep them in quotes and never do arithmetic
on them. Two texts compare as texts, so `if (msg.author.id == "123456789012345678")` is right; `if (msg.author.id == 123456789012345678)`
(without quotes) compares rounded numbers and can match a different id.

**Discord's data comes as objects.** Every event's data, and `req.json`, is an object read with dots, made the way
`loadjsonfromstring` makes one: `msg.author.username`, `msg.embeds.size()`, `interaction.data.options[0].value`. Discord's `true`
and `false` read as `1` and `0`, `null` as `0` or the empty text.

**`name` is `xmlname`.** Every GS2 object has its own `name` (the object's name), so a JSON field `name` is kept as `xmlname`: a guild's name is `guild.xmlname`, a channel's `channel.xmlname`, a command's `interaction.data.xmlname`. The
same in the other direction: an object you build with `xmlname` is sent with the field `name`.

**Messages, embeds and components** go to Discord as one of three things:

- a plain text: the message's content (`bot.sendmessage(channel, "Hello")`);
- a JSON text: sent as it is (`"{\"content\":\"Hi\",\"tts\":false}"`);
- an object (or array) you built: written as JSON the way `savejsontostring` writes it. GS2 has no `true`/`false`, so in what you
  build the `0` and `1` of Discord's yes-or-no fields are written as `false` and `true`: `tts`, `required`, `inline`, `disabled`,
  `nsfw`, `autocomplete`, `dm_permission`, `default`, `replied_user`, `spoiler`, `mentionable`, `hoist`, `locked`, `archived`,
  `invitable`, `deaf`, `mute`, `allow_multiselect`, `fail_if_not_exists`, `enforce_nonce`. For any other yes-or-no field, use a
  JSON text.

```gs2
temp.embed = new TStaticVar();
temp.embed.title = "Event tonight";
temp.embed.description = "Capture the flag at 20:00 in the town square";
temp.embed.color = 0xF1C40F;            // a colour as a number
temp.field = new TStaticVar();
temp.field.xmlname = "Prize";           // "name" is written as xmlname
temp.field.value = "1,000 gralats";
temp.field.inline = true;               // sent as true
temp.embed.fields = {temp.field};
temp.msg = new TStaticVar();
temp.msg.content = "@here";
temp.msg.embeds = {temp.embed};
bot.sendmessage("123456789012345678", temp.msg);
```

**Text and emoji.** Discord speaks UTF-8. Save scripts that write accents or emoji (`"Grüße 🎉"`) as UTF-8: the bot sends a text's
bytes as UTF-8 when they are, and as Latin-1 otherwise (a text typed in an older client). What comes from Discord is UTF-8 and goes
back unchanged, emoji included.

**A parameter called `name`.** `name` is a reserved variable name: a function parameter called `name` reads the script's own name instead of the value passed. The tables below list some event arguments as `name`; call yours something else: `function Bot.onCommandCreated(bot, commandid, cmdname)`.

**Discord's three seconds.** An interaction (a slash command, a button, a menu, a modal) must be answered within 3 seconds, or the
user sees "The application did not respond". When the answer takes longer (a web request, a database), call `deferinteraction`
first and send the answer later with `editreply` (up to 15 minutes).

## Properties

| Property | |
| --- | --- |
| `intents` | The gateway intents `connect` asks for (a number; read and write). Default 1 (guilds only: enough for slash commands and interactions). Use `intentsof`. |
| `isconnected` | 1 while the bot's session is ready. |
| `userid`, `username` | The bot's own user, once ready. |
| `applicationid` | The bot's application, once ready (its commands belong to it). |
| `guilds` | The ids of the Discord servers the bot is in (from the cache). |
| `latency` | How long Discord took to acknowledge the last heartbeat, in milliseconds; -1 before the first. |
| `error` | The last problem: a refused call, a refused value, why the connection ended. |
## Functions

Ids are texts; *req* means the function returns its `TDiscordRequest`. Arguments in brackets may be left out. *Message* is a text,
a JSON text or an object ([details](#things-to-know-first)); *files* is a path of the server's folders, or a list of them, read with
the folder rights of the scripts' account `(npcserver)` and sent as attachments (25 MB together at most; Discord's own limit depends on the Discord server).

### The connection

| Function | |
| --- | --- |
| `connect(token)` | Connects; `onReady` follows, or `onDisconnected` with why not. A connection already there ends first, without an event. |
| `disconnect()` | Ends the connection without an event. `connect` may be called again. |
| `objecttype()` | `TDiscordBot` (a request answers `TDiscordRequest`). |
| `destroy()` | Ends the connection without an event and forgets the object. |
| `intentsof(names)` | The intents of names separated by commas (below); `default` (every intent but the privileged ones) and `all` are sets; numbers are added as they are. -1 with `error` for an unknown name. |
| `setpresence(status [, text, type, url])` | The status: `online`, `idle`, `dnd`, `invisible`, `offline`; the activity's text and type: 0 Playing, 1 Streaming (with the stream's `url`), 2 Listening to, 3 Watching, 4 a custom status, 5 Competing in. Kept for the bot's next connections. 1, or 0 with `error`. |
| `requestmembers(guildid [, query, limit])` | Asks for a guild's members whose name starts with `query` (empty: all, which needs the guild members intent); they come in `onGuildMembersChunk(bot, data)`. 1, or 0 with `error`. |
| `getguild(guildid)` | A guild the bot is in, from the cache: its fields as Discord sent them, with `channels`, `threads` and `roles` (no members); 0 for another. |
| `getchannel(channelid)` | A channel or thread of those guilds, from the cache; 0 for another. |

### Any route of Discord's API

| Function | |
| --- | --- |
| `request(method, path [, body, files, reason])` *req* | Calls any route of [Discord's API](https://discord.com/developers/docs/reference): `GET`, `POST`, `PUT`, `PATCH`, `DELETE`; a path below the API (`/guilds/123/roles`, with a query: `/guilds/123/members?limit=100`); a body (JSON text or object); files; an audit log reason (shown in the Discord server's audit log). The path may not name another host or leave the API. |

### Messages

| Function | |
| --- | --- |
| `sendmessage(channelid, message [, files])` *req* | Posts a message. Then `onMessageSent(bot, channelid, messageid)` or `onMessageSendFailed(bot, channelid, error)`. |
| `editmessage(channelid, messageid, message [, files])` *req* | Changes a message the bot posted. |
| `deletemessage(channelid, messageid [, reason])` *req* | Deletes a message (another's needs Manage Messages). |
| `getmessage(channelid, messageid)` *req* | Reads a message. |
| `getmessages(channelid [, limit, before])` *req* | Reads the last messages (1 to 100, default 50), those before a message when one is named; `req.json` is the list, newest first. |
| `bulkdelete(channelid, messageids [, reason])` *req* | Deletes 2 to 100 messages of the last two weeks (a list of ids). |
| `addreaction(channelid, messageid, emoji)` *req* | The bot reacts: a Unicode emoji (`"👍"`), or a Discord server's emoji as `name:id`. |
| `removereaction(channelid, messageid, emoji [, userid])` *req* | Takes the bot's reaction off, or a user's (needs Manage Messages). |
| `pinmessage(channelid, messageid [, reason])`, `unpinmessage(...)` *req* | Pins and unpins. |
| `sendtyping(channelid)` *req* | "Bot is typing..." for ten seconds or until it posts. |
| `senddm(userid, message [, files])` *req* | A direct message (the user must share a Discord server with the bot and allow DMs). |
| `createthread(channelid, name [, messageid, archiveminutes])` *req* | A thread on a message, or a public thread in the channel; archived after 60, 1440 (default), 4320 or 10080 minutes without messages. |

### Members and moderation

The bot needs the permission, and its highest role must be above the member's.

| Function | |
| --- | --- |
| `getmember(guildid, userid)` *req* | A member: `req.json.user`, `.nick`, `.roles` (ids), `.joined_at`. |
| `addrole(guildid, userid, roleid [, reason])`, `removerole(...)` *req* | Gives or takes a role. |
| `kick(guildid, userid [, reason])` *req* | Removes a member (they may join again). |
| `ban(guildid, userid [, deletemessageseconds, reason])` *req* | Bans, deleting their messages of the last seconds given (at most 604800, seven days). |
| `unban(guildid, userid [, reason])` *req* | Lifts a ban. |
| `timeout(guildid, userid, seconds [, reason])` *req* | Times a member out (at most 28 days); 0 lifts it. |
| `setnickname(guildid, userid, nickname [, reason])` *req* | A member's nickname; the bot's own when `userid` is empty; an empty nickname takes it away. |

### Commands

Global commands may take a moment to show; a Discord server's show at once, which makes them the ones to try things with.

| Function | |
| --- | --- |
| `createcommand(name, description [, options, guildid])` *req* | Makes (or replaces) a slash command: options as Discord's list (JSON text or array of objects); global, or a Discord server's when `guildid` is given. Then `onCommandCreated(bot, commandid, name)` or `onCommandCreateFailed(bot, name, error)`. |
| `createcommand(command [, guildid])` *req* | The same with the command's whole JSON (text or object): every field, such as `default_member_permissions`, `contexts`, and context-menu commands (`type` 2 for a user's menu, 3 for a message's). |
| `deletecommand(commandid [, guildid])` *req* | Deletes a command. |
| `getcommands([guildid])` *req* | Reads the commands. |
| `setcommands(commands [, guildid])` *req* | Replaces all commands with a list (Discord's bulk overwrite: those left out are deleted). The quickest way to keep commands in step with a script: call it in `onReady`. |

### Interactions

The `id` and `token` are those of the event.

| Function | |
| --- | --- |
| `replyinteraction(id, token, message [, ephemeral, files])` *req* | Answers with a message; only the user sees it when `ephemeral` is true. Then `onInteractionReplied(bot, id)` or `onInteractionReplyFailed(bot, id, error)`. |
| `deferinteraction(id, token [, ephemeral])` *req* | The answer comes later (up to 15 minutes): "Bot is thinking..." for a command or a modal, a silent acknowledgement for a button or menu. Then `editreply` or `followup`. |
| `updateinteraction(id, token, message [, files])` *req* | For a button or menu: changes the message it is on (instead of answering). |
| `showmodal(id, token, modal)` *req* | Opens a form: `custom_id`, `title`, `components` (rows of text inputs). `onModalSubmit` follows when it is sent. |
| `autocomplete(id, token, choices)` *req* | Answers an autocomplete with up to 25 choices, each `name` (shown) and `value`. |
| `editreply(token, message [, files])` *req* | Changes the first answer, or fills a deferred one. |
| `deletereply(token)` *req* | Deletes the first answer. |
| `followup(token, message [, ephemeral, files])` *req* | Another message after the first answer. |

### Polls

Votes come as `onMessagePollVoteAdd(bot, data)` and `onMessagePollVoteRemove(bot, data)` (`data.user_id`, `data.message_id`, `data.answer_id`; needs the `guild_message_polls` intent). The final counts are in `onMessageUpdate`'s `data.poll.results` when the poll ends.

| Function | |
| --- | --- |
| `createpoll(channelid, question, answers [, hours, multiselect])` *req* | Posts a poll: 1 to 10 answers, each a text or a list of a text and an emoji (`{"Treasure hunt", "💰"}`); open 1 to 768 hours (default 24); several answers each when `multiselect`. Then `onMessageSent` or `onMessageSendFailed`, as `sendmessage`. |
| `endpoll(channelid, messageid)` *req* | Ends the bot's poll at once. |
| `getpollvoters(channelid, messageid, answerid [, limit])` *req* | The users who voted for an answer (ids start at 1; up to 100). |

### Webhooks

A webhook posts under any name and picture: one line per player, under their account and head, in a game chat bridge.

| Function | |
| --- | --- |
| `createwebhook(channelid, name [, reason])` *req* | Makes a webhook: keep `req.json.id` and `req.json.token`. |
| `getwebhooks(channelid)` *req* | A channel's webhooks. |
| `deletewebhook(webhookid [, reason])` *req* | Deletes a webhook. |
| `sendwebhook(webhookid, webhooktoken, message [, username, avatarurl, files])` *req* | Posts through the webhook; `req.json` is the message. |

### Scheduled events

Times are Unix times (`timevar2`).

| Function | |
| --- | --- |
| `createevent(guildid, name, start [, end, description, location, channelid])` *req* | Makes an event: in a voice or stage channel when `channelid` is given, else at `location`, which needs an `end`. |
| `editevent(guildid, eventid, fields [, reason])` *req* | Changes its fields with Discord's names (`name`, `description`, `status`: 2 starts it, 3 ends it, 4 cancels it). |
| `deleteevent(guildid, eventid)` *req* | Deletes an event. |
| `getevents(guildid)` *req* | A guild's events, each with `user_count`. |
| `geteventusers(guildid, eventid [, limit])` *req* | The users interested (up to 100), with their members. |

### Channels and roles

Permissions are names separated by commas (`"view_channel, send_messages"`, the list [below](#permissions)) or a number.

| Function | |
| --- | --- |
| `createchannel(guildid, name [, type, parentid, reason])` *req* | Makes a channel: `text` (default), `voice`, `category`, `announcement`, `stage`, `forum`, `media` or Discord's number; in a category when `parentid` is given. |
| `editchannel(channelid, fields [, reason])` *req* | Changes its fields with Discord's names (`name`, `topic`, `position`, `parent_id`, `rate_limit_per_user` ...). |
| `deletechannel(channelid [, reason])` *req* | Deletes a channel or thread. |
| `setpermission(channelid, targetid, ismember, allow [, deny, reason])` *req* | A channel's overwrite for a role (or a member when `ismember`): what it allows and denies. |
| `removepermission(channelid, targetid [, reason])` *req* | Takes the overwrite away. |
| `createrole(guildid, name [, color, permissions, hoist, mentionable, reason])` *req* | Makes a role: colour as a number or `#rrggbb`; shown apart in the member list when `hoist`. |
| `editrole(guildid, roleid, fields [, reason])` *req* | Changes its fields with Discord's names. |
| `deleterole(guildid, roleid [, reason])` *req* | Deletes a role. |

### Forum posts, announcements, reactions, members, invites

| Function | |
| --- | --- |
| `createforumpost(channelid, title, message [, tags, files])` *req* | A new post in a forum channel: its title, first message and tags (a list of tag ids). |
| `crosspost(channelid, messageid)` *req* | Publishes an announcement channel's message to the channels that follow it. |
| `getreactions(channelid, messageid, emoji [, limit])` *req* | The users who reacted with an emoji (up to 100). |
| `searchmembers(guildid, query [, limit])` *req* | Members whose user name or nickname starts with `query` (up to 1000); needs no privileged intent. |
| `createinvite(channelid [, maxage, maxuses, unique, reason])` *req* | An invite: lasts `maxage` seconds (0 for ever; a day when left out), `maxuses` uses (0 without a limit); `req.json.code` is the code (`discord.gg/<code>`). |

### Waiting for an answer

Each returns a `TDiscordRequest` answered by the next matching event (status 200, `req.json` the event's data), or with status 0 when nothing came in time (default 60 seconds, at most 900). Empty values match anything; the bot's own messages and reactions never match. Wait with `waitfor(req, "onReceiveData", seconds)`.

| Function | |
| --- | --- |
| `waitformessage([channelid, userid, seconds])` *req* | The next message. `req.json.content`, `req.json.author.id`. |
| `waitforreaction(messageid [, userid, emoji, seconds])` *req* | The next reaction to a message. `req.json.emoji.xmlname`, `req.json.user_id`. |
| `waitforcomponent(messageid [, userid, seconds])` *req* | The next button or menu used on a message: `req.json` is the interaction, still to be answered (`replyinteraction` or `updateinteraction` with `req.json.id` and `req.json.token`). `onComponent` is raised for it too. |

```gs2
function Bot.onSlashCommand(bot, id, token, command, channelid, userid) {
  if (command != "reset") return;
  bot.replyinteraction(id, token, "Answer below.", true);
  temp.msg.content = bot.mention(userid) @ " reset your stats?";
  temp.msg.components = {bot.row(bot.button("yes", "Reset", "danger"), bot.button("no", "Cancel"))};
  temp.sent = bot.sendmessage(channelid, temp.msg);
  if (!waitfor(temp.sent, "onReceiveData", 10) || temp.sent.status != 200) return;
  temp.click = bot.waitforcomponent(temp.sent.json.id, userid, 30);
  if (waitfor(temp.click, "onReceiveData", 31) && temp.click.status == 200)
    bot.updateinteraction(temp.click.json.id, temp.click.json.token, temp.click.json.data.custom_id == "yes" ? "Done." : "Cancelled.");
}
```

### Permissions, cooldowns and the cache

The cache holds the bot's guilds, channels, threads and roles, and every user and member seen in an event (messages, interactions, members joining, `requestmembers`), up to 50000.

| Function | |
| --- | --- |
| `haspermission(guildid, userid, permissions [, channelid, member])` | 1 when the member has every permission named, in the channel when one is given (a thread counts as its parent), worked out as Discord does: the owner and administrators have all; then the roles; then the channel's overwrites. 0 when not; -1 with `error` when the guild, channel or member is not known. The member comes from the cache, or pass it (`message.member`, `interaction.member`, `req.json` of `getmember`). |
| `permissionsof(guildid, userid [, channelid, member])` | The names of the member's permissions, worked out the same way. |
| `cooldown(name, userid, seconds)` | 0 when the user's cooldown of `name` is over, and it starts again for `seconds`; else the seconds left. |
| `getuser(userid)` | A user from the cache, as an object; 0 for another. |
| `getcachedmember(guildid, userid)` | A member from the cache (`.roles`, `.nick`, `.user`); 0 for another. |
| `getrole(guildid, roleid)` | A role from the cache (`.xmlname`, `.color`, `.permissions`); 0 for another. |
| `membercount(guildid)` | The guild's member count (kept up to date with the `guild_members` intent); -1 for a guild the bot is not in. |

```gs2
function Bot.onSlashCommand(bot, id, token, command, channelid, userid, username, optionsjson, interaction) {
  if (command == "clear" && bot.haspermission(interaction.guild_id, userid, "manage_messages", channelid, interaction.member) != 1)
    return bot.replyinteraction(id, token, "You may not do that.", true);
  temp.wait = bot.cooldown(command, userid, 30);
  if (temp.wait > 0)
    return bot.replyinteraction(id, token, "Try again " @ bot.timestamp(timevar2 + temp.wait, "R") @ ".", true);
}
```

### Builders and helpers

Each builder returns an object to put in a message (`temp.msg.embeds = {...}`, `temp.msg.components = {...}`).

| Function | |
| --- | --- |
| `button(customid, label [, style, emoji, disabled])` | A button: `primary` (default), `secondary`, `success`, `danger`, or `link` (then `customid` is the URL). The emoji is Unicode or `name:id`. |
| `select(customid, options [, placeholder, min, max])` | A select menu: each option a text, a list of a label, a value and a description, or an option object. |
| `row(components...)` | An action row: up to five buttons, or one select menu. |
| `embed(title [, description, color, url])` | An embed; set more with Discord's names (`temp.e.footer.text`, `temp.e.thumbnail.url`, `temp.e.fields`). |
| `embedfield(name, value [, inline])` | A field for `embed.fields`. |
| `mention(userid)`, `rolemention(roleid)`, `channelmention(channelid)` | `<@id>`, `<@&id>`, `<#id>`. |
| `parsemention(text)` | The id in a mention, or a text of digits as it is; empty for another. |
| `timestamp(time [, style])` | A time Discord shows in each reader's time zone: `t` 16:20, `T` 16:20:30, `d` 20/04/2021, `D` 20 April 2021, `f` (default) 20 April 2021 16:20, `F` with the weekday, `R` in 2 hours. |

```gs2
temp.e = this.bot.embed("Server status", allplayers.size() @ " online", "#3BA55C");
temp.e.fields = {this.bot.embedfield("Uptime", int(timevar2 - this.started) @ " s", true)};
temp.msg.embeds = {temp.e};
this.bot.sendmessage(this.statuschannel, temp.msg);
this.bot.createpoll(this.statuschannel, "Next event?", {{"PvP tournament", "⚔️"}, {"Treasure hunt", "💰"}}, 24);
```

## Events

Every event calls `function Bot.onEvent(...)` of the script that made the bot (with `Bot` the object's name). The bot is always the
first argument; a function may take fewer arguments than the event has.

| Event | Arguments | When |
| --- | --- | --- |
| `onReady` | `bot, data` | The session is ready (Discord's `READY`: `data.user`, `data.guilds`, `data.session_id`). Make commands and set the presence here. Not raised again when a lost connection is resumed. |
| `onResumed` | `bot, data` | A lost connection was resumed: no event was missed. |
| `onReconnecting` | `bot, reason` | The connection was lost; the bot connects again by itself (after 1, 2, 5, 10, 30, then 60 seconds). |
| `onDisconnected` | `bot, reason` | The bot stopped for good: Discord refused the token (close code 4004) or intents it is not allowed (4014), the server lacks the `http` feature, or it has no socket left. `bot.error` says the same. Not raised by `disconnect`, `destroy` or the script's replacement. |
| `onMessage` | `bot, channelid, authorid, username, content, message` | A message, not the bot's own (needs the guild messages or direct messages intent; `content` is empty without the message content intent, but for messages that mention the bot). `message` is the whole message: `message.guild_id`, `message.member.roles`, `message.attachments`, `message.referenced_message`... |
| `onSlashCommand` | `bot, id, token, command, channelid, userid, username, optionsjson, interaction` | A slash command or a context-menu command was used. `optionsjson` is the options as JSON (`loadjsonfromstring` it); `interaction.data.options` has them as objects; for a context menu, `interaction.data.target_id` is the user or message. |
| `onComponent` | `bot, id, token, customid, channelid, userid, username, valuesjson, interaction` | A button was pressed or a select menu chosen: `customid` is the component's `custom_id`, `valuesjson` the chosen values (a JSON list; `[]` for a button). |
| `onAutocomplete` | `bot, id, token, command, option, value, interaction` | The user is typing in an option with `autocomplete`: the option's name and what is typed so far. Answer with `autocomplete`. |
| `onModalSubmit` | `bot, id, token, customid, channelid, userid, username, fieldsjson, interaction` | A modal was sent: `fieldsjson` is one JSON object, each field's `custom_id` and its value (`{"reason":"Spam","days":"3"}`). |
| `onResponse` | `bot, req` | Every call of the API was answered (or failed). |
| `onMessageSent`, `onMessageSendFailed` | `bot, channelid, messageid` / `bot, channelid, error` | After `sendmessage`. |
| `onCommandCreated`, `onCommandCreateFailed` | `bot, commandid, name` / `bot, name, error` | After `createcommand`. |
| `onInteractionReplied`, `onInteractionReplyFailed` | `bot, id` / `bot, id, error` | After `replyinteraction`. |
| `onEvent` | `bot, eventname, data` | Every gateway event, with Discord's name (`MESSAGE_REACTION_ADD`). |
| `on` + the event's name | `bot, data` | Every gateway event also calls its own function: `GUILD_MEMBER_ADD` calls `onGuildMemberAdd(bot, data)`, `MESSAGE_REACTION_ADD` `onMessageReactionAdd`, `MESSAGE_CREATE` `onMessageCreate` (the bot's own messages too), `MESSAGE_UPDATE` `onMessageUpdate`, `MESSAGE_DELETE` `onMessageDelete`, `GUILD_CREATE` `onGuildCreate`, `INTERACTION_CREATE` `onInteractionCreate`, `VOICE_STATE_UPDATE` `onVoiceStateUpdate`, `PRESENCE_UPDATE` `onPresenceUpdate`, `THREAD_CREATE` `onThreadCreate` ... ([Discord's list](https://discord.com/developers/docs/events/gateway-events#receive-events)). |

An event larger than 1 MB (a big Discord server's `GUILD_CREATE` with its member list) reaches the script without its `members`,
`presences` and `voice_states`; ask for members with `requestmembers` or `getmember`.

## Intents

The events Discord sends depend on the intents the bot asks for. **Privileged** ones must also be switched on in the Developer
Portal (Bot page), or Discord closes the connection (`onDisconnected`: close code 4014).

| Name | Bit | Gives |
| --- | --- | --- |
| `guilds` | 1 | the bot's Discord servers, channels, threads, roles (`GUILD_CREATE` ...). Default. |
| `guild_members` (privileged) | 2 | members joining, leaving, changing (`GUILD_MEMBER_ADD`, `_REMOVE`, `_UPDATE`); `requestmembers` of everyone |
| `guild_moderation` | 4 | bans and the audit log |
| `guild_expressions` | 8 | emoji and stickers |
| `guild_integrations`, `guild_webhooks`, `guild_invites` | 16, 32, 64 | integrations, webhooks, invites |
| `guild_voice_states` | 128 | who joins and leaves voice channels |
| `guild_presences` (privileged) | 256 | online states and activities (`PRESENCE_UPDATE`) |
| `guild_messages` | 512 | messages in Discord servers (`MESSAGE_CREATE`, `_UPDATE`, `_DELETE`) |
| `guild_message_reactions` | 1024 | reactions (`MESSAGE_REACTION_ADD`, `_REMOVE`) |
| `guild_message_typing` | 2048 | typing (`TYPING_START`) |
| `direct_messages`, `direct_message_reactions`, `direct_message_typing` | 4096, 8192, 16384 | the same in DMs |
| `message_content` (privileged) | 32768 | the text, embeds and attachments of messages (without it `content` is empty) |
| `guild_scheduled_events` | 65536 | scheduled events |
| `auto_moderation_configuration`, `auto_moderation_execution` | 1048576, 2097152 | AutoMod |
| `guild_message_polls`, `direct_message_polls` | 16777216, 33554432 | poll votes |

## Permissions

The names `haspermission`, `permissionsof`, `setpermission` and `createrole` take (Discord's, in lower case):
`create_instant_invite`, `kick_members`, `ban_members`, `administrator`, `manage_channels`, `manage_guild`, `add_reactions`,
`view_audit_log`, `priority_speaker`, `stream`, `view_channel`, `send_messages`, `send_tts_messages`, `manage_messages`, `embed_links`,
`attach_files`, `read_message_history`, `mention_everyone`, `use_external_emojis`, `view_guild_insights`, `connect`, `speak`,
`mute_members`, `deafen_members`, `move_members`, `use_vad`, `change_nickname`, `manage_nicknames`, `manage_roles`, `manage_webhooks`,
`manage_guild_expressions`, `use_application_commands`, `request_to_speak`, `manage_events`, `manage_threads`, `create_public_threads`,
`create_private_threads`, `use_external_stickers`, `send_messages_in_threads`, `use_embedded_activities`, `moderate_members`,
`view_creator_monetization_analytics`, `use_soundboard`, `create_guild_expressions`, `create_events`, `use_external_sounds`,
`send_voice_messages`, `send_polls`, `use_external_apps`.

## Requests (`TDiscordRequest`)

Returned by every `TDiscordBot` function marked *req*.

### Members

The call works in the background. When Discord answered:

| Member | |
| --- | --- |
| `isdone` | 1 once the answer came, or the call failed. |
| `status` | The HTTP status: 200, 201 or 204 for a success; 400 a refused body, 401 a bad token, 403 a missing permission, 404 an unknown id, 429 rate limited (already waited and tried again three times); 0 when no answer came (the call was refused before sending, or the network failed). |
| `data` | The answer's text (Discord's JSON). |
| `json` | The answer as an object (an array for a list): `req.json.id` is the id of what the call made. |
| `error` | Why it failed: Discord's message and code (`HTTP 403: Missing Permissions (code 50013)`), or this server's reason; empty on success. |
| `method`, `path` | What was called (`POST`, `/channels/123/messages`). |

### Getting the answer

```gs2
// 1. Wait for it (the script pauses; other scripts run meanwhile).
function showJoinDate(userid) {
  temp.req = this.bot.getmember("900000000000000001", userid);
  if (waitfor(temp.req, "onReceiveData", 10) && temp.req.status == 200)
    echo(temp.req.json.user.username @ " joined at " @ temp.req.json.joined_at);
}

// 2. One handler for every answer of the bot.
function Bot.onResponse(bot, req) {
  if (req.error != "")
    echo("Discord: " @ req.method @ " " @ req.path @ " failed: " @ req.error);
}

// 3. The named events of the functions that have them (sendmessage, createcommand, replyinteraction).
function Bot.onMessageSent(bot, channelid, messageid) { this.lastmessage = messageid; }
```

## Examples

### 1. A slash command with options, answered only to its user

```gs2
function Bot.onReady(bot) {
  // A string option the user must give, and a yes-or-no one they may.
  temp.options = "[{\"name\":\"text\",\"description\":\"What to say\",\"type\":3,\"required\":true}," @
                 "{\"name\":\"secret\",\"description\":\"Only you see the answer\",\"type\":5}]";
  bot.createcommand("say", "Make the bot say something", temp.options, "900000000000000001");
}

function Bot.onSlashCommand(bot, id, token, command, channelid, userid, username, optionsjson) {
  if (command != "say") return;
  temp.options.loadjsonfromstring(optionsjson);
  temp.text = ""; temp.secret = 0;
  for (temp.option : temp.options) {
    if (temp.option.xmlname == "text") temp.text = temp.option.value;
    if (temp.option.xmlname == "secret") temp.secret = temp.option.value;
  }
  bot.replyinteraction(id, token, username @ " says: " @ temp.text, temp.secret);
}
```

Option types: 3 text, 4 whole number, 5 yes-or-no, 6 user, 7 channel, 8 role, 9 user or role, 10 number, 11 file; 1 and 2 are
subcommands and their groups (their own options are in the option's `options`).

### 2. The game in a Discord channel

In a database NPC (the Control-NPC gets `onPlayerLogin` here):

```gs2
const ANNOUNCE = "123456789012345678";   // the channel's id, as text

function onPlayerLogin(pl) {
  if (!this.bot.isconnected) return;
  temp.embed = new TStaticVar();
  temp.embed.description = "**" @ pl.nick @ "** logged in";
  temp.embed.color = 0x2ECC71;
  temp.msg = new TStaticVar();
  temp.msg.embeds = {temp.embed};
  this.bot.sendmessage(ANNOUNCE, temp.msg);
}

// The player count in the bot's status, every minute.
function Bot.onReady(bot) { this.settimer(1); }
function onTimeout() {
  this.bot.setpresence("online", allplayers.size() @ " players online", 3);
  this.settimer(60);
}
```

### 3. A Discord channel in the game

```gs2
const BRIDGE = "123456789012345679";

function Bot.onMessage(bot, channelid, authorid, username, content, message) {
  if (channelid != BRIDGE || content == "") return;
  sendtorc("[Discord] " @ username @ ": " @ content);   // the RC chat; a world's own script can pass it on to players
}
```

The bot needs the intents `guild_messages` and `message_content` for this.

### 4. Buttons and a select menu

```gs2
function Bot.onSlashCommand(bot, id, token, command) {
  if (command != "event") return;
  temp.msg = "{\"content\":\"Capture the flag at 20:00. Coming?\",\"components\":[" @
    "{\"type\":1,\"components\":[" @
      "{\"type\":2,\"style\":3,\"label\":\"Yes\",\"custom_id\":\"event_yes\"}," @
      "{\"type\":2,\"style\":4,\"label\":\"No\",\"custom_id\":\"event_no\"}]}," @
    "{\"type\":1,\"components\":[{\"type\":3,\"custom_id\":\"event_team\",\"placeholder\":\"Pick a team\",\"options\":[" @
      "{\"label\":\"Red\",\"value\":\"red\"},{\"label\":\"Blue\",\"value\":\"blue\"}]}]}]}";
  bot.replyinteraction(id, token, temp.msg, false);
}

function Bot.onComponent(bot, id, token, customid, channelid, userid, username, valuesjson) {
  if (customid == "event_yes") {
    this.going.add(username);
    bot.updateinteraction(id, token, "Capture the flag at 20:00. Coming: " @ this.going.size());
  } else if (customid == "event_team") {
    temp.values.loadjsonfromstring(valuesjson);
    bot.replyinteraction(id, token, "You are in team " @ temp.values[0], true);
  } else
    bot.deferinteraction(id, token);   // acknowledged, nothing changes
}
```

Button styles: 1 blue, 2 grey, 3 green, 4 red, 5 a link (`url` instead of `custom_id`). Select menus: type 3 with `options`; 5 users,
6 roles, 7 users and roles, 8 channels (Discord fills them).

### 5. A form (modal)

```gs2
function Bot.onSlashCommand(bot, id, token, command) {
  if (command != "report") return;
  bot.showmodal(id, token, "{\"custom_id\":\"report\",\"title\":\"Report a player\",\"components\":[" @
    "{\"type\":1,\"components\":[{\"type\":4,\"custom_id\":\"account\",\"label\":\"Account\",\"style\":1,\"required\":true}]}," @
    "{\"type\":1,\"components\":[{\"type\":4,\"custom_id\":\"what\",\"label\":\"What happened\",\"style\":2,\"max_length\":1000}]}]}");
}

function Bot.onModalSubmit(bot, id, token, customid, channelid, userid, username, fieldsjson) {
  if (customid != "report") return;
  temp.fields.loadjsonfromstring(fieldsjson);
  sendtorc("[Discord report from " @ username @ "] " @ temp.fields.account @ ": " @ temp.fields.what);
  bot.replyinteraction(id, token, "Thanks, the staff have your report.", true);
}
```

Text input styles: 1 one line, 2 several lines.

### 6. Autocomplete

```gs2
// The command: {"name":"warp","description":"Where to","options":[{"name":"level","description":"A level","type":3,"autocomplete":true}]}

function Bot.onAutocomplete(bot, id, token, command, option, value) {
  temp.levels = {"onlinestartlocal.nw", "town.nw", "castle.nw", "beach.nw"};
  temp.choices = "";
  for (temp.level : temp.levels)
    if (temp.level.starts(value))
      temp.choices = temp.choices @ (temp.choices == "" ? "" : ",") @ "{\"name\":\"" @ temp.level @ "\",\"value\":\"" @ temp.level @ "\"}";
  bot.autocomplete(id, token, "[" @ temp.choices @ "]");
}
```

### 7. Long work: defer, then answer

```gs2
function Bot.onSlashCommand(bot, id, token, command) {
  if (command != "weather") return;
  bot.deferinteraction(id, token);                         // within 3 seconds
  temp.req = requesturl("https://example.com/weather.txt");  // a web request of the server (needs "http" when hosted)
  if (waitfor(temp.req, "onReceiveData", 20))
    bot.editreply(token, "Today: " @ temp.req.data);
  else
    bot.editreply(token, "The weather service did not answer.");
}
```

### 8. Moderation commands only moderators see

```gs2
function Bot.onReady(bot) {
  // default_member_permissions: Discord shows the command only to members with Kick Members (2), as text.
  bot.createcommand("{\"name\":\"kick\",\"description\":\"Kick a member\",\"default_member_permissions\":\"2\"," @
                    "\"options\":[{\"name\":\"member\",\"description\":\"Who\",\"type\":6,\"required\":true}," @
                    "{\"name\":\"reason\",\"description\":\"Why\",\"type\":3}]}", "900000000000000001");
}

function Bot.onSlashCommand(bot, id, token, command, channelid, userid, username, optionsjson, interaction) {
  if (command != "kick") return;
  temp.member = ""; temp.reason = "";
  for (temp.option : interaction.data.options) {
    if (temp.option.xmlname == "member") temp.member = temp.option.value;
    if (temp.option.xmlname == "reason") temp.reason = temp.option.value;
  }
  temp.req = bot.kick(interaction.guild_id, temp.member, username @ ": " @ temp.reason);
  if (waitfor(temp.req, "onReceiveData", 10) && temp.req.error == "")
    bot.replyinteraction(id, token, "Kicked.", true);
  else
    bot.replyinteraction(id, token, "Could not kick: " @ temp.req.error, true);
}
```

### 9. Reaction roles and a welcome

```gs2
const ROLES_MESSAGE = "123456789012345680";
const WELCOME = "123456789012345681";

function Bot.onMessageReactionAdd(bot, data) {
  if (data.message_id != ROLES_MESSAGE) return;
  if (data.emoji.xmlname == "⚔️") bot.addrole(data.guild_id, data.user_id, "123456789012345682", "reaction role");
}

function Bot.onMessageReactionRemove(bot, data) {
  if (data.message_id == ROLES_MESSAGE && data.emoji.xmlname == "⚔️")
    bot.removerole(data.guild_id, data.user_id, "123456789012345682", "reaction role");
}

function Bot.onGuildMemberAdd(bot, data) {      // needs the guild_members intent
  bot.sendmessage(WELCOME, "Welcome <@" @ data.user.id @ ">! Play at https://example.com");
}
```

Mentions: `<@userid>` a user, `<@&roleid>` a role, `<#channelid>` a channel. Save the script as UTF-8 for the emoji.

### 10. Anything else: `request`

```gs2
// The Discord server's roles.
temp.req = bot.request("GET", "/guilds/900000000000000001/roles");
if (waitfor(temp.req, "onReceiveData", 10))
  for (temp.role : temp.req.json)
    echo(temp.role.xmlname @ " " @ temp.role.id);

// A new role, with an audit log reason.
bot.request("POST", "/guilds/900000000000000001/roles", "{\"name\":\"Event winner\",\"color\":15844367,\"hoist\":true}", "", "the weekly event");

// A message with a map from the server's folders.
bot.sendmessage(ANNOUNCE, "Tonight's map", {"levels/event/map.png"});
```

### 11. A context-menu command

```gs2
function Bot.onReady(bot) {
  // type 2: in the menu of a user ("Apps > Game profile").
  bot.createcommand("{\"name\":\"Game profile\",\"type\":2}", "900000000000000001");
}

function Bot.onSlashCommand(bot, id, token, command, channelid, userid, username, optionsjson, interaction) {
  if (command != "Game profile") return;
  // Discord sends the user the menu was opened on in data.resolved.users, under their id.
  temp.target = interaction.data.resolved.users.(@interaction.data.target_id);
  bot.replyinteraction(id, token, "Discord user " @ temp.target.username @ " (" @ interaction.data.target_id @ ")", true);
}
```

## Limits

- **Lost connections** are resumed (no event missed) when Discord allows it, else started anew; the pauses grow 1, 2, 5, 10, 30, 60 seconds and start over after a ready session. When Discord refuses for good, `onDisconnected` is raised and the bot stays off until `connect` is called again.
- **Rate limits** are kept for you: calls of one route go one at a time and wait as Discord asks; a call Discord still refuses as too fast (status 429) is tried again up to three times.
- **Files**: 25 MB together in one message at most; Discord's own limit may be lower.
- **Events over 1 MB** come without `members`, `presences` and `voice_states`; an event over 8 MB is skipped.
- **The cache** holds up to 50000 users and members, only those seen in events. Messages are not kept: read them with `getmessage`.
- **Not included**: playing sound in voice channels, sharding (needed only past 2,500 Discord servers), and logging users in with Discord.

## See also

- [Server objects](server-objects.md)
- [HTTP requests](../basics/http-requests.md)
- [Timers, sleep and waitfor](runtime-timers.md#4-sleep-and-waitfor)

# Server globals: SQL, network, system information and debugging

Part of the [server globals reference](server-globals.md). This page covers the SQL functions, the HTTP, socket and DNS functions, the server statistics, housekeeping, and the debugging and call stack helpers. Read the legend in [server-globals.md](server-globals.md#how-to-read-this-reference) first.

## Script features

Some functions work only when the server has the matching **script feature**. On a server hosted by the Alpaxis network the owner must approve the feature; a server you run yourself has all of them. The features are `sql`, `statistics`, `sockets`, `http` and `kingdoms`. A function whose feature is off does nothing else and fails the documented way (empty text, a request object that never answers, an `error` text); the server log says once which function needed which feature.

## SQL (feature `sql`)

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `requestsql(query, expectresult)` | request object | Runs the query on the main database `databases/main.db`. With `expectresult` true the rows are collected; false runs the statements and leaves `rows` empty. |
| `requestsql2(database, query, expectresult)` | request object | The same on a named database. The name `""` or `default` is the main database. Other names come from the server option `database=name,file[,name2,file2,...]` and point to `databases/<file>.db`. An unknown name gives an `error` result. |
| `sqlitedefragment(database)` | bool | Runs `VACUUM` (empty name: main database). True on success. |
| `sqliteenablefilesynchronization(database, on)` | bool | Turns the wait for the disk after each change on or off (`PRAGMA synchronous`). True on success. |

The returned request has:

| Member | Meaning |
| --- | --- |
| `rows` | Array of rows in database order. A row holds its values by **position** (`row[0]`) and by **column name** (`row.title`, exact case). A column named `name` is hidden by the built-in `name` property of every object, so read it by position. Integers and reals are numbers; text and blobs are text. |
| `error` | SQLite's message, empty after success. |
| `lastinsertid` | Last inserted row id of the connection. |
| `affectedrows` | Rows the statements changed. |
| `completed` | Always true: **the request is finished when your script gets it**. |

The request is already finished, so no `onReceiveData` is raised for it. `waitfor(request, "onReceiveData", 60)` returns true at once, so the pattern used by older scripts still works. Because of that you can read `rows` right after the call.

Limits: queries run one at a time on a database thread; a query stops after 10 seconds; a result over 100,000 rows or 32 MB of text is refused with an error; the script waits for its query for at most 15 seconds. `ATTACH`, `VACUUM INTO`, `PRAGMA temp_store_directory` and `load_extension()` are refused. No folder right is needed for the queries.

```gs2
function onPlayerLogin(pl) {
  temp.q = requestsql("select coins from players where account = '"
    @ escapestring2(pl.account) @ "'", true);
  if (temp.q.error != "") { echo("sql: " @ temp.q.error); return; }
  if (temp.q.rows.size() > 0) pl.coins = temp.q.rows[0][0];
}
```

Always escape text you put in a query with `escapestring2` (see [server-globals-math-strings.md](server-globals-math-strings.md)).

## Network functions

| Signature | Returns | Feature | Behaviour |
| --- | --- | --- | --- |
| `inet_aton(ip)` | number | none | Reads only the dotted form `a.b.c.d` (each part 0 to 255) and gives `a*2^24 + b*2^16 + c*2^8 + d` as a positive number. Any other text gives `-1`. |
| `inet_ntoa(number)` | text | none | Dotted text of the number, taken modulo 2^32 (a negative number as its two's complement). |
| `resolvehost(name)` | text | `sockets` | The first IPv4 address of the name (an IPv4 address gives itself, an IPv6 one gives nothing). Empty text when there is none. Waits for the lookup, up to 10 seconds on a hosted server. |
| `requesturl(url)` | THTTPRequest | `http` | GET request. When the answer arrives the object gets `onReceiveData`. |
| `requesthttp(host, port, file)` | THTTPRequest | `http` | GET of `http://host:port/file` (a file without a leading `/` gets one). It is **always plain http**. |
| `requestcurl(url)` | TCURLRequest | `http` | Creates and sends a curl-style request. |
| `gethttprequest(host, port, file)` | THTTPRequest or null | none | A request from `requesturl`/`requesthttp` still in flight, oldest first; host compared ignoring case, file exactly. |
| `gethttprequestforurl(url)` | THTTPRequest or null | none | The same by exact URL. |
| `gethttprequests()` | array | none | All requests in flight. |
| `getlastwebrequesttime()` | number | none | Unix time a web request was last sent, `0` for never. |
| `getlastwebdownloadtime()` | number | none | Unix time a part of an answer was last received, `0` for never. |

Behaviour of requests:

- Redirections 301, 302, 303, 307 and 308 are followed, up to 10, to http and https only. A 303, or a 301 or 302 after a POST, continues with GET.
- An answer with **any** status (404 as well) fills the object and raises `onReceiveData`. A request that got no answer (refused, unreachable, too large, too slow, bad URL, feature off) raises nothing and keeps `returncode` 0 and `downloadcomplete` false.
- `data` is the body as an array of lines; `fulldata` is the whole body; `address` is the address that answered; `location` is the last redirect target.
- `TCURLRequest`: `headers` is an array of `Name: value` lines; a POST without a `Content-Type` is sent as `application/x-www-form-urlencoded`.
- Use `waitfor(temp.req, "onReceiveData", 15)` to wait for the answer inside a script. See [HTTP requests](../basics/http-requests.md).

Limits of a **hosted** server (a server the network does not host has none of them): at most 32 open sockets and 32 requests in flight; 8 MB per answer and per socket `data`; 30 seconds to connect; 60 seconds per request including redirects; 10 seconds per name lookup. No connection to loopback, private, link-local, shared, multicast, broadcast or reserved addresses, or to the machine's own addresses. `bind` on a hosted server works only on its own public interface.

### Network objects and events

The sockets and request objects have their own members and events. They are described in [server objects](server-objects.md). The names are: `TSocket` (`new TSocket(name)`, `connect`, `bind`, `close`, `send`, `sendudp`, `destroy`, and the events `onConnect`, `onConnectFailed`, `onClose`, `onBind`, `onBindFailed`, `onNewClient(socket)`, `onReceiveData(part)`, `onReceiveDataPackage(package)`, `onReceiveUDPData(data, ip, port)`), `THTTPRequest`, `TCURLRequest`, and `THTTPServer`. The ping event is `onReceivePing`. See [server-globals-events.md](server-globals-events.md#network-events).

### askai(lines)

From the GameServer that belongs to client 7.045. Sends a conversation to the AI service of the [server options](server-options.md#answers-from-an-ai-service) and returns the number of the request at once. The answer comes later in `onAiAnswer(request, answer, problem)` of the same script.

- `lines` is a list of `{role, text}`, the oldest first; the role is `system`, `user` or `assistant`. A line that is a text alone counts as `user`, and so does `askai("text")`.
- `problem` is empty when there is an answer. Otherwise `answer` is empty and `problem` says why: no service set, a limit reached, no answer in time, or the status the service gave.
- At most 100 lines with 32768 bytes together. The service remembers nothing, so send the earlier lines again.
- The question counts for the `player` of the event that asks. `onAiAnswer` has no `player`; keep who asked under the number.
- A server hosted by the network needs the script feature `http`.

```gs2
function onPlayerChats() {
  temp.request = askai({{"system", "You are a smith. Answer in one sentence."}, {"user", player.chat}});
  this.asked.(@request) = player.account;
}
function onAiAnswer(request, answer, problem) {
  temp.pl = findplayer(this.asked.(@request));
  this.asked.(@request) = "";
  if (problem != "") echo("askai: " @ problem);
  else if (pl != NULL) this.chat = pl.nick @ ": " @ answer;
}
```

## Server statistics (feature `statistics`)

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `getprocesscpuusage()` | number | Share of processor time the server used in the last minute, 0 to 1. |
| `getmemoryusage()` | number | Memory of the server process in bytes. |
| `getmemorystatsobjects()` | number | Memory the server's objects take, in bytes. |
| `getmemstats()` | array | The lines of the `/stats` command, one text per line (no feature needed). |

## Housekeeping

| Signature | Behaviour |
| --- | --- |
| `rungarbagecollector()` | Frees the memory of objects nothing uses any more. |
| `freeallresources()` | Does nothing (the server keeps no images or fonts for scripts). |
| `clearemptyglobalvars()` | Removes the global variables that hold nothing. |

## Debugging, logging and the call stack

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `echo(text)`, `trace(text)` | none | Write to the server log and the NPC-Control chat. **Only the first argument is used**: join your parts with `@`. |
| `printf(format, ...)` | none | `echo(format(format, ...))`. |
| `savelog(text)` | none | One argument: append a line to `logs/npclog.txt`. Two: `server.savelog(file, text)`. |
| `savelog2(file, text)` | none | Append a line to `logs/<file>`. |
| `sendtonc(text)` | none | First line to every NPC-Control client. |
| `getcallstack()` | array | Array of `TCallStackEntry`, **the first call first, the running function last**. Each entry reads as the function name as declared (`onCreated`, `Obj.onAction`). Members: `scriptcallobject` (the object the function ran for), `scriptname`, `scriptline` (always `0`), `lastreturnline` (always `0`), `lastreturnscript`. An event or a call from the server starts a new chain: the first frame has no caller. `this.getcallstack()` returns nothing; call it bare. |
| `getcallstackinfo()` | text | One text such as `in obj.func() at line 0 by caller.onCreated() at line 0`. Line numbers are always `0`. |

A script event that ends with an exception, or stops at the loop limit, is reported in the server log and the NPC-Control chat. A script run that takes a second or longer is reported too. Use `getcallstack()[0].scriptcallobject` to learn which object started a call chain (for permission checks in public functions).

## Other system functions

| Signature | Returns | Behaviour |
| --- | --- | --- |
| `getservername()` | text | The server's name. |
| `getprocessuptime()` | number | Whole seconds since the process started. |
| `unset(name)` | none | Empties a variable. See [server-globals-math-strings.md](server-globals-math-strings.md#lists-and-arrays). |
| `loadclass(name)` | number | Does nothing and returns `0`; the server loads every class when it starts. |
| `randomstring(list)`, `getstringkeys(prefix)` | | See the text and array tables. |

`timevar`, `timevar2` and the `nw*` calendar variables are in [server-globals-time-files.md](server-globals-time-files.md#variables).

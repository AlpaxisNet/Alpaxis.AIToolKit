# Other Server-Side Objects

The `server` object, sockets, HTTP/CURL requests, the web server, SQL requests, ping requests, random generators, drawing panels, flag groups and call stack entries. Back to the [overview](server-objects.md). For a tutorial on HTTP see [HTTP requests](../basics/http-requests.md); this page documents what the **server** implements.

## The `server` object

The global `server` object exposes the server as a whole. Obtained as the name `server`.

| Member | Kind | Notes |
|--------|------|-------|
| `server.players` | R | clients and Remote Controls, ordered by id |
| `server.npcs` | R | the server's NPCs |
| `server.serverlist` | R | list server data |
| `server.timevar`, `server.timevar2` | R | server time values |
| `server.flags` | RW | the server flags |
| `server.<flag>` | RW | any other name is a **server flag** (shared by all scripts, persisted) |
| `serverr.<flag>` | RW | flags of the group `serverr`, shared with every client script that reads them |
| `serveroptions.<name>` | R | the server option `<name>` (read-only) |

| Function | Behaviour |
|----------|-----------|
| `server.findplayer(textOrId)` | a **string finds clients only**, case-insensitive; a number is an id |
| `server.findnpc(textOrId)` | a string is a name, a number is an id |
| `server.findlevel(levelOrName)` | accepts a level object |
| `server.createlevel(fillTile, name)` | creates a level filled with the tile |
| `server.httpget(url)` | HTTP GET |
| `server.httppost(url, body, contentType = "application/json")` | HTTP POST |
| `server.loadstring(name)` | reads a text stored by `savestring` |
| `server.savestring(name, value, shared)` | stores a text |
| `server.savelog(name, message)` | needs **exactly 2 string arguments**, else a no-op |
| `server.setshootparams(...)` | |
| `server.sendtonc(parts...)`, `server.sendtorc(parts...)` | the message is cut at the first `\n` |

### Global functions that find objects

`findlevel`, `findnpc`, `findnpcbyid`, `findplayer`, `findrc`, `findplayer2`, `findplayerbycommunityname`, `findplayerbyid`, `findweaponnpc`, `getplayerindex(account)` (index in the script's `players`, or `-1`, case-insensitive), `getmemstats`, `sendtonc`, `sendtorc`, `echo`/`trace`, `date`.

Global properties: `allplayers`, `allplayerscount`, `gravity` (RW), `waterheight` (RW), `timevar`, `timevar2`, `nwtime`, `nwmin`, `nwhour`, `nwday`, `nwweekday`, `nwweek`, `nwmonth`, `nwyear`.

## Sockets (`TSocket`)

Create with `new TSocket(name)`. Needs the script feature `sockets`; without it `connect`/`bind` fail with `onConnectFailed`/`onBindFailed` and `error` says the server has no such feature.

| Member | Kind | Notes |
|--------|------|-------|
| `connect(host, port)` | fn | `onConnect` or `onConnectFailed` follows |
| `bind(port, udp = false)` | fn | `onBind` or `onBindFailed` follows |
| `send(data)` | fn | to the other side |
| `sendudp(data, ip, port)` | fn | UDP datagram; sets `error` when refused |
| `close()` | fn | disconnects / ends the binding (`onClose`) |
| `destroy()` | fn | closes without an event and forgets the socket |
| `objecttype()` | fn | `TSocket` |
| `address`, `ipaddress`, `port` | R | host / address text / port |
| `clients` | R | accepted clients of a bound socket that are still open |
| `parent` | R | the bound socket that accepted this client |
| `data` | RW | received data; clear it when you are done with it |
| `packagedelimiter` | RW | splits received data into packages raised as `onReceiveDataPackage(package)` |
| `isconnected` | R | connected or bound |
| `outdatalength` | R | sent data not yet delivered |
| `error` | R | last problem or `""` |
| `enablessl` | RW | set before `connect` |
| `sslcertfile`, `sslkeyfile`, `sslcipherlist`, `sslprotocol`, `sslverifycert` | RW | TLS settings |
| `usegraalsockets` | RW | **not supported**: `bind` fails |

Events: `onConnect`, `onConnectFailed`, `onBind`, `onBindFailed`, `onNewClient(socket)`, `onReceiveData`, `onReceiveDataPackage(package)`, `onReceiveUDPData`, `onClose`. Events go to the first joined class of the socket that has the function, then to the creating script's `function Name.onEvent()` and `catchevent` handlers.

Hosted servers: at most 32 sockets and 8 MB of `data`, 30 s to connect, no connections to private/loopback/own addresses, binding only on the server's own public interface. A script can wait for an event of a socket with [`waitfor`](runtime-timers.md#4-sleep-and-waitfor): `waitfor(socket, "onConnect", 10)`. Other functions: `resolvehost(name)` (first IPv4 or `""`), `inet_aton(ip)` (`-1` when not an address), `inet_ntoa(number)`. `adddnsentry` is not implemented.

## Web requests

Need the feature `http`. Hosted limits: 32 requests in flight, 8 MB per answer, 60 s with redirections.

| Function | Returns |
|----------|---------|
| `requesturl(url)` | a `THTTPRequest`; `onReceiveData` is raised when the answer is in |
| `requesthttp(host, port, file)` | a `THTTPRequest` |
| `requestcurl(url)` | a `TCURLRequest`, sent at once |
| `gethttprequest(host, port, file)`, `gethttprequestforurl(url)`, `gethttprequests()` | requests in flight |
| `getlastwebrequesttime()`, `getlastwebdownloadtime()` | time, `0` for never |

`THTTPRequest` (read-only): `address`, `contentlanguage`, `contentlength`, `contenttype`, `downloadcomplete`, `file`, `fulldata` (the whole body), `gamefile`, `lastdatatime`, `lastmodified`, `location`, `port`, `returncode` (`0` without an answer), `returnmessage`, `server`, `url`; `allowredirectext` RW (default true). `requesturlasgamefile` is not implemented.

`TCURLRequest` (`new TCURLRequest()` or `requestcurl`):

| Member | Kind | Notes |
|--------|------|-------|
| `url` | RW | |
| `headers` | RW | array of header lines |
| `post` | RW | `true` sends a POST (default false) |
| `postdata` | RW | the POST body |
| `skipsslverification` / `quick` | RW | accept any certificate (default false) |
| `data` | R | the answer's body |
| `returncode` | R | HTTP status, `0` without one |
| `sendrequest()` | fn | sends; `onReceiveData` follows |
| `destroy()` | fn | an answer still out is not applied |
| `objecttype()` | fn | `TCURLRequest` |

Events of a request or socket object are delivered to (1) the first class the object joined that has the function, with `this` the object, then (2) the owning script's `function Name.onEvent()` and the `catchevent` handlers of that event (the handler receives the object first), with `this` the owning script. Instead of handling the event you can wait for it in place; only the waiting script pauses:

```gs2
function showNews() {
  temp.r = requesturl("https://example.com/news.txt");
  if (waitfor(temp.r, "onReceiveData", 15))
    echo(temp.r.fulldata);
  else
    echo("no answer");
}
```

With `catchevent`:

```gs2
function onCreated() {
  temp.r = new TCURLRequest();
  temp.r.url = "https://example.com/api";
  catchevent(temp.r, "onReceiveData", "onAnswer");   // handler name in this script
  temp.r.sendrequest();
}
function onAnswer(request) {
  echo(request.returncode @ " " @ request.data);
}
```

The `catchevent` handler signature (the object as the first argument) follows the server notes; the exact form for a handler given by name is unverified.

## HTTP server (`THTTPServer`)

`new THTTPServer(name)`; needs the feature `sockets`.

| Member | Kind | Notes |
|--------|------|-------|
| `ports` | RW | port, or `address:port`, several separated by commas |
| `filepath` | RW | folder served, relative to the server's folder |
| `directorylisting` | RW | list folders (default false) |
| `extensionrewrite` | RW | does nothing |
| `start()` / `stop()` | fn | |
| `setdisallowedpaths(array)` | fn | paths (`*` is a wildcard) redirected to `/error.html` |
| `setdownloadkey(key)` | fn | files are served as they are |
| `destroy()` | fn | |
| `objecttype()` | fn | `THTTPServer` |

## SQL requests

Need the feature `sql`. Databases are files under `databases/`; the option `database=name,file` names extra databases.

| Function | Notes |
|----------|-------|
| `requestsql(query, expectResult)` | runs on the main database, returns a request |
| `requestsql2(database, query, expectResult)` | `database` named by the option `database`; empty or `"default"` is the main database |
| `sqlitedefragment(database)` | returns whether it worked |
| `sqliteenablefilesynchronization(database, enabled)` | returns whether it worked |

The request: `rows` (array of rows; each by position **and** by column name), `error` (`""` after success), `lastinsertid`, `affectedrows`, `completed` (always `true`). The request is already finished when the call returns, and **`onReceiveData` is not raised**: read the members right away.

```gs2
temp.q = requestsql("SELECT name FROM players", true);
if (temp.q.error == "") echo(temp.q.rows.size());
```

## Ping requests

`player.sendping()` returns a request object with `destroy()` and the event `onReceivePing(player, time)`. A kind-1 ping is not sent.

## Random generators

`new MRandomLCG()` and `new MRandomR250()`:

| Member | Notes |
|--------|-------|
| `seed` (RW) | unsigned; setting it restarts the sequence |
| `randint()` | whole number `0..2147483647` (`randint() % 10` gives `0..9`) |
| `randfloat()` | `0` up to (not including) `1` |

## Drawing panels (`TDrawingPanel`)

`new TDrawingPanel(name)`. Read-only: `width`, `height`, `partx` (0), `party` (0), `partw`, `parth`, `isclear`. Functions: `setsize(w, h)` (at most 2048 per side; a new size starts clear), `clearall()`, `clearrectangle(x, y, w, h)`, `drawimage(x, y, image)`, `drawimagerectangle(x, y, image, sx, sy, sw, sh)`, `drawimagestretched(x, y, w, h, image, sx, sy, sw, sh)`, `maskimage(image, "add" | "multiply")` (returns whether it ran), `saveimage(path)` (PNG, file rules apply; returns whether written), `saveimagetostring(name)` (PNG bytes; the extension gives the type), `destroy()`.

## Flag groups (`client`, `clientr`)

`player.client` and `player.clientr` are flag groups (see [player](server-objects-player.md#flags-variables-and-weapons)): a field is the flag `<group>.<field>`, nested names are nested fields, and a flag that is also the prefix of a longer one (`clientr.a` beside `clientr.a.b`) is a text field and the longer one stays as it is. The fields are loaded when a script first uses the group and written back after the script's turn.

## Call stack entries

`getcallstack()` returns `TCallStackEntry` objects, **the first call first and the running function last**. An entry reads as the function's name as declared. Members (read-only): `scriptcallobject` (the object the call runs for), `scriptname`, `scriptline` (always 0), `lastreturnline` (0), `lastreturnscript`. `getcallstackinfo()` gives the calls as one text, the running function first. `this.getcallstack()` gives nothing; call the global.

## Other objects

`TDiscordBot` and `TDiscordRequest` are in [Discord bots](discord-bots.md), the `TKingdom` objects in [Kingdoms](kingdoms.md). `GuiControl` is outside this page.

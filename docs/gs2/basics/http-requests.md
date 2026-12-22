# HTTP Requests

GS2 can make outgoing HTTP requests with `requestcurl(url)` or by creating a `TCURLRequest`. Use `requestcurl` for a basic request. Create a `TCURLRequest` when you need to set headers, choose a request method, or inspect the response status.

The RC help for `tcurl` describes these requests as available only when the game server is authorized to make them.

## Basic GET with `TCURLRequest`

```gs2
function fetchExample() {
  temp.request = new TCURLRequest();
  temp.request.url = "https://api.example.com/resource";
  temp.request.sendrequest();

  waitfor(temp.request, "onReceiveData", 15);

  temp.status = temp.request.returncode;
  temp.body = temp.request.data;
  temp.request.destroy();

  echo("HTTP status: " @ temp.status);
  return temp.body;
}
```

`sendrequest()` starts the request. Wait for `onReceiveData` before reading the response. `waitfor` accepts an optional timeout as its third argument. `data` is the response body as a string; `returncode` is the read-only HTTP status code. Parse the body only after checking that a response arrived and handling its status.

For a basic GET where the defaults are enough, `requestcurl(url)` returns a request object that can also be waited on for `onReceiveData`.

## Headers and authentication

Set `headers` to an array of strings, with one complete header per element:

```gs2
temp.request.headers = {
  "Accept: application/json",
  "Content-Type: application/json"
};
```

Authorization is defined by the remote API. For an OAuth access token, an API may require a Bearer header:

```gs2
"Authorization: Bearer " @ API_ACCESS_TOKEN
```

An API key may instead need to be sent as a raw value, or in a different header. Follow that API's documentation; do not add `Bearer` to every key automatically.

When headers are optional in a helper, check explicitly for `NULL` before assigning them:

```gs2
if (temp.headers != NULL) {
  temp.request.headers = temp.headers;
}
```

In an RC test, a truthiness check (`if (temp.headers)`) skipped a non-empty header array. The explicit `!= NULL` check attached all four headers and changed the API response from HTTP 401 to HTTP 200. This is a useful debugging case to verify in RC when authenticated requests fail.

## POST requests

`TCURLRequest.post` is `false` by default. Set it to `true` and provide a string in `postdata` before calling `sendrequest()` to send a POST. The body format and required content type depend on the remote API. A POST can change remote data, so use it only when that write is intended.

## TLS options

`skipsslverification` disables SSL peer and host verification; it defaults to `false`. `quick` has the same effect. Leave verification enabled unless there is a specific reason to skip it.

## Debugging requests

- Log `returncode` after `onReceiveData` to distinguish HTTP errors from script-side parsing problems.
- Log response sizes, field names, or selected public fields when inspecting JSON. Avoid echoing authorization header values or private response data.
- If there is no response, check the `waitfor` timeout and whether the server is authorized to make outbound requests.
- Use `/scripthelp tcurl` in RC to inspect the runtime's current `TCURLRequest` properties and methods.

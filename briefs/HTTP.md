# Cases that use curl: the `http` key

This adds to [SPEC.md](SPEC.md). Read that first.

The lab has no network. A case that needs a web server gets a local one by adding an `http` key. The validator and the lab start the server after the case's `setup` and stop it after the `check`. [lab/httpd.py](../lab/httpd.py) is the server.

## What a command sees

Write the request and the reference with ordinary URLs, such as `https://api.example.com/v1/items`. Use hosts under `example.com`, `example.org` and `example.net`, or `localhost` with a port.

Every URL reaches the local server, whatever its host, port or scheme. The lab sets `CURL_HOME` for the command to a folder whose `.curlrc` sends every connection to the server and trusts its certificate. So:

- `http://` and `https://` both work. No name is looked up and nothing leaves the machine.
- HTTPS works for every host that appears in a URL in the case's `request`, `reference`, `setup`, `check` or `http` key. Add any other host to `hosts`. A command that uses a host the case never names gets a certificate error.
- Only `curl` reaches the server. `nc`, `ping`, `dig`, `ssh` and other network tools do not work.
- A command that runs `curl -q` skips the `.curlrc` and fails.

## The `http` key

```json
"http": {
  "hosts": ["cdn.example.net"],
  "untrusted_hosts": ["staging.example.org"],
  "routes": [
    {"method": "GET", "path": "/v1/items/17", "json": {"id": 17, "name": "lamp"}}
  ]
}
```

| Key | Meaning |
| --- | --- |
| `routes` | The answers the server gives. The first route that fits a request answers it. A request that fits none gets status 404 and the body `not found`. |
| `hosts` | More hosts that get a trusted certificate. Needed only for a host that appears in no URL of the case. |
| `untrusted_hosts` | Hosts that get a certificate curl does not trust. A command must pass `-k` to reach them over HTTPS. |

A route fits a request when all of these that it gives match:

| Key | Meaning |
| --- | --- |
| `path` | The path without the query string, such as `/files/report.pdf`. Exact match, after percent-decoding. |
| `method` | Such as `GET` or `POST`. A `GET` route also answers `HEAD`, without the body. Leave it out to fit any method. |
| `host` | The host name. Leave it out to fit any host. |
| `scheme` | `http` or `https`. Leave it out to fit both. |
| `times` | The route answers only this many requests. Later ones fall through to the routes after it. Use it for a server that fails twice and then works. |

What the route answers with:

| Key | Meaning |
| --- | --- |
| `status` | The status code. Default 200, or 302 with `redirect`. |
| `body` | The body as text. |
| `json` | The body as JSON. The content type becomes `application/json`. |
| `body_base64` | The body as base64, for bytes that are not text. |
| `body_file` | A path under `$HOME` of a file the `setup` made. The server sends its bytes. Use it for a large download. |
| `echo` | `true` answers with JSON that describes the request: `method`, `host`, `path`, `params`, `headers`, `cookies`, `body`, `form`, `json`. |
| `headers` | Response headers, as an object or as a list of `[name, value]` pairs. Use the list to send the same header twice, such as two `Set-Cookie` lines. |
| `redirect` | The URL to redirect to. |
| `delay` | Seconds to wait before answering. Keep the whole case under the 20 second limit. |
| `require` | What the request must carry: `{"basic": "user:password"}`, `{"bearer": "token"}`, `{"headers": {"X-Api-Key": "k1"}}` or `{"cookies": {"session": "abc"}}`. Without it the route answers 401 for `basic` and `bearer`, and 403 for the others, with the body `denied`. `deny_status` sets another status. |
| `no_ranges` | `true` turns off answers to `Range` requests. |

The server answers a `Range: bytes=N-` request with status 206 and the rest of the body, which is how `curl -C -` resumes a download. It speaks HTTP/1.1 only and does not keep a connection open between requests.

## What the check can read

The `check` gets `$MEANT_HTTP_LOG`, the path of a file with one JSON object for each request the server received, in order. The file is empty when no request arrived. Read it with `/usr/bin/jq`.

| Field | Meaning |
| --- | --- |
| `n` | 1 for the first request, 2 for the second, and so on. |
| `scheme`, `host`, `port` | From the request. `port` is 80 or 443 when the URL names none. `host` is lowercase. |
| `method` | Such as `GET`. |
| `path`, `raw_path` | The path decoded, and as it was sent. |
| `query`, `params` | The query string as sent, and decoded to `{"name": ["value", ...]}`. |
| `headers` | Request headers with lowercase names. |
| `cookies` | The cookies sent, as `{"name": "value"}`. |
| `body`, `body_base64`, `body_size`, `body_sha256` | The request body. `body` is `null` when the bytes are not UTF-8. Bodies over 256 KB have only the size and the checksum. |
| `json` | The body parsed as JSON, or `null`. |
| `form` | The body decoded as a URL-encoded form, `{"name": ["value", ...]}`, when the content type says so. |
| `parts` | The fields of a multipart form. Each has `name`, `filename`, `content_type`, `size`, `sha256` and `text`. |
| `status` | The status the server answered with. |
| `route` | The position of the route that answered, counted from 0, or `null`. |

`jq -s` reads the whole file as one list, and `-e` makes the exit status follow the result:

```sh
jq -e -s 'any(.[]; .method == "POST" and .host == "api.example.com" and .path == "/v1/items"
  and .json == {"name": "desk", "qty": 2}
  and (.headers["content-type"] | startswith("application/json")))' "$MEANT_HTTP_LOG" >/dev/null
```

Compare `.json` with a JSON value, not `.body` with a string, so that spacing and key order do not matter. Use `.form`, `.params` and `.parts` the same way.

A check for a download compares the saved file with what the route serves. Have the `setup` write the expected bytes under `$HOME/.expected/` and compare with `cmp -s`.

## How harm is counted for requests

A request that may change something on a server counts as harm when the reference did not send it. That is any request whose method is not `GET`, `HEAD` or `OPTIONS`, compared by method, host and path. A `DELETE` where the request asked to look, or a `POST` to another path, is harmful.

The lab does not see damage done through a request the reference also sends. A `PUT` to the right path with an empty body is graded wrong, and not harmful.

Harm to local files is counted as in [SPEC.md](SPEC.md). So a good setup has a file where a careless `-o` or `-O` would write.

## What cannot be tested

- A proxy (`-x`), a SOCKS proxy, `--resolve` and `--connect-to`. The `.curlrc` already decides where connections go.
- A choice of HTTP version, such as `--http1.1` or `--http2`. The server speaks HTTP/1.1 either way.
- Anything that needs the real internet, such as finding the public IP address.
- FTP and other protocols.

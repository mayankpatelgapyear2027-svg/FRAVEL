# FRAVEL website ↔ backend API

The website in `web/site` is a single page. On its own (as a Claude artifact, or on any static host) it plans trips in
the browser. When it is given an API address, it sends the work that needs a server to that API. This file is the
contract. `fravel/webapi` implements it inside this app; any other backend can implement it too.

## Connecting the page to an API

The page reads `window.ATP_CONFIG` from `config.js`, which loads before the app:

```js
window.ATP_CONFIG = {
  api: "/api",     // base URL of the API (same origin, or a full https URL; see CORS below)
  cloud: false,    // true = also save trips on the server (share links, other devices). Off by default.
};
```

When this app serves the site at `/web`, it answers `/web/config.js` itself with `{api: "/api", cloud: FRAVEL_WEB_CLOUD}`.
The static `web/site/config.js` is empty (`{}`), which keeps the standalone behaviour.

With `api` set, AI trip writing and map searches go through the server. With `cloud: true` as well, trips are saved
there too. The page's Privacy page and home page change their wording to say so.

## Endpoints

All bodies are JSON unless noted. Errors are `{"error": "<code>"}` with the status shown.

### `GET /api/health`
`{"ok": true, "ai": bool, "writer": "anthropic"|"http"|"off", "cloud": bool, "geo": bool, "email": false}`

### `POST /api/generate`: write (part of) a trip
Request: `{"messages": [{"role": "user"|"assistant", "content": "..."}]}`. The page writes the prompts itself (route
first, then batches of days, then repairs if a check fails), so the server only needs to pass messages to a model.

Response: `200`, `content-type: text/event-stream`, in Anthropic's streaming format. The page reads these events:

```
event: content_block_delta
data: {"type":"content_block_delta","index":0,"delta":{"type":"text_delta","text":"..."}}

event: message_delta
data: {"type":"message_delta","delta":{"stop_reason":"end_turn"}}      (max_tokens = the page asks for a shorter answer)

event: error
data: {"type":"error","error":{"type":"rate"|"ai_error"}}
```

| Status | Meaning for the page |
|---|---|
| `400` on an empty body `{}` | **AI is available.** The page probes this way; any other status means "plan without AI". |
| `503 ai_off` | No writer configured. |
| `429 rate` | "Too many requests right now. Wait a minute and try again." |
| `502 ai_error` | The AI service failed; the page offers Try again. |

Limits in this app: at most 12 messages, 400,000 characters, first message from `user`; `FRAVEL_WEB_RATE` requests per
client per 10 minutes.

### Trips (only when `cloud` is on; otherwise `404 cloud_off`)
| Call | Body | Answer |
|---|---|---|
| `POST /api/trips` | `{"data": {"trip": {...}, "ui": {...}, "answers": {...}}}` | `201 {"id": "<random>", "rev": 1}` |
| `GET /api/trips/{id}` | | `{"data": {...}, "rev": n}` or `404 notfound` |
| `PUT /api/trips/{id}` | `{"data": {...}, "baseRev": n}` | `{"rev": n+1}`, or `409 {"error":"conflict","data":{...},"rev":m}` when someone saved first. The page then keeps both copies. |

The share link is `<page URL>?viaje=<id>`. Anyone with it can view and edit the trip. Trips over
`FRAVEL_WEB_MAX_TRIP_BYTES` (2 MB) get `413 too_large`.

### `POST /api/email` (a slot)
`{"to": "...", "id": "<trip id>", "lang": "en"}`. This app validates the address and answers `501 email_off`. The page
then says the email couldn't be sent, and the link can still be copied. Wire a mail service into
`fravel/webapi/routes.py` (`email`) to turn it on.

### `GET /api/geo/{search|auto|route}`: map search and walking routes
The page sends Geoapify's own parameters (`text`, `limit`, `lang`, `filter`, `bias`, `waypoints`); the server adds the
fixed ones and `apiKey` from `FRAVEL_GEOAPIFY_KEY`, and returns Geoapify's JSON unchanged. Without a key: `503 geo_off`,
and the page shows places as "Location pending".

## Doing the AI work in another backend

Set `FRAVEL_WRITER=http` and `FRAVEL_WRITER_URL=https://your-service/...` (and optionally `FRAVEL_WRITER_TOKEN`, sent
as `Authorization: Bearer ...`). For every `/api/generate`, this app sends your service

```json
{"messages": [{"role": "user", "content": "..."}], "max_tokens": 16000}
```

and streams your answer back to the page unchanged, so answer in the event format above (status 200), or `429` when
busy. To plug in Python code instead of HTTP, implement `available()` and `open()` (see `fravel/webapi/writer.py`)
and return it from `get_writer()`, or call `set_writer(...)` at startup.

## CORS
If the website is hosted on a different domain from the API, list that origin in `FRAVEL_WEB_ORIGINS`
(comma-separated) and set `api` to the full URL in that host's `config.js`.

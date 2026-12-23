# MACO TwinDesk Local API & MACO 2.0 bridge

MACO TwinDesk keeps TwinDesk's **General › Local API** (`shared/localapi.js`, `docs/local-api.md`) and
adds two routes for MACO 2.0 (`windows/maco-api.js`). In MACO TwinDesk the Local API is **on by default**
(`windows/settings.js`: `localApi: appS.localApi !== false`), so `maco/twindesk_bridge.py` works right
after install; switch it off/on in General › Local API.

Where it lives (Windows): `%APPDATA%\MacShare\local-api.json` → `{ "url", "port", "key" }`
(port and key are new every start; read the file each time; `Authorization: Bearer <key>`;
json bodies; localhost only; browser requests refused).

## TwinDesk routes (upstream)

| Call | Body | Answer |
|---|---|---|
| `GET /v1/status` | — | `{"connected": true, "device": "iPhone"}` |
| `POST /v1/send` | `{"paths": ["C:\\full\\a.pdf"]}` | `{"ok": true, "status": "sent"\|"queued"}` |
| `POST /v1/clipboard` | `{"text": "…"}` | `{"ok": true}` — onto this computer's clipboard, then shared by TwinDesk's rules |
| `POST /v1/task-alert/start` | `{"title": "Build"}` | `{"ok": true, "id": "…"}` |
| `POST /v1/task-alert/finish` | `{"id": "…", "ok": true}` | `{"ok": true}` |
| `POST /v1/task-alert/cancel` | `{"id": "…"}` | `{"ok": true}` |
| `GET /v1/pair` | — | `{deviceId: {feature: {out, in}}}` |
| `POST /v1/pair` | `{"id","feature","dir","on"}` | that device's switches |
| `GET /v1/audio` / `POST /v1/audio` | `{send, receive, muteLocal, micSend, micReceive, volume, peers}` | the audio state |
| `GET /v1/kvm` | — | `{"mode": "home"\|"driving"\|"driven", "partner", "selected"}` |
| `GET /v1/layout` / `POST /v1/layout` | `{"cells": [...], "cursor"?: {...}}` | the shared screen grid |
| `GET /v1/debug/devices` | — | `[{id, name, os, state, via, hello}]` (Multi-device) |
| `POST /v1/debug/ask` | `{"to","op","args"}` | `{"ok": true, "data": …, "bin"?: base64}` |

The last two (and `pair`/`audio`/`kvm`/`layout`) need **Multi-device** on; Debug ops need the device's
Debug permission. Full reference: `docs/local-api.md` and `docs/debug.md`.

## MACO routes (new)

| Call | Body | Answer |
|---|---|---|
| `GET /v1/maco/info` | — | `{"app": "MACO TwinDesk", "upstream": "TwinDesk", "version": "3.3.5", "platform": "win32", "connected": true, "device": "iPhone", "web": {...}}` |
| `POST /v1/maco/web/open` | `{}` | `{"ok": true, "url": "http://twindesk.local"}` — opens this computer's TwinDesk Web page in its browser |

`web` (from `web.view()` in `windows/maco-api.js`):

```json
{
  "on": true, "running": true, "code": "123456",
  "url": "http://twindesk.local",
  "short": "http://twindesk.local",
  "secure": "https://twindesk-abc123.local:8443/",
  "plain": "http://192.168.0.5:8444/",
  "qr": "http://192.168.0.5:8444/#pair=123456&qk=…&h=…&p=8443",
  "host": "twindesk-abc123.local", "port": 8443, "ip": "192.168.0.5", "allIps": ["192.168.0.5"],
  "devices": [{"id": "…", "name": "iPhone", "os": "ios", "model": "", "online": true, "ip": "192.168.0.9", "remote": true, "watching": false, "pairedAt": 1734}]
}
```

- `url` is what to type on the iPhone (short `.local` name when the mDNS alias is held, else the secure or
  plain address). `code` is the 6-digit pairing code; `qr` is the QR link that already carries it.
- `devices` are the browsers/phones that opened or paired TwinDesk Web (the iPhone included).
- On an older TwinDesk without these routes `GET /v1/maco/info` answers `404 {"error": "not MACO TwinDesk"}`.

## MACO 2.0 side (staged in `work/twindesk-clone/`, not in this repo)

- `maco/twindesk_bridge.py` — `TwinDeskBridge` (stdlib `urllib`): `status()`, `info()`, `web()`,
  `open_web()`, `iphone_pairing()`, `devices()`, `pair_state()`, `set_pair()`, `audio()`, `set_audio()`,
  `kvm()`, `layout()`, `set_layout()`, `send_text()`, `send_files()`, `task_alert_*()`, `ask()`,
  `device_status()`, `screenshot()`.
- `maco/routers/twindesk_api.py` — FastAPI router `/api/core/twindesk/*` (key-protected like `/api/ios/*`).
- `TWINDESK_API_SPEC.md`, `MERGE_NOTES.md` — full spec and the merge steps into MACO 2.0.

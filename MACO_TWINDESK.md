# MACO TwinDesk

MACO's personal clone of **TwinDesk v3.3.5** (`InukaAsith/TwinDesk`, GNU GPL-3.0) — so Macho's
**Windows PC** and **iPhone** work together natively with **MACO 2.0**:

- **iPhone without an App Store app or Shortcuts:** open Safari → `http://twindesk.local` → enter the
  6-digit code (or scan the QR code) → the iPhone pairs with the PC: screen mirror / extend, touchpad &
  keyboard, files, clipboard, notifications, camera, remote.
- **Windows app:** the TwinDesk Windows installer/portable, rebranded **MACO TwinDesk**, with the MACO
  dark/glass look, MACO icons, Uzbek default UI on the iPhone web page, and a local API for MACO 2.0.

## What differs from upstream TwinDesk (v3.3.5)

| Area | MACO TwinDesk |
|---|---|
| Windows installer name | `MACO TwinDesk` product name, shortcut `MACO TwinDesk`, artifacts `MACO-TwinDesk-Setup-3.3.5.exe` / `MACO-TwinDesk-Portable-3.3.5.exe` (exe stays `TwinDesk.exe`; same appId `org.macshare.windows` and data folder `%APPDATA%\MacShare` so nothing internal breaks) |
| Window / tray / About | title and tray tooltip `MACO TwinDesk`; About links point here, upstream credited |
| Icons | new MACO icon: dark squircle, twin screens, mint **M** (`web/`, `windows/assets/`, `windows/installer/icon.ico`) |
| TwinDesk Web (`twindesk.local`) | MACO dark/glass theme (`web/maco.css`), dark default, **Uzbek (`web/lang/uz.js`, 622 strings) as the default language**, `MACO TwinDesk` title / manifest name |
| Updates | update check points to this repository (`shared/updates.js`: `Maco3X/maco-twindesk`), never to upstream |
| Local API | **on by default** (`windows/settings.js`: `localApi !== false`); new routes `GET /v1/maco/info`, `POST /v1/maco/web/open` (`windows/maco-api.js`, `shared/localapi.js`) for MACO 2.0's bridge (`maco/twindesk_bridge.py`) |
| Build | `.github/workflows/maco-windows.yml`: unsigned **x64 installer + x64 Portable** on `windows-latest` (push to `main` or manual run), uploaded as artifacts. `windows-helper/capture/build.cmd` adds `/D_SILENCE_EXPERIMENTAL_COROUTINE_DEPRECATION_WARNINGS` so the capture helper compiles on the current `windows-latest` MSVC (14.52 turned the deprecated `<experimental/coroutine>` use into error C2338) |

Everything else — the pairing, screens, files, clipboard, input lane — is upstream TwinDesk 3.3.5.

## Download & install (Windows)

The installer is built by GitHub Actions:

1. Actions → **Build MACO TwinDesk (Windows)** → latest run → artifact **`maco-twindesk-windows-x64`**
   (contains `MACO-TwinDesk-Setup-3.3.5.exe`) or **`maco-twindesk-portable-x64`**
   (`MACO-TwinDesk-Portable-3.3.5.exe`).
2. Run the installer (or the Portable `.exe`). It is unsigned: on first launch choose
   *More info → Run anyway*.
3. In **MACO TwinDesk**, open **TwinDesk Web** (the page in the app) and switch it on — a 6-digit code and
   QR code appear. `http://twindesk.local` now resolves on the local network.
4. On the **iPhone** (same Wi-Fi): Safari → `http://twindesk.local` → enter the code (or point the Camera
   at the QR code). Optional: **Share → Add to Home Screen** — it then opens like an app.
5. General › **Local API** is already on — MACO 2.0's bridge (`maco/twindesk_bridge.py`) reads
   `%APPDATA%\MacShare\local-api.json` and can list devices, send clipboard/files, and fetch the iPhone
   pairing link/code.

> Note: iPhone ↔ Windows over TwinDesk Web needs both devices on the same Wi-Fi. Full screen mirroring,
> files and clipboard work in the browser page. (The TwinDesk app for iPhone itself is upstream's IPA and
> is not part of this clone.)

## Bridge for MACO 2.0

- **Local API (this app, 127.0.0.1 only, per-run key):** see [docs/maco-bridge.md](docs/maco-bridge.md)
  — upstream routes (`/v1/status`, `/v1/send`, `/v1/clipboard`, `/v1/pair`, `/v1/audio`, `/v1/kvm`,
  `/v1/layout`, `/v1/debug/*`, `/v1/task-alert/*`) plus MACO's `/v1/maco/info` and `/v1/maco/web/open`.
- **MCP:** upstream's `tools/twindesk-mcp/server.js` (Debug tools) stays available; `.mcp.json` at the repo
  root points to it.
- **Python bridge (in this repo):** `maco/twindesk_bridge.py` — standard-library-only client
  MACO 2.0 imports (`from maco.twindesk_bridge import TwinDeskBridge`); it reads
  `%APPDATA%\MacShare\local-api.json` (or `$MACO_TWINDESK_API_FILE`) and calls
  `/v1/maco/info`, `/v1/maco/web/open`, `/v1/status`, `/v1/clipboard` and `/v1/send`.
  Run `python -m maco.twindesk_bridge` to print the current info as JSON.

## Build locally

```powershell
cd windows
npm install
npm run dist -- x64            # windows\dist\MACO-TwinDesk-Setup-3.3.5.exe
npm run dist:portable -- x64   # windows\dist\MACO-TwinDesk-Portable-3.3.5.exe
```

The GitHub Actions workflow `.github/workflows/maco-windows.yml` does the same on `windows-latest`
(Node 20, Rust for the tdfast input lane, C# helper via `windows-helper/build.cmd`).

## Credits & licence

- Upstream: **TwinDesk** © 2026 inukaasith — https://github.com/InukaAsith/TwinDesk — GNU GPL-3.0.
- MACO TwinDesk is a modified copy distributed under the same **GPL-3.0** licence (`LICENSE`); the
  original copyright notices are kept in every file.
- Adaptation: `Maco3X` (Macho) — MACO branding, Uzbek web UI, Local API bridge, Windows build workflow.

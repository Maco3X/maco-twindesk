"""MACO 2.0 bridge to MACO TwinDesk's Local API.

MACO TwinDesk writes ``local-api.json`` (``{"url", "port", "key"}``) into its
own user-data folder while the Local API is on. The API listens on 127.0.0.1
only, wants the per-run key as a Bearer token, and refuses browser requests,
so only programs on the same computer can use it. See docs/maco-bridge.md.

Standard library only, so MACO can import this without extra installs:

    from maco.twindesk_bridge import TwinDeskBridge

    bridge = TwinDeskBridge()
    print(bridge.info())          # app, version, connected device, web pairing
    bridge.open_web()             # open the TwinDesk Web page in the browser
    bridge.send_clipboard("salom")
    bridge.send_files([r"C:\\Users\\macho\\rasm.png"])

The API file is found via, in order: the ``api_file`` argument, the
``MACO_TWINDESK_API_FILE`` environment variable, ``%APPDATA%\\MacShare`` on
Windows, and ``~/.config/MacShare`` elsewhere. If the file is missing, MACO
TwinDesk is not running or its Local API is switched off
(General > Local API).
"""

from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Iterable, Optional

API_FILE_NAME = "local-api.json"
ENV_API_FILE = "MACO_TWINDESK_API_FILE"


class TwinDeskError(RuntimeError):
    """MACO TwinDesk could not be reached, or it refused the request."""


def default_api_file() -> Path:
    env = os.environ.get(ENV_API_FILE)
    if env:
        return Path(env)
    appdata = os.environ.get("APPDATA")
    if appdata:
        return Path(appdata) / "MacShare" / API_FILE_NAME
    return Path.home() / ".config" / "MacShare" / API_FILE_NAME


class TwinDeskBridge:
    def __init__(self, api_file: Optional[os.PathLike] = None, timeout: float = 10.0):
        self.api_file = Path(api_file) if api_file else default_api_file()
        self.timeout = timeout

    # -- connection -------------------------------------------------------

    def _endpoint(self) -> tuple[str, str]:
        try:
            data = json.loads(self.api_file.read_text(encoding="utf-8"))
        except FileNotFoundError:
            raise TwinDeskError(
                f"{self.api_file} topilmadi: MACO TwinDesk ishlamayapti yoki "
                "Local API o'chirilgan (General > Local API)."
            ) from None
        except (OSError, ValueError) as exc:
            raise TwinDeskError(f"{self.api_file} o'qilmadi: {exc}") from exc
        url, key = data.get("url"), data.get("key")
        if not url or not key:
            raise TwinDeskError(f"{self.api_file} ichida url/key yo'q.")
        return str(url).rstrip("/") + "/", str(key)

    def _request(self, method: str, route: str, body: Optional[dict] = None) -> Any:
        base, key = self._endpoint()
        payload = None
        headers = {"Authorization": f"Bearer {key}"}
        if method == "POST":
            payload = json.dumps(body or {}).encode("utf-8")
            headers["Content-Type"] = "application/json"
        req = urllib.request.Request(base + route, data=payload, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.loads(resp.read().decode("utf-8") or "{}")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")
            raise TwinDeskError(f"MACO TwinDesk {method} {route}: HTTP {exc.code} {detail}") from exc
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            raise TwinDeskError(f"MACO TwinDesk'ga ulanib bo'lmadi ({method} {route}): {exc}") from exc

    # -- MACO routes ------------------------------------------------------

    def info(self) -> dict:
        """GET /v1/maco/info — app, version, connected device, web pairing."""
        return self._request("GET", "maco/info")

    def open_web(self) -> dict:
        """POST /v1/maco/web/open — open TwinDesk Web in this PC's browser."""
        return self._request("POST", "maco/web/open")

    # -- upstream routes MACO uses ----------------------------------------

    def status(self) -> dict:
        """GET /v1/status — {connected, device}."""
        return self._request("GET", "status")

    def send_clipboard(self, text: str) -> dict:
        """POST /v1/clipboard — put text on this computer's clipboard."""
        return self._request("POST", "clipboard", {"text": text})

    def send_files(self, paths: Iterable[os.PathLike]) -> dict:
        """POST /v1/send — send files to the paired device (absolute paths)."""
        absolute = [str(Path(p).expanduser().resolve()) for p in paths]
        if not absolute:
            raise TwinDeskError("Yuboriladigan fayl berilmadi.")
        return self._request("POST", "send", {"paths": absolute})


if __name__ == "__main__":
    print(json.dumps(TwinDeskBridge().info(), ensure_ascii=False, indent=2))

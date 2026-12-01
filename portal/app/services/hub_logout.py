"""Best-effort stop of the caller's own JupyterHub server during Portal logout."""
from __future__ import annotations
import json
import urllib.error
import urllib.request


def stop_own_server(hub_api: str, internal_token: str, username: str,
                    *, timeout: float = 15.0) -> tuple[bool, str]:
    """Ask Hub's narrow internal stop endpoint to stop the authenticated Portal user's server.

    The Portal supplies the username from its signed session, never from a form field. The shared
    internal secret authenticates this single operation; it is not a general API/admin token.
    """
    if not username or not internal_token:
        return False, "missing_internal_identity"
    api_root = hub_api.rstrip("/")
    if api_root.endswith("/api"):
        api_root = api_root[:-4]
    url = api_root + "/internal/portal-stop-server"
    body = json.dumps({"username": username}, separators=(",", ":")).encode("utf-8")
    req = urllib.request.Request(url, data=body, headers={
        "Content-Type": "application/json",
        "X-Internal-Token": internal_token,
    }, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return response.status in (200, 202, 204), f"http_{response.status}"
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return True, "server_absent"
        return False, f"http_{exc.code}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, type(exc).__name__

"""JupyterHub authenticator that delegates credential checks to the portal.

The portal PostgreSQL database is the single source of account truth. The hub never
stores passwords. Requests go over the internal Docker network with a shared secret
header; nginx does not expose /internal/."""
import asyncio
import json
import logging
import os
import urllib.error
import urllib.request

from jupyterhub.auth import Authenticator
from traitlets import Unicode

log = logging.getLogger("portal_auth")


class PortalAuthenticator(Authenticator):
    portal_url = Unicode(os.environ.get("PORTAL_INTERNAL_URL", "http://portal:8000")).tag(config=True)
    timeout = 5

    def _verify_sync(self, username: str, password: str):
        body = json.dumps({"username": username, "password": password}).encode()
        req = urllib.request.Request(
            self.portal_url.rstrip("/") + "/internal/verify", data=body, method="POST",
            headers={"Content-Type": "application/json",
                     "X-Internal-Token": os.environ.get("INTERNAL_TOKEN", "")})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                return json.load(resp)
        except (urllib.error.URLError, TimeoutError, ValueError) as exc:
            log.error("portal verify failed: %s", exc)
            return {"ok": False}

    async def authenticate(self, handler, data):
        username = (data.get("username") or "").strip().lower()
        password = data.get("password") or ""
        if not username or not password:
            return None
        result = await asyncio.to_thread(self._verify_sync, username, password)
        if not result.get("ok"):
            return None
        return {
            "name": username,
            "auth_state": {"role": result.get("role"), "gpu_allowed": bool(result.get("gpu_allowed"))},
        }

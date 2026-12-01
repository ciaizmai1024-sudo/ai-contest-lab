"""Hub-internal endpoint for the Portal to stop the account logging out.

The endpoint accepts only the shared Portal/Hub internal secret and exposes only a stop-current
server action. It does not mint tokens or provide a general Hub API proxy.
"""
import asyncio
import hmac
import json
import os
import re

from jupyterhub.handlers.base import BaseHandler
from tornado import web

USERNAME_RE = re.compile(r"^[a-z0-9_]{3,32}$")


class PortalStopServerHandler(BaseHandler):
    def check_xsrf_cookie(self):
        # This machine-to-machine endpoint has its own constant-time INTERNAL_TOKEN check below;
        # browser XSRF cookies are scoped to /hub/ and are intentionally not forwarded by Portal.
        return

    async def post(self):
        expected = os.environ.get("INTERNAL_TOKEN", "")
        given = self.request.headers.get("X-Internal-Token", "")
        if not expected or not hmac.compare_digest(given.encode(), expected.encode()):
            raise web.HTTPError(403)
        try:
            body = json.loads(self.request.body or b"{}")
        except (ValueError, TypeError):
            raise web.HTTPError(400, "invalid JSON")
        username = str(body.get("username", "")).strip().lower()
        if not USERNAME_RE.fullmatch(username):
            raise web.HTTPError(400, "invalid username")
        user = self.find_user(username)
        if user is None:
            self.set_status(204)
            return
        spawner = user.spawners.get("")
        if spawner is None or not spawner.active:
            self.set_status(204)
            return
        if spawner.pending == "stop":
            self.set_status(202)
            return
        if spawner.pending == "spawn":
            # Match Hub's own DELETE /server behavior: cancel an in-flight spawn before stopping.
            future = spawner._spawn_future
            if future:
                future.cancel()
            await asyncio.sleep(1)
            if spawner.pending:
                self.set_status(202)
                return
        elif spawner.pending:
            self.set_status(202)
            return
        self._jupyterhub_user = user
        await self.stop_single_user(user, "")
        self.set_status(202 if spawner._stop_pending else 204)

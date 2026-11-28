"""JupyterHub authenticator for single sign-on through the portal session.

Flow: a student logs in ONCE at the portal. nginx checks the portal session (auth_request) for
every /hub/ request and forwards X-Remote-User, X-Portal-GPU and X-Gateway-Token.
This handler trusts the identity only when the gateway secret matches. Notebook containers
share the Docker network but do not know the secret, so they cannot impersonate a student."""
import hmac
import os
import re

from jupyterhub.auth import Authenticator
from jupyterhub.handlers.base import BaseHandler

USER_RE = re.compile(r"^[a-z0-9_]{3,32}$")


class GatewayLoginHandler(BaseHandler):
    async def get(self):
        user = await self.login_user(None)
        if user:
            self._jupyterhub_user = user
            self.redirect(self.get_next_url(user))
        else:
            # no valid portal session: send the student to the portal login page
            self.redirect(os.environ.get("PORTAL_LOGIN_URL", "/"))


class GatewayAuthenticator(Authenticator):
    def get_handlers(self, app):
        return [("/login", GatewayLoginHandler)]

    async def authenticate(self, handler, data):
        headers = handler.request.headers
        expected = os.environ.get("GATEWAY_TOKEN", "")
        given = headers.get("X-Gateway-Token", "")
        if not expected or not hmac.compare_digest(given.encode(), expected.encode()):
            return None
        name = headers.get("X-Remote-User", "").strip().lower()
        if not USER_RE.match(name):
            return None
        return {
            "name": name,
            "auth_state": {
                "role": headers.get("X-Portal-Role", "student"),
                "gpu_allowed": headers.get("X-Portal-GPU", "0") == "1",
            },
        }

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


def _deliver_new_releases(username):
    """Give the student any release published since their last visit. Never blocks login."""
    try:
        from services.seeding import RELEASES, seed_user
        data_dir = os.environ.get("DATA_DIR", "")
        if not data_dir:
            return
        user_dir = os.path.join(data_dir, "users", username)
        os.makedirs(user_dir, exist_ok=True)
        uid = int(os.environ.get("NOTEBOOK_UID", "1000"))
        gid = int(os.environ.get("NOTEBOOK_GID", "1000"))
        seed_user(user_dir, os.environ.get("WELCOME_SRC_DIR", "/srv/hub/welcome"), RELEASES,
                  os.environ.get("RELEASES_SRC_DIR", "/srv/hub/releases"), uid, gid)
    except Exception:  # noqa: BLE001 - delivery problems must not stop the login; logged below
        import logging
        logging.getLogger("gateway_auth").exception("release delivery failed for %s", username)


class GatewayLoginHandler(BaseHandler):
    async def get(self):
        user = await self.login_user(None)
        if user:
            _deliver_new_releases(user.name)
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

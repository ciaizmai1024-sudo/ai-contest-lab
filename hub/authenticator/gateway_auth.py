"""JupyterHub authenticator for single sign-on through the portal session.

Flow: a student logs in ONCE at the portal. nginx checks the portal session (auth_request) for
every /hub/ request and forwards X-Remote-User, X-Portal-GPU and X-Gateway-Token.
This handler trusts the identity only when the gateway secret matches. Notebook containers
share the Docker network but do not know the secret, so they cannot impersonate a student."""
import asyncio
import hmac
import os
import re

from jupyterhub.auth import Authenticator
from jupyterhub.handlers.base import BaseHandler

USER_RE = re.compile(r"^[a-z0-9_]{3,32}$")


def _deliver_new_releases(username, role="student"):
    """Give the student any course published since their last visit (idempotent, self-healing).
    Runs at Hub login so a new course reaches students without restarting their notebooks."""
    try:
        from services.seeding import seeder_for
        users_dir = os.environ.get("SEED_USERS_DIR") or os.path.join(os.environ.get("DATA_DIR", ""), "users")
        if not users_dir or users_dir == "users":
            return
        os.makedirs(users_dir, exist_ok=True)
        report = seeder_for(users_dir).seed_user(username, course_group="worker" if role == "worker" else "student")
        if report.get("status") != "ok":
            import logging
            logging.getLogger("gateway_auth").warning("delivery %s: %s", username, report)
    except Exception:  # noqa: BLE001 - delivery problems must not stop the login; logged below
        import logging
        logging.getLogger("gateway_auth").exception("release delivery failed for %s", username)


class GatewayLoginHandler(BaseHandler):
    async def get(self):
        user = await self.login_user(None)
        if user:
            state = await user.get_auth_state() or {}
            await asyncio.to_thread(_deliver_new_releases, user.name, state.get("role", "student"))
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

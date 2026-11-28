"""Native JupyterHub API-token access for external IDE clients (VS Code / PyCharm / REST).

nginx sends every /user/ and /hub/api/ request to the portal as an auth subrequest. A browser is
recognised by its portal session cookie; an external client is recognised by the Authorization
header it obtained on /hub/token. The token itself is a JupyterHub token: we ask the hub whose
token it is by calling GET /hub/api/user with that very token. We never create, store or compare
tokens ourselves, and the hub still enforces its own scope/RBAC rules afterwards. This module adds
only the rules the hub cannot know: the account must exist in the portal, be enabled, have changed
its initial password, be allowed to use external IDEs, and may only touch its own notebook.
"""
import hashlib
import json
import re
import time
import urllib.error
import urllib.parse
import urllib.request

USER_PATH = re.compile(r"^/(?:hub/)?user/(?P<user>[a-z0-9_]{3,32})(?:/|$)")
HUB_USER_PATH = re.compile(r"^/hub/api/users/([a-z0-9_]{3,32})(/.*)?$")
# A token may only read its own hub identity/model; everything else under /hub/api/ (user lists,
# admin views, other students) stays behind the browser session.
SELF_HUB_API = ("/hub/api", "/hub/api/", "/hub/api/user", "/hub/api/user/token")
READ_METHODS = ("GET", "HEAD", "OPTIONS")
OWN_SERVER_WRITE = re.compile(r"^/hub/api/users/([a-z0-9_]{3,32})/server$")
TOKEN_RE = re.compile(r"^[!-~]{16,512}$")          # printable, no whitespace, bounded length
CACHE_TTL = 5.0                                     # seconds; keeps revocation nearly immediate
_token_cache = {}                                   # sha256(token) -> (expires_at, identity|None)


class HubUnavailable(RuntimeError):
    """The hub could not be reached; access is denied rather than treated as anonymous."""


def hub_api_allowed(path, name):
    """May this token touch this hub API path at all? Own identity/model, own server list and own
    token list: never another student, never an admin view. Which method is good enough for the
    path is decided by own_write_allowed()."""
    if path in SELF_HUB_API:
        return True
    match = HUB_USER_PATH.match(path)
    if not match or match.group(1) != name:
        return False
    rest = match.group(2) or ""
    return rest in ("", "/server", "/servers", "/tokens") or rest.startswith("/servers/")


def own_write_allowed(path, name, method):
    """A token is read-only everywhere except for one's own notebook server: starting and stopping
    it is what an IDE needs (and what the hub UI does with a browser session). Minting or revoking
    tokens with a token - a privilege escalation a stolen IDE token must not get - stays denied,
    and so is every other write."""
    if (method or "GET").upper() in READ_METHODS:
        return True
    match = OWN_SERVER_WRITE.match(path)
    return bool(match) and match.group(1) == name and (method or "").upper() in ("POST", "DELETE")


def client_token_source(headers):
    """(source, credential). source is 'header' for Authorization/Access-Token and 'query' for a
    token the client only put in the URL. JupyterHub 6 refuses URL tokens by itself, and a URL
    token lands in every proxy log on the way, so callers must refuse the 'query' case."""
    auth = (headers.get("authorization") or "").strip()
    if auth:
        parts = auth.split()
        scheme = parts[0].lower()
        if scheme in ("bearer", "token", "jupyter"):
            # "Bearer" alone carries no credential; "Bearer a b" is malformed
            return "header", (parts[1] if len(parts) == 2 else None)
        if len(parts) == 1:
            return "header", parts[0]                    # bare token value, no scheme
        return "header", None                            # some other scheme (Basic, ...)
    legacy = (headers.get("access-token") or "").strip()  # old jupyter-server style header
    if legacy:
        return "header", legacy
    query = (headers.get("x-query-token") or "").strip()
    if query:
        return "query", query
    # nginx cannot forward $arg_token inside an auth subrequest (that subrequest has no query
    # string of its own), so the token is read out of the original URI nginx did forward.
    uri = headers.get("x-original-path") or headers.get("x-original-uri") or ""
    for part in uri.split("?", 1)[1].split("&") if "?" in uri else []:
        if part.startswith("token="):
            return "query", (urllib.parse.unquote(part[len("token="):]) or None)
    return None, None


def client_token(headers):
    """The client credential, preferring the Authorization header."""
    return client_token_source(headers)[1]


def clear_cache():
    _token_cache.clear()


def _identity_lookup(hub_api, token):
    """Who does this token belong to? Asked of the hub, with the token itself. Cached for
    CACHE_TTL seconds because a JupyterLab/IDE page fires many requests per click."""
    key = hashlib.sha256(token.encode()).hexdigest()
    now = time.monotonic()
    hit = _token_cache.get(key)
    if hit and hit[0] > now:
        return hit[1]
    request = urllib.request.Request(hub_api.rstrip("/") + "/user",
                                     headers={"Authorization": "token " + token})
    try:
        with urllib.request.urlopen(request, timeout=5) as response:
            data = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            data = None                             # unknown, expired or revoked token
        else:
            raise HubUnavailable(f"hub answered {exc.code}") from exc
    except (urllib.error.URLError, TimeoutError, OSError, ValueError) as exc:
        # fail closed: no hub means no token access, never anonymous access
        raise HubUnavailable(type(exc).__name__) from exc
    identity = None
    if isinstance(data, dict) and data.get("kind") == "user" and data.get("name"):
        identity = {"name": str(data["name"]).lower(), "admin": bool(data.get("admin"))}
    _token_cache[key] = (now + CACHE_TTL, identity)
    if len(_token_cache) > 512:                     # bounded memory, no unbounded growth
        _token_cache.clear()
        _token_cache[key] = (now + CACHE_TTL, identity)
    return identity


def decide(path, method, token, hub_api, users, ide_enabled):
    """users: callable username -> portal user row. Returns (status, reason, username)."""
    if not ide_enabled:
        return 403, "IDE_DISABLED", None
    if not token or not TOKEN_RE.fullmatch(token):
        return 401, "TOKEN_FORMAT", None
    requested = USER_PATH.match(path)
    if requested is None and not path.startswith("/hub/api"):
        return 403, "PATH_DENIED", None
    try:
        identity = _identity_lookup(hub_api, token)
    except HubUnavailable:
        return 503, "HUB_UNAVAILABLE", None
    if identity is None:
        return 401, "TOKEN_INVALID", None
    if identity["admin"]:
        # an administrator token can act for anybody; an IDE must use the student's own token
        return 403, "ADMIN_TOKEN", identity["name"]
    name = identity["name"]
    user = users(name)
    if user is None or not user.active:
        return 403, "ACCOUNT_DISABLED", name
    if user.must_change_password:
        return 403, "PASSWORD_GATE", name
    if requested is not None:
        if requested.group("user") != name:
            return 403, "CROSS_USER", name
        return 200, "", name
    # hub API with a token: own identity/model/servers only, and writes are limited to starting
    # and stopping one's own notebook server (never token minting, never another student's path)
    if not hub_api_allowed(path, name):
        return 403, "SCOPE_DENIED", name
    if not own_write_allowed(path, name, method):
        return 403, "METHOD_DENIED", name
    return 200, "", name

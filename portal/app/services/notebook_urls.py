"""Browser URLs for JupyterHub user servers (the Hub API lives under /hub/, user servers do not)."""
from urllib.parse import quote


def user_lab_root(username: str) -> str:
    """Return the canonical browser path to this user's Lab root: /user/<name>/lab/tree/."""
    return f"/user/{quote(username, safe='')}/lab/tree/"


def user_lab_file(username: str, relative_path: str) -> str:
    """Return a Lab browser URL, preserving directory separators while escaping path components."""
    return user_lab_root(username) + quote(relative_path, safe="/")


def user_lab_file_template(relative_path: str) -> str:
    """URL template for rendering with `.format(username=...)` after authentication."""
    return "/user/{username}/lab/tree/" + quote(relative_path, safe="/")

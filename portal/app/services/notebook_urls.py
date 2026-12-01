"""Notebook browser links that start the caller's Hub server before opening a file."""
from urllib.parse import quote


def _spawn_next(target: str, *, username_template: bool = False) -> str:
    # JupyterHub's /hub/spawn GET starts an idle user's server and redirects to `next`;
    # if already running, it redirects immediately. Encode the complete /user/... target
    # as one query parameter. Preserve the named username placeholder for later formatting.
    safe = "{}" if username_template else ""
    return "/hub/spawn?next=" + quote(target, safe=safe)


def user_lab_root(username: str) -> str:
    """Link to the user's Lab root, spawning their server if it is stopped."""
    target = f"/user/{quote(username, safe='')}/lab/tree/"
    return _spawn_next(target)


def user_lab_file(username: str, relative_path: str, *, fragment: str = "") -> str:
    """Link to a work-folder file, starting the user's server if needed."""
    target = f"/user/{quote(username, safe='')}/lab/tree/{relative_path}"
    if fragment:
        target += "#" + fragment
    return _spawn_next(target)


def user_lab_file_template(relative_path: str) -> str:
    """URL template for rendering with `.format(username=...)` after authentication."""
    target = "/user/{username}/lab/tree/" + relative_path
    return _spawn_next(target, username_template=True)

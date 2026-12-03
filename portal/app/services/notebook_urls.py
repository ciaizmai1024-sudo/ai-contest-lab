"""Browser links: bind JupyterHub to the current Portal account before spawning."""
from urllib.parse import quote


HUB_ENTRY = '/hub/login'


def _spawn_next(username: str, relative_path: str = '', *, fragment: str = '', template=False) -> str:
    # The login handler always authenticates via the gateway, not a pre-existing Hub cookie.
    # Naming the spawner also prevents an implicit spawn for the wrong current Hub user.
    name = '{username}' if template else quote(username, safe='')
    target = f'/user/{name}/lab/tree/' + quote(relative_path, safe='/')
    if fragment:
        target += '#' + quote(fragment, safe='=')
    safe = '{}' if template else ''
    spawn = f'/hub/spawn/{name}?next=' + quote(target, safe=safe)
    return '/hub/login?next=' + quote(spawn, safe=safe)


def user_lab_root(username: str) -> str:
    return _spawn_next(username)


def user_lab_file(username: str, relative_path: str, *, fragment: str = '') -> str:
    return _spawn_next(username, relative_path, fragment=fragment)


def user_lab_file_template(relative_path: str) -> str:
    return _spawn_next('', relative_path, template=True)


def clear_hub_cookies(response, username: str = ''):
    """Expire Hub and user-server cookies at their actual browser path scopes."""
    for path in ('/', '/hub', '/hub/'):
        for name in ('jupyterhub-hub-login', 'jupyterhub-session-id', 'jupyterhub-session', '_xsrf'):
            response.delete_cookie(name, path=path)
    if username:
        name = quote(username, safe='')
        for path in ('/', f'/user/{name}', f'/user/{name}/'):
            for cookie in (f'jupyterhub-user-{name}', f'{name}--server-cookie', '_xsrf'):
                response.delete_cookie(cookie, path=path)

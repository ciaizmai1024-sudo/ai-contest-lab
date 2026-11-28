"""JupyterHub configuration (Phase 1). All paths/values come from environment variables."""
import os
import sys

from dockerspawner import DockerSpawner

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from services.gpu_slots import GpuSlots  # noqa: E402

c = get_config()  # noqa: F821

DATA_DIR = os.environ["DATA_DIR"]          # same absolute path inside hub and on host
HUB_STATE = os.path.join(DATA_DIR, "hub")
USERS_DIR = os.path.join(DATA_DIR, "users")
NB_UID = int(os.environ.get("NOTEBOOK_UID", "1000"))
NB_GID = int(os.environ.get("NOTEBOOK_GID", "1000"))

c.JupyterHub.authenticator_class = "portal_auth.PortalAuthenticator"
# Authorization is decided by the portal (active flag + password). No second allow-list here.
c.Authenticator.allow_all = True
c.Authenticator.enable_auth_state = True   # carries gpu_allowed from the portal
c.JupyterHub.bind_url = "http://:8000"
c.JupyterHub.hub_ip = "0.0.0.0"
# Static address (see docker-compose.yml). Used in JUPYTERHUB_API_URL given to notebook servers.
c.JupyterHub.hub_connect_ip = os.environ.get("HUB_IP", "172.28.10.10")
c.JupyterHub.cookie_secret_file = os.path.join(HUB_STATE, "cookie_secret")
c.JupyterHub.db_url = "sqlite:///" + os.path.join(HUB_STATE, "jupyterhub.sqlite")
c.JupyterHub.allow_named_servers = False
c.JupyterHub.shutdown_on_logout = False
c.JupyterHub.cleanup_servers = False          # keep running servers when hub restarts
c.ConfigurableHTTPProxy.should_start = True
c.Spawner.start_timeout = 300
c.Spawner.http_timeout = 120
c.Spawner.default_url = "/lab"

c.JupyterHub.spawner_class = DockerSpawner
# One student image for CPU and GPU. GPU is a per-spawn resource choice (see _choose_device).
c.DockerSpawner.image = os.environ.get("NOTEBOOK_IMAGE", "ai-contest-notebook:stable")
c.DockerSpawner.use_internal_hostname = True
c.DockerSpawner.network_name = os.environ.get("DOCKER_NETWORK", "ai-contest-network")
c.DockerSpawner.name_template = "nb-{username}"
c.DockerSpawner.remove = True                  # container removed on stop; data lives in volume
c.DockerSpawner.debug = False
c.DockerSpawner.notebook_dir = "/home/jovyan/work"
# IMPORTANT: use {raw_username} (validated to [a-z0-9_] by the portal), not {username}.
# {username} is DockerSpawner's escaped name ("stutest_a" -> "stutest-5fa") and would create
# a different, root-owned host directory than the one prepared in pre_spawn_hook.
c.DockerSpawner.volumes = {os.path.join(USERS_DIR, "{raw_username}"): {"bind": "/home/jovyan/work", "mode": "rw"}}
c.DockerSpawner.extra_create_kwargs = {"user": f"{NB_UID}:{NB_GID}"}
c.DockerSpawner.mem_limit = os.environ.get("NB_CPU_MEM_LIMIT", "2G")
c.DockerSpawner.cpu_limit = float(os.environ.get("NB_CPU_LIMIT", "2"))
BASE_HOST_CONFIG = {
    "pids_limit": 512,
    "cap_drop": ["ALL"],
    "security_opt": ["no-new-privileges:true"],
    "privileged": False,
}
c.DockerSpawner.extra_host_config = dict(BASE_HOST_CONFIG)

GPU_DEVICE_REQUEST = [{"Driver": "nvidia", "Count": -1, "Capabilities": [["gpu"]]}]
GPU_LIMIT = int(os.environ.get("GPU_CONCURRENCY", "4"))


def _count_gpu_containers():
    """Number of running notebook containers that hold a GPU device request."""
    import docker
    client = docker.DockerClient(base_url="unix://var/run/docker.sock")
    n = 0
    for ctr in client.containers.list(filters={"name": "nb-"}):
        if (ctr.attrs.get("HostConfig") or {}).get("DeviceRequests"):
            n += 1
    return n


GPU_SLOTS = GpuSlots(GPU_LIMIT, _count_gpu_containers)


WELCOME_SRC_DIR = os.environ.get("WELCOME_SRC_DIR", "/srv/hub/welcome")
SEED_MARKER = ".ai_contest_seeded"


def _seed_welcome(path):
    """Copy the orientation notebook once. The marker prevents re-copying if the student deletes it."""
    import shutil
    marker = os.path.join(path, SEED_MARKER)
    if os.path.exists(marker) or not os.path.isdir(WELCOME_SRC_DIR):
        return
    for name in os.listdir(WELCOME_SRC_DIR):
        dst = os.path.join(path, name)
        if not os.path.exists(dst):
            shutil.copy2(os.path.join(WELCOME_SRC_DIR, name), dst)
            os.chown(dst, NB_UID, NB_GID)
    with open(marker, "w") as f:
        f.write("seeded\n")
    os.chown(marker, NB_UID, NB_GID)


def _prepare_user_dir(spawner):
    """Create the per-user persistent directory with the notebook uid/gid (never shared)."""
    import re
    if not re.fullmatch(r"[a-z0-9_]{3,32}", spawner.user.name):
        raise ValueError("refusing to create directory for unsafe username")
    path = os.path.join(USERS_DIR, spawner.user.name)
    os.makedirs(path, mode=0o750, exist_ok=True)
    os.chown(path, NB_UID, NB_GID)
    _seed_welcome(path)


async def _choose_device(spawner):
    """Decide CPU or GPU for this spawn. Never mutate the shared class-level config dicts."""
    state = await spawner.user.get_auth_state() or {}
    spawner.extra_host_config = dict(BASE_HOST_CONFIG)
    mode = "cpu"
    if state.get("gpu_allowed"):
        if GPU_SLOTS.try_reserve(spawner.user.name):
            spawner.extra_host_config["device_requests"] = GPU_DEVICE_REQUEST
            mode = "gpu"
        else:
            # GPU is full: the student still gets a working CPU notebook.
            mode = "cpu-fallback"
    spawner.environment = {**(spawner.environment or {}), "AI_CONTEST_GPU_MODE": mode}
    spawner.log.info("device for %s: %s", spawner.user.name, mode)


async def _pre_spawn(spawner):
    _prepare_user_dir(spawner)
    await _choose_device(spawner)


def _release_slot(spawner):
    GPU_SLOTS.release(spawner.user.name)


c.Spawner.pre_spawn_hook = _pre_spawn
c.Spawner.post_start_hook = _release_slot   # container is now counted by Docker itself
c.Spawner.post_stop_hook = _release_slot

# Idle culler: stop servers that have been inactive for IDLE_TIMEOUT seconds (frees GPU slots).
IDLE_TIMEOUT = int(os.environ.get("IDLE_TIMEOUT", "3600"))
c.JupyterHub.services = [{
    "name": "idle-culler",
    "command": [sys.executable, "-m", "jupyterhub_idle_culler",
                f"--timeout={IDLE_TIMEOUT}", "--cull-every=300", "--concurrency=5"],
}]
c.JupyterHub.load_roles = [{
    "name": "idle-culler-role",
    "scopes": ["list:users", "read:users:activity", "read:servers", "delete:servers"],
    "services": ["idle-culler"],
}]

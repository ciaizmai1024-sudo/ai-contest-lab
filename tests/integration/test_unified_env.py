"""Unified notebook image: CPU mode vs GPU mode (same image, GPU granted at spawn).
Run:  sg docker -c "python3 -m unittest -v tests/integration/test_unified_env.py"
Requires the platform to be running with ai-contest-notebook:stable built."""
import json
import os
import sys
import time
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_phase1 as t  # noqa: E402

ENV_CHECK = os.path.join(HERE, "..", "notebook", "env_check.py")
CPU_STU, GPU_STU, TEACHER = "itest_a", "itest_g", "itest_teacher"


def cli(args, stdin=None, check=True):
    # add-user legitimately fails if the account already exists; everything else must succeed.
    return t.sh(f"docker compose exec -T portal python -m app.cli {args}", check=check,
                input_text=stdin)


def prepare():
    cli(f"add-user --username {CPU_STU} --name 测试A --password-file -", stdin=t.PW + "\n", check=False)
    cli(f"set-password --username {CPU_STU} --password-file -", stdin=t.PW + "\n")
    cli(f"set-gpu --username {CPU_STU} --off")
    cli(f"add-user --username {GPU_STU} --name 测试G --password-file -", stdin=t.PW + "\n", check=False)
    cli(f"set-password --username {GPU_STU} --password-file -", stdin=t.PW + "\n")
    cli(f"set-gpu --username {GPU_STU} --on")
    cli(f"add-user --username {TEACHER} --name 测试教师 --role teacher --password-file -", stdin=t.PW + "\n", check=False)
    cli(f"set-password --username {TEACHER} --password-file -", stdin=t.PW + "\n")
    for u in (CPU_STU, GPU_STU):
        if t.container_for(u):
            t.stop_via_hub(u)


def spawn(user):
    op, _, code, url, body = t.Phase1().hub_login(user)
    # 503 while the server is still starting is normal right after login: keep waiting below.
    starting = code == 503 and f"/user/{user}/" in url
    if code != 200 and not starting:
        raise AssertionError(f"login {user} failed: {code}")
    op.open(t.BASE + f"/hub/spawn/{user}", timeout=60).read()
    for _ in range(100):
        try:
            with op.open(t.BASE + f"/user/{user}/lab", timeout=60) as r:
                if r.status == 200 and "spawn-pending" not in r.geturl():
                    return op
        except urllib.error.HTTPError:
            pass
        time.sleep(3)
    raise AssertionError(f"{user} notebook not ready")


def inspect(cid):
    return json.loads(t.sh(f"docker inspect {cid}").stdout)[0]


def env_of(cid):
    env = inspect(cid)["Config"]["Env"]
    return {k: v for k, v in (e.split("=", 1) for e in env if "=" in e)}


def run_env_check(cid, gpu):
    with open(ENV_CHECK, "rb") as f:
        import subprocess
        r = subprocess.run(["docker", "exec", "-i", cid, "python", "-"], input=f.read(),
                           capture_output=True, timeout=900, cwd=t.ROOT)
    out = r.stdout.decode() + r.stderr.decode()
    return r.returncode, out


class UnifiedEnv(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        prepare()

    def test_01_single_image_used_for_both_modes(self):
        self.assertEqual(t.sh("docker image inspect ai-contest-notebook:stable --format '{{.Id}}'").returncode, 0)
        op = spawn(CPU_STU)
        cid = t.container_for(CPU_STU)
        self.assertEqual(inspect(cid)["Config"]["Image"], "ai-contest-notebook:stable")
        self.__class__.cpu_cid = cid

    def test_02_cpu_student_has_no_gpu_device(self):
        d = inspect(self.__class__.cpu_cid)
        self.assertFalse(d["HostConfig"]["DeviceRequests"], "CPU student must not receive a GPU")
        self.assertEqual(env_of(self.__class__.cpu_cid)["AI_CONTEST_GPU_MODE"], "cpu")

    def test_03_cpu_student_env_check_passes(self):
        rc, out = run_env_check(self.__class__.cpu_cid, gpu=False)
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn("device=cpu", out)
        self.assertIn("RESULT PASS", out)

    def test_04_gpu_student_gets_gpu(self):
        spawn(GPU_STU)
        cid = t.container_for(GPU_STU)
        self.assertIsNotNone(cid)
        self.__class__.gpu_cid = cid
        d = inspect(cid)
        self.assertTrue(d["HostConfig"]["DeviceRequests"], "GPU student must receive a GPU device request")
        self.assertEqual(env_of(cid)["AI_CONTEST_GPU_MODE"], "gpu")
        self.assertEqual(d["Config"]["Image"], "ai-contest-notebook:stable")

    def test_05_gpu_student_env_check_passes_on_cuda(self):
        rc, out = run_env_check(self.__class__.gpu_cid, gpu=True)
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn("device=cuda", out)
        self.assertIn("RTX 3080", out)
        self.assertIn("RESULT PASS", out)
        self.__class__.gpu_log = out

    def test_06_mode_switch_keeps_files(self):
        marker = os.path.join(t.DATA, "users", CPU_STU, "switch_marker.txt")
        with open(marker, "w") as f:
            f.write("keep-me\n")
        # Teacher grants GPU to the CPU student; student must restart the server to switch.
        cli(f"set-gpu --username {CPU_STU} --on")
        t.stop_via_hub(CPU_STU)
        spawn(CPU_STU)
        cid = t.container_for(CPU_STU)
        self.assertEqual(env_of(cid)["AI_CONTEST_GPU_MODE"], "gpu")
        self.assertTrue(inspect(cid)["HostConfig"]["DeviceRequests"])
        r = t.sh(f"docker exec {cid} cat /home/jovyan/work/switch_marker.txt")
        self.assertEqual(r.stdout.strip(), "keep-me")
        # revoke again
        cli(f"set-gpu --username {CPU_STU} --off")
        t.stop_via_hub(CPU_STU)

    def test_07_gpu_student_files_and_welcome_notebook(self):
        p = os.path.join(t.DATA, "users", GPU_STU, "00_欢迎使用.ipynb")
        self.assertTrue(os.path.exists(p))
        with open(p, encoding="utf-8") as f:
            nb = json.load(f)
        self.assertEqual(nb["nbformat"], 4)
        src = "".join("".join(c["source"]) for c in nb["cells"])
        self.assertIn("torch.cuda.is_available()", src)


if __name__ == "__main__":
    unittest.main()

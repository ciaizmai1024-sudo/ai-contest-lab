"""Immutable, Portal-only snapshots for homework and practice exams.

Student notebooks are untrusted code and are never executed here. Uploads accept a structurally
valid ipynb plus optional PNG/JPEG screenshots. Each attempt receives a random directory and
metadata manifest; later submissions cannot overwrite it.
"""
import hashlib
import json
import os
import re
import shutil
import struct
import tempfile
import uuid
from pathlib import Path

MAX_FILE = 25 * 1024 * 1024
MAX_ATTEMPT = 50 * 1024 * 1024
MAX_USER_TOTAL = 500 * 1024 * 1024
NAME_RE = re.compile(r"^[^/\\\x00-\x1f]{1,160}$")


class SubmissionError(ValueError):
    pass


def _safe_name(name):
    name = os.path.basename((name or "").replace("\\", "/"))
    if not NAME_RE.fullmatch(name) or name in (".", ".."):
        raise SubmissionError("无效文件名")
    ext = Path(name).suffix.lower()
    if ext not in (".ipynb", ".png", ".jpg", ".jpeg"):
        raise SubmissionError("仅允许Notebook(.ipynb)和PNG/JPEG截图")
    return name, ext


def _validate_file(path, ext):
    if ext == ".ipynb":
        try:
            with open(path, encoding="utf-8") as f:
                nb = json.load(f)
            if nb.get("nbformat") != 4 or not isinstance(nb.get("cells"), list):
                raise SubmissionError("Notebook格式无效（需要nbformat 4）")
            if len(nb["cells"]) > 5000:
                raise SubmissionError("Notebook单元格数量超限")
            for cell in nb["cells"]:
                if cell.get("cell_type") not in ("code", "markdown", "raw"):
                    raise SubmissionError("Notebook包含未知单元类型")
        except (UnicodeDecodeError, json.JSONDecodeError, OSError) as exc:
            raise SubmissionError("Notebook不是可解析的UTF-8 JSON") from exc
        return
    with open(path, "rb") as f:
        head = f.read(24)
    if ext == ".png":
        if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
            raise SubmissionError("PNG文件头无效")
        width, height = struct.unpack(">II", head[16:24])
    else:
        if len(head) < 3 or head[:3] != b"\xff\xd8\xff":
            raise SubmissionError("JPEG文件头无效")
        # JPEG dimensions are not trusted/parsed in the portal; byte size and extension are bounded.
        return
    if width <= 0 or height <= 0 or width * height > 80_000_000:
        raise SubmissionError("截图像素尺寸超限")


def _existing_bytes(root, student_id):
    folder = Path(root) / str(student_id)
    if not folder.exists():
        return 0
    total = 0
    for attempt in folder.iterdir():
        meta = attempt / "manifest.json"
        if attempt.is_dir() and not attempt.is_symlink() and meta.is_file() and not meta.is_symlink():
            try:
                total += os.path.getsize(meta)
                for item in json.load(open(meta, encoding="utf-8")):
                    total += int(item["size"])
            except Exception:
                # Corrupt metadata does not grant extra quota.
                raise SubmissionError("已有提交快照元数据无法验证，需管理员检查")
    return total


def store_snapshot(root, student_id, assignment_id, version_no, uploads):
    """uploads is an iterable of (original_filename, binary_stream). Returns immutable snapshot metadata."""
    if not re.fullmatch(r"[0-9a-f]{32}", assignment_id or ""):
        raise SubmissionError("作业编号无效")
    items, names, total = [], set(), 0
    for original, stream in uploads:
        name, ext = _safe_name(original)
        if name in names:
            raise SubmissionError("同一次提交不能包含重名文件")
        names.add(name)
        data = bytearray()
        while True:
            chunk = stream.read(1024 * 1024)
            if not chunk:
                break
            total += len(chunk)
            if len(data) + len(chunk) > MAX_FILE or total > MAX_ATTEMPT:
                raise SubmissionError("单文件不得超过25MiB，单次提交不得超过50MiB")
            data.extend(chunk)
        if not data:
            raise SubmissionError(f"文件为空：{name}")
        items.append((name, ext, bytes(data)))
    if not any(ext == ".ipynb" for _, ext, _ in items):
        raise SubmissionError("提交至少需要一个.ipynb文件")
    if _existing_bytes(root, student_id) + total > MAX_USER_TOTAL:
        raise SubmissionError("个人作业快照已达到500MiB配额，请联系教师")

    student_dir = Path(root) / str(student_id)
    student_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    snapshot_id = uuid.uuid4().hex
    temp = Path(tempfile.mkdtemp(prefix=".snapshot-", dir=student_dir))
    try:
        manifest = []
        for name, ext, data in items:
            stored = uuid.uuid4().hex + ext
            path = temp / stored
            with open(path, "xb") as f:
                f.write(data)
            os.chmod(path, 0o440)
            _validate_file(path, ext)
            manifest.append({"name": name, "stored_name": stored, "type": ext[1:],
                             "size": len(data), "sha256": hashlib.sha256(data).hexdigest()})
        with open(temp / "manifest.json", "x", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
            f.write("\n")
        os.chmod(temp / "manifest.json", 0o440)
        os.chmod(temp, 0o550)
        final = student_dir / f"{assignment_id}-{version_no:04d}-{snapshot_id}"
        os.rename(temp, final)
        return snapshot_id, str(final), manifest
    except BaseException:
        shutil.rmtree(temp, ignore_errors=True)
        raise


def list_snapshots(root, student_id, assignment_id=None):
    folder = Path(root) / str(student_id)
    if not folder.is_dir() or folder.is_symlink():
        return []
    result = []
    for path in sorted(folder.iterdir()):
        if not path.is_dir() or path.is_symlink() or (assignment_id and not path.name.startswith(assignment_id + "-")):
            continue
        mf = path / "manifest.json"
        if not mf.is_file() or mf.is_symlink():
            continue
        with open(mf, encoding="utf-8") as f:
            files = json.load(f)
        result.append({"path": str(path), "files": files, "id": path.name})
    return result


def verify_snapshot(snapshot_path, manifest):
    """Recheck a stored snapshot against its manifest. Returns (ok, problems)."""
    problems = []
    folder = Path(snapshot_path)
    if folder.is_symlink() or not folder.is_dir():
        return False, ["快照目录缺失或为符号链接"]
    for item in manifest:
        path = safe_file(snapshot_path, item.get("stored_name", ""))
        if path is None:
            problems.append(f"文件缺失：{item.get('name')}")
            continue
        if path.stat().st_size != int(item.get("size", -1)):
            problems.append(f"大小不符：{item.get('name')}")
            continue
        digest = hashlib.sha256()
        with open(path, "rb") as f:
            for chunk in iter(lambda: f.read(1024 * 1024), b""):
                digest.update(chunk)
        if digest.hexdigest() != item.get("sha256"):
            problems.append(f"SHA256不符：{item.get('name')}")
    return not problems, problems


def safe_file(snapshot_path, stored_name):
    if not re.fullmatch(r"[0-9a-f]{32}\.(?:ipynb|png|jpg|jpeg)", stored_name or ""):
        return None
    folder = Path(snapshot_path)
    if folder.is_symlink() or not folder.is_dir():
        return None
    path = folder / stored_name
    if path.is_symlink() or not path.is_file():
        return None
    return path

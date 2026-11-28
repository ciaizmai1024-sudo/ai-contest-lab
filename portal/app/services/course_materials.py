"""Teacher-uploaded course materials, outside student containers and release trees.

Files and their metadata are stored in a Portal-only volume under random IDs. Uploads are streamed,
limited and validated; writes use an atomic directory rename. Access checks belong in the router.
"""
import hashlib
import json
import os
import re
import shutil
import tempfile
import uuid
import zipfile
from pathlib import Path

MAX_BYTES = 25 * 1024 * 1024
MAX_EXPANDED = 200 * 1024 * 1024
RELEASE = re.compile(r"^[a-z0-9][a-z0-9._-]{2,63}$")
ITEM = re.compile(r"^[0-9a-f]{32}$")


class MaterialError(ValueError):
    pass


def _root(root, release):
    if not RELEASE.fullmatch(release or ""):
        raise MaterialError("无效课程编号")
    return Path(root) / release


def _valid_document(path, kind):
    with open(path, "rb") as f:
        head = f.read(8)
    if kind == "pdf":
        if not head.startswith(b"%PDF-"):
            raise MaterialError("文件不是有效的 PDF 格式")
        return
    if not head.startswith(b"PK\x03\x04"):
        raise MaterialError("文件不是有效的 PPTX 格式")
    try:
        with zipfile.ZipFile(path) as z:
            names = set(z.namelist())
            if "[Content_Types].xml" not in names or "ppt/presentation.xml" not in names:
                raise MaterialError("PPTX 缺少必要文件")
            if len(names) > 10000 or sum(i.file_size for i in z.infolist()) > MAX_EXPANDED:
                raise MaterialError("PPTX 解压大小超限")
    except (zipfile.BadZipFile, OSError) as exc:
        raise MaterialError("无法解析 PPTX 文件") from exc


def save(root, release, stream, filename, visibility, uploader):
    if visibility not in ("student", "teacher"):
        raise MaterialError("无效访问权限")
    filename = os.path.basename((filename or "").replace("\\", "/"))
    if not filename or len(filename) > 180 or any(ord(c) < 32 for c in filename):
        raise MaterialError("无效文件名")
    kind = Path(filename).suffix.lower().lstrip(".")
    if kind not in ("pdf", "pptx"):
        raise MaterialError("仅支持 PDF 或 PPTX")
    folder = _root(root, release)
    folder.mkdir(parents=True, exist_ok=True, mode=0o700)
    item_id = uuid.uuid4().hex
    tmp = Path(tempfile.mkdtemp(prefix=".upload-", dir=folder))
    try:
        target = tmp / "content"
        size = 0
        digest = hashlib.sha256()
        with open(target, "xb") as out:
            while True:
                chunk = stream.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > MAX_BYTES:
                    raise MaterialError("文件超过 25 MiB 限制")
                digest.update(chunk)
                out.write(chunk)
        if not size:
            raise MaterialError("文件为空")
        _valid_document(target, kind)
        meta = {"id": item_id, "release_id": release, "name": filename, "type": kind,
                "visibility": visibility, "sha256": digest.hexdigest(), "size": size,
                "version": 1, "uploader": uploader}
        with open(tmp / "metadata.json", "x", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False)
        os.rename(tmp, folder / item_id)
        return meta
    except BaseException:
        shutil.rmtree(tmp, ignore_errors=True)
        raise


def get(root, release, item_id):
    if not ITEM.fullmatch(item_id or ""):
        return None
    try:
        folder = _root(root, release) / item_id
        if folder.is_symlink() or not folder.is_dir():
            return None
        meta_file, content = folder / "metadata.json", folder / "content"
        if meta_file.is_symlink() or content.is_symlink():
            return None
        with open(meta_file, encoding="utf-8") as f:
            meta = json.load(f)
        if (meta.get("id") != item_id or meta.get("release_id") != release or
                meta.get("visibility") not in ("student", "teacher") or
                meta.get("type") not in ("pdf", "pptx") or not content.is_file()):
            return None
        return meta, content
    except (OSError, ValueError, MaterialError):
        return None


def list_for(root, release, is_teacher=False):
    try:
        folder = _root(root, release)
        names = sorted(os.listdir(folder))
    except (OSError, MaterialError):
        return []
    items = []
    for name in names:
        found = get(root, release, name)
        if found and (is_teacher or found[0]["visibility"] == "student"):
            items.append(found[0])
    return items

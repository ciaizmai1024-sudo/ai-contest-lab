"""Storage and bounded ZIP validation for group-scoped practice packages."""
import fcntl
import json
import re
import shutil
from contextlib import contextmanager
import stat
import tempfile
import time
import uuid
import zipfile
from pathlib import Path, PurePosixPath

MAX_UPLOAD = 512 * 1024**2
MAX_EXPANDED = 2 * 1024**3
MAX_STORE = 8 * 1024**3
MIN_FREE = 5 * 1024**3
MAX_FILES = 5000
GROUPS = {"student": "学生组", "worker": "职工组"}


class PackageError(ValueError):
    pass


class PackageBusy(PackageError):
    pass


def packages(root, *, metadata='package.json'):
    if not root:
        return []
    rows = []
    for item in Path(root).glob('pack-*'):
        try:
            row = json.loads((item / metadata).read_text(encoding='utf-8'))
            if row['id'] == item.name and row['group'] in GROUPS:
                rows.append(row)
        except (OSError, ValueError, TypeError, KeyError):
            continue
    return sorted(rows, key=lambda row: row['published_at'], reverse=True)


def _legacy_destination(ident, title):
    label = ''.join(c if c.isalnum() else '_' for c in title).strip('_')[:30]
    return f'教师发布练习包/{label or "练习包"}_{ident}'


def folder_name(title):
    name = title.strip()
    if (not name or len(name) > 80 or len(name.encode('utf-8')) > 255
            or name.startswith('.') or name == '教师发布练习包'
            or any(c in '/\\:' or ord(c) < 32 or ord(c) == 127 for c in name)):
        raise PackageError('名称必须是有效的工作目录名称（最多 80 字），不能含路径分隔符。')
    return name


def delivery_destination(row):
    if row.get('layout') == 'named':
        return folder_name(row['title'])
    return _legacy_destination(row['id'], row['title'])


@contextmanager
def active_payload(root, ident):
    """Prevent deletion while Hub copies the package; no write access needed in Hub."""
    item = Path(root) / ident
    metadata = item / 'package.json'
    try:
        handle = metadata.open('rb')
    except FileNotFoundError:
        yield None
        return
    with handle:
        fcntl.flock(handle, fcntl.LOCK_SH)
        yield item / 'files' if metadata.is_file() else None


def delete(root, ident):
    if not re.fullmatch(r'pack-[a-f0-9]{32}', ident):
        return False
    item = Path(root) / ident
    metadata = item / 'package.json'
    try:
        handle = metadata.open('rb')
    except FileNotFoundError:
        return False
    with handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise PackageBusy('练习包正在下发，请稍后重试。') from exc
        try:
            metadata.rename(item / 'deleted.json')
        except FileNotFoundError:
            return False
        shutil.rmtree(item / 'files')
        return True


def publish(root, archive, group, title, actor):
    """Caller holds the upload lock; commit the entire validated package by directory rename."""
    if group not in GROUPS:
        raise PackageError('请选择有效组别。')
    title = folder_name(title)
    root = Path(root)
    # Reserve names even after deletion so an old learner copy cannot be mistaken for a new release.
    if any(row.get('layout') == 'named' and row['title'] == title
           for row in packages(root) + packages(root, metadata='deleted.json')):
        raise PackageError('该目录名称已使用，请为新版本选择其他名称。')
    ident = 'pack-' + uuid.uuid4().hex
    try:
        # Bound central-directory allocation before ZipFile builds its list of entries.
        directory = zipfile._EndRecData(archive)
        if (not directory or directory[zipfile._ECD_SIZE] > 16 * 1024**2
                or directory[zipfile._ECD_ENTRIES_TOTAL] > MAX_FILES):
            raise PackageError('ZIP 目录无效或超过条目限制。')
        with zipfile.ZipFile(archive) as bundle:
            files = bundle.infolist()
            total = sum(info.file_size for info in files)
            if not files or len(files) > MAX_FILES or total > MAX_EXPANDED:
                raise PackageError('ZIP 为空，或超过 5000 个条目 / 解压后 2 GiB 限制。')
            if sum(row['bytes'] for row in packages(root)) + total > MAX_STORE:
                raise PackageError('练习包存储额度已满。')
            if shutil.disk_usage(root).free < total + MIN_FREE:
                raise PackageError('剩余磁盘空间不足。')
            seen = set()
            count = 0
            with tempfile.TemporaryDirectory(dir=root, prefix='.extract-') as temp:
                stage = Path(temp)
                payload = stage / 'files'
                payload.mkdir()
                for info in files:
                    name = info.orig_filename
                    if not (info.flag_bits & 0x800):
                        for encoding in ('utf-8', 'gb18030'):
                            try:
                                name = name.encode('cp437').decode(encoding)
                                break
                            except UnicodeError:
                                pass
                    parts = name.rstrip('/').split('/')
                    kind = stat.S_IFMT(info.external_attr >> 16)
                    if (len(parts) > 24 or len(name.encode('utf-8')) > 2048 or '\\' in name or ':' in name
                            or any(p in ('', '.', '..') or len(p.encode('utf-8')) > 255
                                   or any(ord(c) < 32 for c in p) for p in parts)
                            or kind not in (0, stat.S_IFREG, stat.S_IFDIR) or info.flag_bits & 1):
                        raise PackageError('ZIP 包含不安全路径、链接、特殊文件或加密条目。')
                    key = PurePosixPath(*parts)
                    if key in seen:
                        raise PackageError('ZIP 包含重复路径。')
                    seen.add(key)
                    if any(p.startswith(('.seeded_', '.seed-copy-')) for p in parts):
                        raise PackageError('ZIP 包含平台保留的文件名。')
                    dest = payload.joinpath(*parts)
                    if info.is_dir():
                        dest.mkdir(parents=True, exist_ok=True)
                    else:
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        with bundle.open(info) as src, dest.open('xb') as dst:
                            shutil.copyfileobj(src, dst, 1024**2)
                        count += 1
                if not count:
                    raise PackageError('ZIP 没有可下发的文件。')
                row = dict(id=ident, title=title.strip(), group=group, actor=actor,
                           published_at=int(time.time()), files=count, bytes=total,
                           layout='named', destination=title)
                (stage / 'package.json').write_text(json.dumps(row, ensure_ascii=False), encoding='utf-8')
                stage.rename(root / ident)
                return row
    except (zipfile.BadZipFile, NotImplementedError, RuntimeError, EOFError,
            FileExistsError, NotADirectoryError, IsADirectoryError) as exc:
        raise PackageError('ZIP 损坏、压缩格式不支持或包含冲突路径。') from exc

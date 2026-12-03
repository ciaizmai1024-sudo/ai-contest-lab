"""Teacher-only streaming ZIP publication. Notebook code is never executed here."""
import asyncio
import fcntl
import os
import shutil
import tempfile
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from starlette.concurrency import run_in_threadpool
from starlette.requests import ClientDisconnect


def create_router(current_user, render, check_csrf, store):
    router = APIRouter()
    route = '/teacher/practice-packages'

    def require_teacher(user):
        if not user or user.role not in ('teacher', 'admin'):
            raise HTTPException(403)

    @router.get(route)
    def index(request: Request, user=Depends(current_user)):
        require_teacher(user)
        root = os.environ.get('PRACTICE_PACKAGES_DIR', '')
        return render(request, 'teacher_practice_packages.html', user=user,
                      packages=store.packages(root), groups=store.GROUPS)

    @router.delete(route, status_code=204)
    def delete(request: Request, package_id: str, user=Depends(current_user)):
        require_teacher(user)
        check_csrf(request, request.headers.get('X-CSRF-Token'))
        root = os.environ.get('PRACTICE_PACKAGES_DIR')
        if not root or not Path(root).is_dir():
            raise HTTPException(503, '练习包存储未配置。')
        try:
            removed = store.delete(root, package_id)
        except store.PackageBusy as exc:
            raise HTTPException(409, str(exc)) from exc
        if not removed:
            raise HTTPException(404, '练习包不存在或已删除。')
        return Response(status_code=204)

    @router.post(route, status_code=201)
    async def upload(request: Request, group: str, title: str, user=Depends(current_user)):
        require_teacher(user)
        check_csrf(request, request.headers.get('X-CSRF-Token'))
        if group not in store.GROUPS:
            raise HTTPException(400, '请选择有效组别。')
        try:
            title = store.folder_name(title)
        except store.PackageError as exc:
            raise HTTPException(400, str(exc)) from exc
        if request.headers.get('content-type') != 'application/zip':
            raise HTTPException(415, '请上传 ZIP 文件。')
        length = request.headers.get('content-length', '')
        if length and (not length.isdecimal() or len(length) > 12 or int(length) > store.MAX_UPLOAD):
            raise HTTPException(413, '上传上限为 512 MiB。')
        root = os.environ.get('PRACTICE_PACKAGES_DIR')
        if not root or not Path(root).is_dir():
            raise HTTPException(503, '练习包存储未配置。')
        with (Path(root) / '.upload.lock').open('a') as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError as exc:
                raise HTTPException(409, '已有练习包正在上传，请稍后再试。') from exc
            if shutil.disk_usage(root).free < store.MIN_FREE + store.MAX_UPLOAD:
                raise HTTPException(507, '剩余磁盘空间不足。')
            with tempfile.TemporaryFile(dir=root) as archive:
                size = 0
                chunks = request.stream()
                try:
                    async with asyncio.timeout(1800):
                        while True:
                            chunk = await asyncio.wait_for(anext(chunks, None), timeout=30)
                            if chunk is None:
                                break
                            size += len(chunk)
                            if size > store.MAX_UPLOAD:
                                raise HTTPException(413, '上传上限为 512 MiB。')
                            if chunk:
                                await run_in_threadpool(archive.write, chunk)
                except TimeoutError as exc:
                    raise HTTPException(408, '上传停滞或超时，请重试。') from exc
                except ClientDisconnect as exc:
                    raise HTTPException(400, '上传连接已中断。') from exc
                try:
                    return await run_in_threadpool(store.publish, root, archive, group, title, user.username)
                except store.PackageError as exc:
                    raise HTTPException(400, str(exc)) from exc

    return router

"""Poll only registered student notebooks, freeze changed code, and grade with protected AST rubrics.

This worker NEVER executes notebook code and has no Docker socket. Execution-grade runners are a
separate future phase requiring a stronger isolation design. Student directories are mounted RO.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import logging
import os
import re
import stat
import time
import uuid
from datetime import datetime, timezone
from pathlib import Path, PurePosixPath

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError

from portal.app import models
from portal.app.db import Base, SessionLocal, engine
from portal.app.services.notebook_grading import code_content_hash, grade_registered_notebook

log=logging.getLogger("notebook_grader")
MAX_NOTEBOOK_BYTES=25*1024*1024
MAX_NOTEBOOK_CELLS=5000
USER_RE=re.compile(r"^[a-z0-9_]{3,32}$")
ID_RE=re.compile(r"^[a-z0-9][a-z0-9-]{1,95}$")
RID_RE=re.compile(r"^[a-z0-9][a-z0-9._-]{2,63}$")
O_NOFOLLOW=getattr(os,"O_NOFOLLOW",0)


def _clean_relative(value: str, suffix: str=".ipynb") -> tuple[str,...]:
    p=PurePosixPath(value or "")
    if p.is_absolute() or ".." in p.parts or not p.parts or "\\" in value or p.suffix.lower()!=suffix:
        raise ValueError("unsafe registered relative path")
    return p.parts


def read_student_file(users_root: str, username: str, destination: str, relative_file: str):
    """Open each path segment relative to a no-follow directory fd; never follows student symlinks."""
    if not USER_RE.fullmatch(username):raise ValueError("unsafe username")
    destination_path=PurePosixPath(destination or "")
    if destination_path.is_absolute() or not destination_path.parts or any(
            p in ("",".","..") for p in destination_path.parts):
        raise ValueError("unsafe course destination")
    parts=destination_path.parts+_clean_relative(relative_file)
    if any(p in ("",".","..") for p in parts):raise ValueError("unsafe path component")
    fds=[]
    try:
        fd=os.open(users_root,os.O_RDONLY|os.O_DIRECTORY|O_NOFOLLOW);fds.append(fd)
        for part in (username,)+parts[:-1]:
            fd=os.open(part,os.O_RDONLY|os.O_DIRECTORY|O_NOFOLLOW,dir_fd=fd);fds.append(fd)
        f=os.open(parts[-1],os.O_RDONLY|O_NOFOLLOW,dir_fd=fds[-1])
        try:
            st=os.fstat(f)
            if not stat.S_ISREG(st.st_mode):raise ValueError("not regular file")
            if st.st_size<0 or st.st_size>MAX_NOTEBOOK_BYTES:raise ValueError("notebook size limit")
            chunks=[];total=0
            while True:
                b=os.read(f,1024*1024)
                if not b:break
                total+=len(b)
                if total>MAX_NOTEBOOK_BYTES:raise ValueError("notebook size limit")
                chunks.append(b)
            return b"".join(chunks),st.st_size,st.st_mtime
        finally:os.close(f)
    except FileNotFoundError:
        return None
    finally:
        for fd in reversed(fds):
            try:os.close(fd)
            except OSError:pass


def _sha(data: bytes)->str:return hashlib.sha256(data).hexdigest()

def semantic_code_hash(notebook: dict)->str:return code_content_hash(notebook)


def _load_definition_files(curriculum_root: str, private_root: str):
    root=Path(curriculum_root).resolve()
    metadata_path=root/"grading"/"notebooks.json"
    if metadata_path.is_symlink() or not metadata_path.is_file():raise RuntimeError("grading registry missing")
    catalog=json.loads(metadata_path.read_text(encoding="utf-8"))
    manifest=json.loads((root/"manifest.json").read_text(encoding="utf-8"))
    releases={r["release_id"]:r for r in manifest.get("releases",[]) if r.get("published")}
    definitions={}
    for d in catalog.get("notebooks",[]):
        if not ID_RE.fullmatch(d.get("notebook_id","")) or not RID_RE.fullmatch(d.get("release_id","")):
            continue
        release=releases.get(d["release_id"])
        if not release or str(release.get("version"))!=str(d.get("release_version")):
            definitions[d["notebook_id"]]={"definition":d,"release":release,"rubric":None,"config_error":"release_version_mismatch"}
            continue
        try:
            rel=_clean_relative(d["relative_path"])
            template=root/"releases"/d["release_id"]
            for part in rel:template=template/part
            resolved=template.resolve(strict=True)
            if root not in resolved.parents or template.is_symlink() or _sha(resolved.read_bytes())!=d["template_sha256"]:
                raise ValueError("template checksum mismatch")
            ref=d.get("private_rubric_ref","")
            if not re.fullmatch(r"[a-z0-9_-]{3,96}\.json",ref):raise ValueError("bad private rubric ref")
            p=Path(private_root)/ref
            if p.is_symlink() or not p.is_file():raise FileNotFoundError("private rubric absent")
            private=json.loads(p.read_text(encoding="utf-8"))
            if private.get("notebook_id")==d["notebook_id"]:
                rubric=private
            else:
                rubric=next((x for x in private.get("notebooks",[]) if x.get("notebook_id")==d["notebook_id"]),None)
            if rubric is None:raise ValueError("private rubric notebook missing")
            definitions[d["notebook_id"]]={"definition":d,"release":release,"rubric":rubric,"config_error":""}
        except (OSError,ValueError,json.JSONDecodeError) as exc:
            definitions[d["notebook_id"]]={"definition":d,"release":release,"rubric":None,"config_error":type(exc).__name__}
    return definitions


def _ensure_progress(db,user_id,definition):
    p=db.scalar(select(models.NotebookProgress).where(models.NotebookProgress.user_id==user_id,
                                                       models.NotebookProgress.notebook_id==definition["notebook_id"]))
    if p is None:
        p=models.NotebookProgress(user_id=user_id,notebook_id=definition["notebook_id"],
             release_id=definition["release_id"],relative_path=definition["relative_path"])
        db.add(p);db.flush()
    return p


def _snapshot(data:bytes,root:str,user_id:int,notebook_id:str,code_hash:str)->str:
    if not ID_RE.fullmatch(notebook_id):raise ValueError("bad notebook id")
    folder=Path(root)/str(user_id)/notebook_id
    folder.mkdir(parents=True,exist_ok=True,mode=0o750)
    if folder.is_symlink():raise ValueError("snapshot folder symlink")
    full_hash=_sha(data)
    dest=folder/(code_hash+"-"+full_hash[:16]+".ipynb")
    if dest.exists():
        if dest.is_symlink() or _sha(dest.read_bytes())!=full_hash:
            raise ValueError("snapshot filename/content hash mismatch")
        return str(dest.relative_to(root))
    tmp=folder/("."+uuid.uuid4().hex+".tmp")
    with open(tmp,"xb") as f:f.write(data)
    os.chmod(tmp,0o440);os.replace(tmp,dest)
    return str(dest.relative_to(root))


def scan_once(users_root: str, curriculum_root: str, private_root: str, snapshots_root: str,
              session_factory=SessionLocal, stability_seconds: float=1.0, requested_only: bool=False) -> dict:
    defs=_load_definition_files(curriculum_root,private_root)
    seen=jobs=missing=unchanged=unstable=manual=0
    with session_factory() as db:
        forced={(p.user_id,p.notebook_id) for p in db.scalars(select(models.NotebookProgress).where(
            models.NotebookProgress.force_scan.is_(True)))}
        if requested_only and not forced:return {"students":0,"notebooks_seen":0,"queued":0,"missing":0,
                                                  "unchanged":0,"unstable":0,"manual_review":0}
        ids={uid for uid,_ in forced} if requested_only else None
        stmt=select(models.User).where(models.User.active.is_(True),models.User.role=="student")
        if ids is not None:stmt=stmt.where(models.User.id.in_(ids))
        students=list(db.scalars(stmt))
        for user in students:
            for notebook_id,item in defs.items():
                if requested_only and (user.id,notebook_id) not in forced:continue
                seen+=1; d=item["definition"]
                progress=_ensure_progress(db,user.id,d)
                progress.total_questions=int(d.get("question_count",0))
                if item["config_error"] or item["rubric"] is None:
                    progress.latest_status="manual_review";progress.latest_result_json=json.dumps(
                        {"message":"评分定义缺失、版本不匹配或模板已变化；请联系教师。"},ensure_ascii=False)
                    progress.scanned_at=datetime.now(timezone.utc);progress.force_scan=False;manual+=1;continue
                try:
                    found=read_student_file(users_root,user.username,item["release"]["destination"],d["relative_path"])
                except (OSError,ValueError) as exc:
                    progress.latest_status="manual_review";progress.latest_result_json=json.dumps(
                        {"message":"练习文件路径不安全，已停止自动读取。"},ensure_ascii=False)
                    progress.scanned_at=datetime.now(timezone.utc);progress.force_scan=False;manual+=1;continue
                if found is None:
                    progress.file_exists=False;progress.latest_status="not_started";progress.scanned_at=datetime.now(timezone.utc);progress.force_scan=False;missing+=1;continue
                data,size,mtime=found
                if size>MAX_NOTEBOOK_BYTES:
                    progress.latest_status="manual_review";progress.latest_result_json=json.dumps(
                        {"message":"Notebook超过自动检查大小限制。"},ensure_ascii=False)
                    progress.scanned_at=datetime.now(timezone.utc);progress.force_scan=False;manual+=1;continue
                try:
                    nb=json.loads(data.decode("utf-8"))
                    if nb.get("nbformat")!=4 or not isinstance(nb.get("cells"),list) or len(nb["cells"])>MAX_NOTEBOOK_CELLS:
                        raise ValueError("invalid notebook structure")
                    code_hash=semantic_code_hash(nb)
                except (UnicodeDecodeError,json.JSONDecodeError,ValueError,TypeError):
                    progress.latest_status="manual_review";progress.latest_result_json=json.dumps(
                        {"message":"Notebook尚未保存完整或格式无效，将等待下次检查。"},ensure_ascii=False)
                    progress.scanned_at=datetime.now(timezone.utc);progress.force_scan=False;manual+=1;continue
                full_hash=_sha(data)
                if code_hash!=progress.code_sha256:
                    time.sleep(stability_seconds)
                    again=read_student_file(users_root,user.username,item["release"]["destination"],d["relative_path"])
                    if again is None or _sha(again[0])!=full_hash:
                        unstable+=1;continue
                    data,size,mtime=again
                progress.file_exists=True;progress.file_size=size;progress.file_mtime=mtime
                progress.saved_at=datetime.fromtimestamp(mtime,timezone.utc);progress.file_sha256=full_hash
                progress.code_sha256=code_hash;progress.scanned_at=datetime.now(timezone.utc)
                if not code_hash or code_hash=="e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855":
                    progress.latest_status="in_progress";progress.force_scan=False;continue
                existing=db.scalar(select(models.NotebookGradeTask).where(
                    models.NotebookGradeTask.user_id==user.id,
                    models.NotebookGradeTask.notebook_id==notebook_id,
                    models.NotebookGradeTask.release_version==str(d["release_version"]),
                    models.NotebookGradeTask.rubric_version==int(d["rubric_version"]),
                    models.NotebookGradeTask.code_sha256==code_hash))
                if existing:
                    progress.latest_status=existing.status;progress.latest_score=existing.score
                    progress.max_score=existing.max_score;progress.latest_result_json=existing.result_json
                    progress.force_scan=False;unchanged+=1;continue
                snap=_snapshot(data,snapshots_root,user.id,notebook_id,code_hash)
                task=models.NotebookGradeTask(id=uuid.uuid4().hex,user_id=user.id,notebook_id=notebook_id,
                    release_id=d["release_id"],release_version=str(d["release_version"]),
                    rubric_version=int(d["rubric_version"]),relative_path=d["relative_path"],
                    template_sha256=d["template_sha256"],file_sha256=full_hash,code_sha256=code_hash,
                    snapshot_path=snap,status="queued",
                    max_score=float(d["max_score"]))
                db.add(task);progress.latest_status="queued";progress.max_score=float(d["max_score"])
                progress.force_scan=False;jobs+=1
        db.commit()
    return {"students":len(students),"notebooks_seen":seen,"queued":jobs,"missing":missing,
            "unchanged":unchanged,"unstable":unstable,"manual_review":manual}


def _snapshot_file(root: str, rel: str)->bytes:
    p=PurePosixPath(rel)
    if p.is_absolute() or ".." in p.parts or not p.parts:raise ValueError("unsafe snapshot path")
    base=Path(root).resolve();target=base.joinpath(*p.parts)
    if target.is_symlink():raise ValueError("snapshot symlink")
    resolved=target.resolve(strict=True)
    if base not in resolved.parents or not resolved.is_file():raise ValueError("snapshot unavailable")
    data=resolved.read_bytes()
    if len(data)>MAX_NOTEBOOK_BYTES:raise ValueError("snapshot too large")
    return data


def recover_stale_tasks(session_factory=SessionLocal, stale_after_minutes: int=15) -> int:
    """At worker restart, retry tasks abandoned while running; snapshots are immutable/idempotent."""
    from datetime import timedelta
    cutoff=datetime.now(timezone.utc)-timedelta(minutes=stale_after_minutes)
    with session_factory() as db:
        rows=list(db.scalars(select(models.NotebookGradeTask).where(
            models.NotebookGradeTask.status=="running",models.NotebookGradeTask.started_at<cutoff)))
        for task in rows:
            task.status="queued";task.started_at=None;task.error_code="worker_recovered"
        db.commit()
        return len(rows)


def grade_one(session_factory=SessionLocal,snapshots_root="",private_root=""):
    with session_factory() as db:
        task=db.scalar(select(models.NotebookGradeTask).where(models.NotebookGradeTask.status=="queued")
                       .order_by(models.NotebookGradeTask.created_at).with_for_update(skip_locked=True).limit(1))
        if task is None:return False
        task.status="running";task.started_at=datetime.now(timezone.utc);db.commit();task_id=task.id
    with session_factory() as db:
        task=db.get(models.NotebookGradeTask,task_id)
        if task is None:return True
        result={"questions":[]}
        try:
            nb=json.loads(_snapshot_file(snapshots_root,task.snapshot_path).decode("utf-8"))
            definition_file=Path(os.environ["CURRICULUM_ROOT"])/"grading/notebooks.json"
            catalog=json.loads(definition_file.read_text(encoding="utf-8"))
            definition=next(x for x in catalog["notebooks"] if x["notebook_id"]==task.notebook_id)
            rubric_ref=definition["private_rubric_ref"]
            if not re.fullmatch(r"[a-z0-9_-]{3,96}\.json",rubric_ref):raise ValueError("bad rubric ref")
            rubric_file=Path(private_root)/rubric_ref
            if rubric_file.is_symlink():raise ValueError("rubric symlink")
            private=json.loads(rubric_file.read_text(encoding="utf-8"))
            if private.get("notebook_id")==task.notebook_id:
                rubric=private
            else:
                rubric=next(x for x in private.get("notebooks",[]) if x.get("notebook_id")==task.notebook_id)
            result=grade_registered_notebook(nb,definition,rubric)
            task.status=result["status"];task.score=float(result["score"]);task.max_score=float(result["max_score"])
            task.result_json=json.dumps(result,ensure_ascii=False);task.error_code=""
        except Exception as exc: # do not leak source/hidden data into student-visible result
            log.exception("notebook grade task failed id=%s class=%s",task_id,type(exc).__name__)
            task.status="manual_review";task.error_code=type(exc).__name__
            result={"status":"manual_review","message":"评卷服务异常，已转人工检查。","questions":[]}
            task.result_json=json.dumps(result,ensure_ascii=False)
        task.finished_at=datetime.now(timezone.utc)
        progress=db.scalar(select(models.NotebookProgress).where(
            models.NotebookProgress.user_id==task.user_id,models.NotebookProgress.notebook_id==task.notebook_id))
        if progress:
            progress.latest_status=task.status;progress.latest_score=task.score;progress.max_score=task.max_score
            progress.latest_result_json=task.result_json
            progress.filled_questions=sum(1 for q in result.get("questions",[]) if q.get("status") not in ("missing_cell","manual_review"))
        db.commit()
    return True


def run_worker():
    Base.metadata.create_all(engine)
    users_root=os.environ["STUDENT_USERS_DIR"]
    curriculum_root=os.environ["CURRICULUM_ROOT"]
    private_root=os.environ["PRIVATE_RUBRICS_DIR"]
    snapshots_root=os.environ["GRADING_SNAPSHOTS_DIR"]
    full_scan_interval=max(60,int(os.environ.get("GRADING_SCAN_INTERVAL_SECONDS","300")))
    loop_interval=max(2,int(os.environ.get("GRADING_WORKER_LOOP_SECONDS","5")))
    last_full_scan=0.0
    while True:
        try:
            recovered=recover_stale_tasks()
            if recovered:log.warning("requeued %s stale grading tasks after worker restart",recovered)
            forced=scan_once(users_root,curriculum_root,private_root,snapshots_root,requested_only=True)
            if forced["notebooks_seen"]:log.info("requested scan summary %s",forced)
            now=time.monotonic()
            if now-last_full_scan>=full_scan_interval:
                report=scan_once(users_root,curriculum_root,private_root,snapshots_root)
                log.info("periodic scan summary %s",report);last_full_scan=now
            while grade_one(snapshots_root=snapshots_root,private_root=private_root):
                pass
        except Exception:
            log.exception("notebook grade worker cycle failed")
        time.sleep(loop_interval)

if __name__=="__main__":
    logging.basicConfig(level=os.environ.get("LOG_LEVEL","INFO"))
    run_worker()

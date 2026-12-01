"""Notebook evaluation status for students and daily learning monitoring for teachers."""
import csv
import hashlib
import io
import json
import re
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path, PurePosixPath
import os
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, Form, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse, StreamingResponse
from sqlalchemy import select

from .. import models
from ..services.notebook_snapshots import resolve_snapshot
from ..services.notebook_urls import user_lab_file_template

LOCAL=ZoneInfo("Asia/Shanghai")
NOTEBOOK_ID=re.compile(r"^[a-z0-9][a-z0-9-]{1,95}$")


def _day_range(day: date):
    start=datetime.combine(day,time.min,tzinfo=LOCAL).astimezone(timezone.utc)
    end=datetime.combine(day+timedelta(days=1),time.min,tzinfo=LOCAL).astimezone(timezone.utc)
    return start,end


def _safe_csv(value):
    text="" if value is None else str(value)
    return "'"+text if text.startswith(("=","+","-","@","\t","\r")) else text


def create_router(current_user,render,session_factory,check_csrf,curriculum_root: str|Path):
    router=APIRouter();root=Path(curriculum_root)
    registry_file=root/"grading"/"notebooks.json";manifest_file=root/"manifest.json"

    def definitions():
        try:catalog=json.loads(registry_file.read_text(encoding="utf-8"));manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc:raise HTTPException(status_code=503,detail="Notebook评卷目录不可用") from exc
        releases={r["release_id"]:r for r in manifest.get("releases",[]) if r.get("published")};rows=[]
        for raw in catalog.get("notebooks",[]):
            if not NOTEBOOK_ID.fullmatch(raw.get("notebook_id","")):continue
            release=releases.get(raw.get("release_id"));p=PurePosixPath(raw.get("relative_path",""))
            if not release or p.is_absolute() or ".." in p.parts or p.suffix!=".ipynb":continue
            row={k:v for k,v in raw.items() if k!="private_rubric_ref"}
            row["title"]=Path(raw["relative_path"]).stem;row["release_title"]=release.get("title",raw["release_id"])
            row["open_url"]=user_lab_file_template(release["destination"]+"/"+raw["relative_path"])
            rows.append(row)
        return rows

    def all_notebooks():
        """List every manifest Notebook; attach rubric only to explicitly registered files."""
        graded={(d["release_id"],d["relative_path"]):d for d in definitions()}
        try:manifest=json.loads(manifest_file.read_text(encoding="utf-8"))
        except (OSError,json.JSONDecodeError) as exc:raise HTTPException(status_code=503,detail="课程列表暂不可用") from exc
        rows=[]
        for release in manifest.get("releases",[]):
            if not release.get("published"):continue
            rid=release.get("release_id","");destination=release.get("destination","")
            dest=PurePosixPath(destination)
            if dest.is_absolute() or ".." in dest.parts:continue
            for filename in release.get("notebooks",[]):
                rel=PurePosixPath(filename if isinstance(filename,str) else "")
                if rel.is_absolute() or ".." in rel.parts or not rel.parts or rel.suffix!=".ipynb":continue
                path=rel.as_posix();rubric=graded.get((rid,path))
                if rubric:
                    row={**rubric,"gradable":True}
                else:
                    digest=hashlib.sha256(f"{rid}/{path}".encode()).hexdigest()[:20]
                    row={"notebook_id":"ungraded-"+digest,"release_id":rid,
                         "release_version":str(release.get("version","")),"relative_path":path,
                         "question_count":0,"max_score":None,"rubric_version":None,"gradable":False}
                row["title"]=Path(path).stem;row["release_title"]=release.get("title",rid)
                row["release_destination"]=destination
                row["open_url"]=user_lab_file_template(destination+"/"+path)
                rows.append(row)
        return rows

    def gate(user,roles):
        if user is None:return RedirectResponse("/?next=/student/notebooks/",status_code=303)
        if user.role not in roles:raise HTTPException(status_code=403)
        return None

    def daily_rows(db,day):
        start,end=_day_range(day)
        students=list(db.scalars(select(models.User).where(models.User.active.is_(True),models.User.role.in_(("student","worker"))).order_by(models.User.display_name,models.User.username)))
        all_progress=list(db.scalars(select(models.NotebookProgress)));rows=[]
        for student in students:
            p=[x for x in all_progress if x.user_id==student.id]
            saved=[x for x in p if x.saved_at and start<=x.saved_at.astimezone(timezone.utc)<end]
            tasks=list(db.scalars(select(models.NotebookGradeTask).where(models.NotebookGradeTask.user_id==student.id)))
            completed=[t for t in tasks if t.finished_at and start<=t.finished_at.astimezone(timezone.utc)<end]
            passed=[t for t in completed if t.status=="accepted"]
            completed.sort(key=lambda t:t.finished_at or t.created_at)
            first_today=completed[0] if completed else None
            latest=completed[-1] if completed else None
            recent=max([x.saved_at for x in p if x.saved_at]+[t.finished_at for t in tasks if t.finished_at],default=None)
            rows.append({"id":student.id,"name":student.display_name or student.username,"username":student.username,
              "saved_today":len(saved),"graded_today":len(completed),"passed_today":len(passed),
              "failed_today":sum(t.status in ("wrong_answer","partially_scored") for t in completed),
              "first_score":first_today.score if first_today else None,
              "latest_score":latest.score if latest else None,"best_score":max((t.score for t in completed if t.score is not None),default=None),
              "pending_jobs":sum(t.status in ("queued","running") for t in tasks),"last_activity":recent,"progress":p,"tasks":tasks})
        return rows

    @router.get("/student/notebooks/",response_class=HTMLResponse)
    def student_notebooks(request:Request,user=Depends(current_user)):
        response=gate(user,("student","worker","teacher","admin"))
        if response:return response
        defs=all_notebooks()
        with session_factory() as db:
            progress={p.notebook_id:p for p in db.scalars(select(models.NotebookProgress).where(models.NotebookProgress.user_id==user.id))}
            tasks=list(db.scalars(select(models.NotebookGradeTask).where(models.NotebookGradeTask.user_id==user.id).order_by(models.NotebookGradeTask.created_at.desc())))
        latest={}
        for task in tasks:latest.setdefault(task.notebook_id,task)
        rows=[]
        for d in defs:
            p=progress.get(d["notebook_id"]);task=latest.get(d["notebook_id"])
            result=json.loads(p.latest_result_json or "{}") if p else {}
            rows.append({**d,"progress":p,"task":task,"result":result,
                         "open_url":d["open_url"].format(username=quote(user.username,safe=""))})
        return render(request,"student_notebooks.html",user=user,rows=rows)

    @router.post("/student/notebooks/{notebook_id}/request-grade")
    def request_notebook_grade(notebook_id:str,request:Request,csrf:str=Form(""),user=Depends(current_user)):
        response=gate(user,("student","worker"))
        if response:return response
        check_csrf(request,csrf)
        d=next((x for x in definitions() if x["notebook_id"]==notebook_id),None)
        if d is None:raise HTTPException(status_code=404)
        now=datetime.now(timezone.utc)
        with session_factory() as db:
            progress=db.scalar(select(models.NotebookProgress).where(models.NotebookProgress.user_id==user.id,
                                                                       models.NotebookProgress.notebook_id==notebook_id))
            if progress is None:
                progress=models.NotebookProgress(user_id=user.id,notebook_id=notebook_id,
                    release_id=d["release_id"],relative_path=d["relative_path"],
                    total_questions=d["question_count"],latest_status="queued")
                db.add(progress)
            progress.force_scan=True;progress.requested_at=now
            progress.latest_status="queued"
            progress.latest_result_json=json.dumps({"message":"已加入检查队列；保存完成后等待评卷worker读取。"},ensure_ascii=False)
            db.commit()
        return RedirectResponse(f"/student/notebooks/{notebook_id}",status_code=303)

    @router.get("/student/notebooks/{notebook_id}",response_class=HTMLResponse)
    def student_notebook_detail(notebook_id:str,request:Request,user=Depends(current_user)):
        response=gate(user,("student","worker","teacher","admin"))
        if response:return response
        if not NOTEBOOK_ID.fullmatch(notebook_id):raise HTTPException(status_code=404)
        d=next((x for x in definitions() if x["notebook_id"]==notebook_id),None)
        if d is None:raise HTTPException(status_code=404)
        with session_factory() as db:
            progress=db.scalar(select(models.NotebookProgress).where(models.NotebookProgress.user_id==user.id,models.NotebookProgress.notebook_id==notebook_id))
            tasks=list(db.scalars(select(models.NotebookGradeTask).where(models.NotebookGradeTask.user_id==user.id,models.NotebookGradeTask.notebook_id==notebook_id).order_by(models.NotebookGradeTask.created_at.desc()).limit(20)))
        result=json.loads(progress.latest_result_json or "{}") if progress else {}
        d["open_url"]=d["open_url"].format(username=quote(user.username,safe=""))
        return render(request,"student_notebook_detail.html",user=user,notebook=d,progress=progress,result=result,tasks=tasks)

    def chosen_day(day):
        try:return date.fromisoformat(day) if day else datetime.now(LOCAL).date()
        except ValueError:raise HTTPException(status_code=400,detail="日期格式应为YYYY-MM-DD")

    @router.get("/teacher/daily-progress/",response_class=HTMLResponse)
    def teacher_daily_progress(request:Request,day:str="",user=Depends(current_user)):
        response=gate(user,("teacher","admin"))
        if response:return response
        chosen=chosen_day(day)
        with session_factory() as db:rows=daily_rows(db,chosen)
        summary={"students":len(rows),"active":sum(bool(r["saved_today"] or r["graded_today"]) for r in rows),
          "saved":sum(r["saved_today"] for r in rows),"graded":sum(r["graded_today"] for r in rows),
          "passed":sum(r["passed_today"] for r in rows),"pending":sum(r["pending_jobs"] for r in rows)}
        return render(request,"teacher_daily_progress.html",user=user,day=chosen.isoformat(),rows=rows,summary=summary)

    @router.get("/teacher/daily-progress/{student_id}",response_class=HTMLResponse)
    def teacher_daily_detail(student_id:int,request:Request,day:str="",user=Depends(current_user)):
        response=gate(user,("teacher","admin"))
        if response:return response
        chosen=chosen_day(day)
        with session_factory() as db:
            student=db.get(models.User,student_id)
            if student is None or student.role not in ("student","worker") or not student.active:raise HTTPException(status_code=404)
            rows=daily_rows(db,chosen);row=next(x for x in rows if x["id"]==student_id)
            tasks=list(db.scalars(select(models.NotebookGradeTask).where(models.NotebookGradeTask.user_id==student_id).order_by(models.NotebookGradeTask.created_at.desc()).limit(100)))
        return render(request,"teacher_daily_student.html",user=user,day=chosen.isoformat(),student=student,row=row,tasks=tasks)

    @router.get("/teacher/daily-progress/{student_id}/notebooks/{notebook_id}",response_class=HTMLResponse)
    def teacher_notebook_detail(student_id:int,notebook_id:str,request:Request,user=Depends(current_user)):
        response=gate(user,("teacher","admin"))
        if response:return response
        if not NOTEBOOK_ID.fullmatch(notebook_id):raise HTTPException(status_code=404)
        d=next((x for x in definitions() if x["notebook_id"]==notebook_id),None)
        if d is None:raise HTTPException(status_code=404)
        with session_factory() as db:
            student=db.get(models.User,student_id)
            if student is None or student.role not in ("student","worker") or not student.active:raise HTTPException(status_code=404)
            progress=db.scalar(select(models.NotebookProgress).where(models.NotebookProgress.user_id==student.id,models.NotebookProgress.notebook_id==notebook_id))
            tasks=list(db.scalars(select(models.NotebookGradeTask).where(models.NotebookGradeTask.user_id==student.id,models.NotebookGradeTask.notebook_id==notebook_id).order_by(models.NotebookGradeTask.created_at.desc()).limit(20)))
        result=json.loads(progress.latest_result_json or "{}") if progress else {}
        d["student_id"]=student.id;d["student_name"]=student.display_name or student.username
        return render(request,"teacher_notebook_detail.html",user=user,notebook=d,progress=progress,result=result,tasks=tasks)

    @router.get("/teacher/notebook-grades/{task_id}/snapshot")
    def teacher_notebook_snapshot(task_id:str,user=Depends(current_user)):
        response=gate(user,("teacher","admin"))
        if response:return response
        if not re.fullmatch(r"[0-9a-f]{32}",task_id or ""):raise HTTPException(status_code=404)
        with session_factory() as db:task=db.get(models.NotebookGradeTask,task_id)
        if task is None:raise HTTPException(status_code=404)
        root=os.environ.get("GRADING_SNAPSHOT_DIR","/srv/portal/grading_snapshots")
        path=resolve_snapshot(root,task.snapshot_path)
        if path is None:raise HTTPException(status_code=404)
        return FileResponse(path,media_type="application/x-ipynb+json",filename=f"{task.notebook_id}-{task.code_sha256[:12]}.ipynb",
                            content_disposition_type="attachment")

    @router.get("/teacher/daily-progress.csv")
    def teacher_daily_csv(request:Request,day:str="",user=Depends(current_user)):
        response=gate(user,("teacher","admin"))
        if response:return response
        chosen=chosen_day(day)
        with session_factory() as db:rows=daily_rows(db,chosen)
        out=io.StringIO(newline="");w=csv.writer(out)
        w.writerow(["日期北京时间","学生","账号","保存Notebook数","评卷数","通过数","未通过数","首次成绩","最近成绩","最高分","待评卷","最近活动UTC"])
        for r in rows:w.writerow([chosen.isoformat(),_safe_csv(r["name"]),_safe_csv(r["username"]),r["saved_today"],r["graded_today"],r["passed_today"],r["failed_today"],r["first_score"],r["latest_score"],r["best_score"],r["pending_jobs"],r["last_activity"].isoformat() if r["last_activity"] else ""])
        return StreamingResponse(iter(["\ufeff"+out.getvalue()]),media_type="text/csv; charset=utf-8",
          headers={"Content-Disposition":f"attachment; filename=daily-progress-{chosen.isoformat()}.csv"})

    return router

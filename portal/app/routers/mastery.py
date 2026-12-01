"""Account-scoped mastery views; estimates never infer skill from clicks or legacy username rows."""
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy import select

from .. import models
from ..services import knowledge_registry, mastery


def create_router(current_user, render, session_factory, registry_path: str | Path):
    router = APIRouter()
    registry_path = Path(registry_path)

    def compute(db, user_id):
        reg = knowledge_registry.load_registry(registry_path)
        questions = list(db.scalars(select(models.Question)))
        actions = list(db.scalars(select(models.PracticeAction).where(
            models.PracticeAction.user_id == user_id).order_by(models.PracticeAction.created_at,
                                                                models.PracticeAction.id)))
        reviews = list(db.scalars(select(models.ReviewState).where(
            models.ReviewState.user_id == user_id)))
        notebook_tasks = list(db.scalars(select(models.NotebookGradeTask).where(
            models.NotebookGradeTask.user_id == user_id).order_by(models.NotebookGradeTask.created_at)))
        return mastery.summarize_student(reg, questions, actions, reviews, datetime.now(timezone.utc),
                                         notebook_tasks)

    def role_gate(user, roles):
        if user is None:
            return RedirectResponse("/?next=/student/mastery/", status_code=303)
        if user.role not in roles:
            raise HTTPException(status_code=403)
        return None

    @router.get("/student/mastery/", response_class=HTMLResponse)
    def student_mastery(request: Request, user=Depends(current_user)):
        redirect = role_gate(user, ("student", "worker", "teacher", "admin"))
        if redirect:
            return redirect
        with session_factory() as db:
            data = compute(db, user.id)
        return render(request, "student_mastery.html", user=user, data=data)

    @router.get("/teacher/mastery/", response_class=HTMLResponse)
    def teacher_mastery(request: Request, user=Depends(current_user)):
        redirect = role_gate(user, ("teacher", "admin"))
        if redirect:
            return redirect
        with session_factory() as db:
            students = list(db.scalars(select(models.User).where(
                models.User.active.is_(True), models.User.role.in_(("student", "worker"))).order_by(
                    models.User.display_name, models.User.username)))
            rows = []
            point_scores = {}
            for student in students:
                data = compute(db, student.id)
                modules = [{"name": m["name"], "score": m["average"],
                            "evidence": m["evidence_points"], "total": m["total_points"]}
                           for m in data["modules"]]
                rows.append({"id": student.id, "name": student.display_name or student.username,
                             "modules": modules, "evidence_points": data["evidence_points"],
                             "total_points": len(data["points"]),
                             "independent_questions": data["independent_questions"],
                             "assisted_attempts": data["assisted_attempts"],
                             "pending_reviews": data["pending_reviews"]})
                for point in data["points"]:
                    if point["score"] is not None:
                        point_scores.setdefault(point["id"], []).append(point["score"])
            weak = []
            for entry in knowledge_registry.load_registry(registry_path)["entries"]:
                scores = point_scores.get(entry["id"], [])
                if scores:
                    weak.append({"id": entry["id"], "name": entry["name"],
                                 "module": entry["module"],
                                 "average": round(sum(scores) / len(scores), 1),
                                 "students": len(scores)})
            weak.sort(key=lambda x: (x["average"], x["module"], x["name"]))
            today_start = datetime.now(ZoneInfo("Asia/Shanghai")).replace(
                hour=0, minute=0, second=0, microsecond=0).astimezone(timezone.utc)
            summary = {"students": len(students),
                       "today_active": len({a.user_id for a in db.scalars(select(models.PracticeAction).where(
                           models.PracticeAction.created_at >= today_start))}),
                       "independent_questions": sum(r["independent_questions"] for r in rows),
                       "assisted_attempts": sum(r["assisted_attempts"] for r in rows),
                       "pending_reviews": sum(r["pending_reviews"] for r in rows),
                       "evidence_points": sum(r["evidence_points"] for r in rows),
                       "total_points": sum(r["total_points"] for r in rows)}
        modules = sorted({m["name"] for row in rows for m in row["modules"]})
        return render(request, "teacher_mastery.html", user=user, rows=rows, modules=modules,
                      weak=weak[:10], summary=summary)

    @router.get("/teacher/mastery/{student_id}", response_class=HTMLResponse)
    def teacher_mastery_detail(student_id: int, request: Request, user=Depends(current_user)):
        redirect = role_gate(user, ("teacher", "admin"))
        if redirect:
            return redirect
        with session_factory() as db:
            student = db.get(models.User, student_id)
            if student is None or student.role not in ("student", "worker") or not student.active:
                raise HTTPException(status_code=404)
            data = compute(db, student.id)
            recent = list(db.scalars(select(models.PracticeAction).where(
                models.PracticeAction.user_id == student.id).order_by(
                    models.PracticeAction.created_at.desc(), models.PracticeAction.id.desc()).limit(30)))
        return render(request, "teacher_mastery_detail.html", user=user, student=student,
                      data=data, recent=recent)

    return router

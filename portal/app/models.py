from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from .db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(32), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(64), default="")
    password_hash: Mapped[str] = mapped_column(String(128))
    role: Mapped[str] = mapped_column(String(16), default="student")  # student / worker / teacher / admin
    active: Mapped[bool] = mapped_column(Boolean, default=True)
    gpu_allowed: Mapped[bool] = mapped_column(Boolean, default=False)
    must_change_password: Mapped[bool] = mapped_column(Boolean, default=True)
    # Rotated on password change/reset and on role or active-state changes: existing session
    # cookies carry the old value and stop working immediately.
    session_nonce: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    actor: Mapped[str] = mapped_column(String(32), default="")
    action: Mapped[str] = mapped_column(String(64))
    target: Mapped[str] = mapped_column(String(64), default="")
    detail: Mapped[str] = mapped_column(Text, default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class Question(Base):
    """165 题在线专项练习的题目 (内容来自 curriculum/question_bank/bank.json)."""
    __tablename__ = "questions"

    qid: Mapped[str] = mapped_column(String(16), primary_key=True)
    day: Mapped[int] = mapped_column(Integer, index=True)
    topic: Mapped[str] = mapped_column(String(64), index=True)
    kind: Mapped[str] = mapped_column(String(16))            # output / blank
    level: Mapped[str] = mapped_column(String(16), default="基础")
    code: Mapped[str] = mapped_column(Text)
    answer: Mapped[str] = mapped_column(Text)
    expected: Mapped[str] = mapped_column(Text, default="")
    accepted: Mapped[str] = mapped_column(Text, default="[]")  # JSON 列表
    why: Mapped[str] = mapped_column(Text, default="")
    bank_hash: Mapped[str] = mapped_column(String(64), default="")
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class LearningAssignment(Base):
    """Teacher-assigned course. Completion is explicitly verified, not inferred from clicks."""
    __tablename__ = "learning_assignments_v04"
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    release_id: Mapped[str] = mapped_column(String(64), primary_key=True)
    assigned_by: Mapped[str] = mapped_column(String(32), default="")
    completed: Mapped[bool] = mapped_column(Boolean, default=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PracticeAction(Base):
    """New user-ID-bound hint, answer-reveal and graded submission events.

    Legacy username-only attempts are not retroactively classified as independent.
    """
    __tablename__ = "practice_actions_v04"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, index=True)
    qid: Mapped[str] = mapped_column(String(16), index=True)
    action: Mapped[str] = mapped_column(String(24))
    correct: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    independent: Mapped[bool | None] = mapped_column(Boolean, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ReviewState(Base):
    """New spaced-review schedule; old attempts remain historical, not assumed mastered."""
    __tablename__ = "review_states_v04"
    user_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    qid: Mapped[str] = mapped_column(String(16), primary_key=True)
    state: Mapped[str] = mapped_column(String(24), default="new")
    streak: Mapped[int] = mapped_column(Integer, default=0)
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class HomeworkAssignment(Base):
    """Per-student homework or explicitly non-secure timed practice exam."""
    __tablename__ = "homework_assignments_v04"
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    created_by: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    title: Mapped[str] = mapped_column(String(160))
    description: Mapped[str] = mapped_column(Text, default="")
    release_ids: Mapped[str] = mapped_column(Text, default="[]")
    resource_snapshot: Mapped[str] = mapped_column(Text, default="[]")
    mode: Mapped[str] = mapped_column(String(20), default="homework")  # homework / practice_exam
    version: Mapped[str] = mapped_column(String(32), default="v1")
    duration_minutes: Mapped[int] = mapped_column(Integer, default=0)
    due_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class ExamSession(Base):
    __tablename__ = "exam_sessions_v04"
    assignment_id: Mapped[str] = mapped_column(ForeignKey("homework_assignments_v04.id"), primary_key=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), primary_key=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    deadline_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    status: Mapped[str] = mapped_column(String(20), default="running")


class AssignmentSubmission(Base):
    __tablename__ = "assignment_submissions_v04"
    __table_args__ = (UniqueConstraint("assignment_id", "student_id", "version_no", name="uq_submission_version"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    assignment_id: Mapped[str] = mapped_column(ForeignKey("homework_assignments_v04.id"), index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    version_no: Mapped[int] = mapped_column(Integer)
    snapshot_path: Mapped[str] = mapped_column(String(255))
    metadata_json: Mapped[str] = mapped_column(Text, default="[]")
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class AssignmentGrade(Base):
    __tablename__ = "assignment_grades_v04"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    submission_id: Mapped[str] = mapped_column(ForeignKey("assignment_submissions_v04.id"), index=True)
    graded_by: Mapped[int] = mapped_column(ForeignKey("users.id"))
    score: Mapped[float] = mapped_column(Float)
    comments: Mapped[str] = mapped_column(Text, default="")
    graded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)


class NotebookProgress(Base):
    """Latest file/evaluation state for a single released student notebook."""
    __tablename__ = "notebook_progress_v05"
    __table_args__ = (UniqueConstraint("user_id", "notebook_id", name="uq_nb_progress_user_notebook"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    notebook_id: Mapped[str] = mapped_column(String(96), index=True)
    release_id: Mapped[str] = mapped_column(String(64))
    relative_path: Mapped[str] = mapped_column(String(255))
    file_exists: Mapped[bool] = mapped_column(Boolean, default=False)
    file_size: Mapped[int] = mapped_column(Integer, default=0)
    file_mtime: Mapped[float] = mapped_column(Float, default=0.0)
    file_sha256: Mapped[str] = mapped_column(String(64), default="")
    code_sha256: Mapped[str] = mapped_column(String(64), default="")
    scanned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    saved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    latest_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_score: Mapped[float | None] = mapped_column(Float, nullable=True)
    filled_questions: Mapped[int] = mapped_column(Integer, default=0)
    total_questions: Mapped[int] = mapped_column(Integer, default=0)
    latest_status: Mapped[str] = mapped_column(String(32), default="not_started")
    latest_result_json: Mapped[str] = mapped_column(Text, default="{}")
    force_scan: Mapped[bool] = mapped_column(Boolean, default=False)
    requested_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class NotebookGradeTask(Base):
    """Deduplicated immutable notebook evaluation jobs; worker performs only registered checks."""
    __tablename__ = "notebook_grade_tasks_v05"
    __table_args__ = (UniqueConstraint("user_id", "notebook_id", "release_version", "rubric_version",
                                       "code_sha256", name="uq_nb_grade_content_version"),)
    id: Mapped[str] = mapped_column(String(32), primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    notebook_id: Mapped[str] = mapped_column(String(96), index=True)
    release_id: Mapped[str] = mapped_column(String(64))
    release_version: Mapped[str] = mapped_column(String(32))
    rubric_version: Mapped[int] = mapped_column(Integer)
    relative_path: Mapped[str] = mapped_column(String(255))
    template_sha256: Mapped[str] = mapped_column(String(64))
    file_sha256: Mapped[str] = mapped_column(String(64))
    code_sha256: Mapped[str] = mapped_column(String(64), index=True)
    snapshot_path: Mapped[str] = mapped_column(String(255))
    status: Mapped[str] = mapped_column(String(24), default="queued", index=True)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)
    max_score: Mapped[float] = mapped_column(Float, default=0.0)
    result_json: Mapped[str] = mapped_column(Text, default="{}")
    error_code: Mapped[str] = mapped_column(String(48), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class PracticeAttempt(Base):
    """学生每次提交的判分记录; 错题本由此计算."""
    __tablename__ = "practice_attempts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    username: Mapped[str] = mapped_column(String(32), index=True)
    qid: Mapped[str] = mapped_column(String(16), index=True)
    given: Mapped[str] = mapped_column(Text, default="")
    correct: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

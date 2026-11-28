"""Local-time helpers. Stored timestamps are always UTC; only display and teacher input are local."""
import os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

# The platform stores UTC everywhere (PostgreSQL, snapshots, Hub). Teachers and students in the
# competition class work in Beijing time, so the UI converts explicitly instead of trusting the
# container's TZ setting.
LOCAL_TZ = ZoneInfo(os.environ.get("TEACHING_TIMEZONE", "Asia/Shanghai"))


def to_local(dt):
    """UTC-aware datetime -> 'YYYY-MM-DD HH:MM' in the teaching timezone."""
    if dt is None:
        return ""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(LOCAL_TZ).strftime("%Y-%m-%d %H:%M")


def to_local_epoch(seconds):
    """Unix seconds (Hub resource snapshot timestamps) -> teaching-timezone text."""
    try:
        return datetime.fromtimestamp(float(seconds), timezone.utc).astimezone(LOCAL_TZ).strftime("%Y-%m-%d %H:%M")
    except (TypeError, ValueError, OSError):
        return ""


def from_local(value):
    """'YYYY-MM-DDTHH:MM' (or with space) in the teaching timezone -> UTC-aware datetime."""
    value = (value or "").strip()
    if not value:
        return None
    text = value.replace("T", " ")
    for fmt in ("%Y-%m-%d %H:%M:%S", "%Y-%m-%d %H:%M"):
        try:
            naive = datetime.strptime(text, fmt)
        except ValueError:
            continue
        return naive.replace(tzinfo=LOCAL_TZ).astimezone(timezone.utc)
    raise ValueError("截止时间格式应为 2026-06-01 21:00")

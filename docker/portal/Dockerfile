FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /srv/portal
COPY portal/requirements.txt .
RUN pip install -r requirements.txt
COPY portal/app ./app
RUN useradd -m -u 10001 portal && mkdir -p /srv/portal/course_materials /srv/portal/assignment_files /srv/portal/grading_snapshots && chown 10001:10001 /srv/portal/course_materials /srv/portal/assignment_files /srv/portal/grading_snapshots
USER 10001
EXPOSE 8000
# Port 8000 is not published; only nginx on the internal network reaches it, so trusting its X-Forwarded-For is safe.
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--proxy-headers", "--forwarded-allow-ips", "*"]

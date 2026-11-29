FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 PYTHONPATH=/srv
WORKDIR /srv
COPY docker/notebook-grader/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt
COPY portal/app /srv/portal/app
COPY workers/notebook_grader /srv/notebook_grader
RUN useradd -m -u 10001 grader && mkdir -p /srv/grader/snapshots && chown 10001:10001 /srv/grader/snapshots
USER 10001:1000
CMD ["python", "-m", "notebook_grader.worker"]

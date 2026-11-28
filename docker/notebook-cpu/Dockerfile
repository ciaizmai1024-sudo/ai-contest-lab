# CPU student notebook image (Phase 1 base). Python packages are pinned; torch/CPU is added in Phase 2.
FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/jovyan SHELL=/bin/bash LANG=C.UTF-8 MPLBACKEND=Agg
RUN apt-get update && apt-get install -y --no-install-recommends fonts-wqy-zenhei tini \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -u 1000 -s /bin/bash jovyan
COPY docker/notebook-cpu/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt
USER 1000
WORKDIR /home/jovyan/work
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["jupyterhub-singleuser"]

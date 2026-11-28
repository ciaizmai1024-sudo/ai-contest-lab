# GPU student notebook image: CPU image contents + PyTorch CUDA 13.0 build.
# Requires NVIDIA Container Toolkit on the host (docker run --gpus all).
FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 \
    HOME=/home/jovyan SHELL=/bin/bash LANG=C.UTF-8 MPLBACKEND=Agg \
    NVIDIA_VISIBLE_DEVICES=all NVIDIA_DRIVER_CAPABILITIES=compute,utility
RUN apt-get update && apt-get install -y --no-install-recommends fonts-wqy-zenhei tini \
 && rm -rf /var/lib/apt/lists/* \
 && useradd -m -u 1000 -s /bin/bash jovyan
COPY docker/notebook-gpu/requirements-torch.txt /tmp/requirements-torch.txt
RUN pip install -r /tmp/requirements-torch.txt && rm /tmp/requirements-torch.txt
COPY docker/notebook-cpu/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt
USER 1000
WORKDIR /home/jovyan/work
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["jupyterhub-singleuser"]

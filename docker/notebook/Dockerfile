# Unified student notebook image (CPU and GPU use the same image; GPU is granted at spawn time).
# Base layer: docker/notebook-gpu/Dockerfile built as ai-contest-notebook-base:cu130
# (Python 3.11, PyTorch 2.14.1+cu130, torchvision 0.29.1+cu130, JupyterHub 6.2.0, JupyterLab 4.6.6, ...).
ARG BASE_IMAGE=ai-contest-notebook-base:cu130
FROM ${BASE_IMAGE}
USER root
ENV NLTK_DATA=/usr/local/share/nltk_data
COPY docker/notebook/requirements-extra.txt /tmp/requirements-extra.txt
RUN pip install -r /tmp/requirements-extra.txt && rm /tmp/requirements-extra.txt
COPY docker/notebook/nltk_download.py /tmp/nltk_download.py
RUN python /tmp/nltk_download.py && rm /tmp/nltk_download.py && chmod -R a+rX /usr/local/share/nltk_data
# Default interface language: Simplified Chinese (students can still change it in Settings > Language).
COPY docker/notebook/config/overrides.json /usr/local/share/jupyter/lab/settings/overrides.json
RUN chmod -R a+rX /usr/local/share/jupyter
ENV LANG=zh_CN.UTF-8 LANGUAGE=zh_CN:zh LC_ALL=C.UTF-8
USER 1000
WORKDIR /home/jovyan/work
ENTRYPOINT ["/usr/bin/tini", "--"]
CMD ["jupyterhub-singleuser"]

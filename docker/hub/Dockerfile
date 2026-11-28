# JupyterHub hub image: hub + DockerSpawner + portal authenticator.
# configurable-http-proxy requires Node.js.
FROM node:20-bookworm-slim AS nodeprox
RUN npm install -g configurable-http-proxy@5.0.0 --omit=dev && npm cache clean --force

FROM python:3.11-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
COPY --from=nodeprox /usr/local/bin/node /usr/local/bin/node
COPY --from=nodeprox /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -s /usr/local/lib/node_modules/configurable-http-proxy/bin/configurable-http-proxy /usr/local/bin/configurable-http-proxy
COPY docker/hub/requirements.txt /tmp/requirements.txt
RUN pip install -r /tmp/requirements.txt && rm /tmp/requirements.txt
WORKDIR /srv/hub
COPY hub/authenticator/gateway_auth.py /srv/hub/gateway_auth.py
COPY hub/jupyterhub_config.py /srv/hub/jupyterhub_config.py
COPY hub/services /srv/hub/services
COPY shared /srv/hub/shared
COPY curriculum/welcome /srv/hub/welcome
COPY curriculum/releases /srv/hub/releases
ENV PYTHONPATH=/srv/hub:/srv/hub/shared
EXPOSE 8000
CMD ["jupyterhub", "-f", "/srv/hub/jupyterhub_config.py"]

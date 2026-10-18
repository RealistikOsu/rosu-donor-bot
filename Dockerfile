FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1

RUN apt-get update && \
    apt-get install -y --no-install-recommends default-mysql-client && \
    rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install -U pip setuptools && \
    pip install -r requirements.txt

COPY --chmod=755 scripts /scripts

COPY . /srv/root
WORKDIR /srv/root

EXPOSE 80

ENTRYPOINT ["/scripts/run-bot.sh"]

# syntax=docker/dockerfile:1

# Shared base: install dependencies only (no project code yet), so this
# layer is cached across both the dev and prod targets below.
FROM python:3.13-slim AS base

ENV PYTHONUNBUFFERED=1 \
    UV_PROJECT_ENVIRONMENT=/opt/venv

RUN pip install --no-cache-dir uv

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project

ENV PATH="/opt/venv/bin:$PATH"


# ---- dev: local development target, selected by the root docker-compose.yml ----
FROM base AS dev

COPY . .
RUN uv sync --frozen

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]


# ---- prod: default target (no --target needed), runs gunicorn ----
FROM base AS prod

COPY . .
RUN uv sync --frozen

ENV DJANGO_SETTINGS_MODULE=config.settings.prod

# collectstatic imports config.settings.prod, which refuses to load (by
# design, see prod.py) without a real secret key, allowed hosts, and
# database password. The placeholders below are set for this one command
# only, so they never end up in the image's runtime environment: a
# deployment that forgets to set them fails at startup instead of silently
# running with a known value.
RUN DJANGO_SECRET_KEY=build-time-placeholder \
    DJANGO_ALLOWED_HOSTS=localhost \
    POSTGRES_PASSWORD=build-time-placeholder \
    python manage.py collectstatic --noinput

# Run as an unprivileged user. /app/media is created (and owned by that
# user) here so the named volume docker-compose.prod.yml mounts over it
# inherits writable ownership on first use.
RUN useradd --system --uid 1001 --no-create-home homeroom \
    && mkdir -p /app/media \
    && chown -R homeroom /app/media
USER homeroom

# gunicorn reads its worker count from WEB_CONCURRENCY; override it per
# deployment (roughly 2 x CPU cores + 1).
ENV WEB_CONCURRENCY=3

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "-"]

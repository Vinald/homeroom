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

# Build-time-only placeholder settings. collectstatic imports
# config.settings.prod, which fails loudly (by design, see prod.py) if
# DEBUG=False and either DJANGO_SECRET_KEY is left at its dev default or
# DJANGO_ALLOWED_HOSTS is empty. These values exist only to get past that
# check during the image build; every real deployment supplies its own
# DJANGO_SECRET_KEY / DJANGO_ALLOWED_HOSTS at runtime (env file or `docker
# run -e`), which overrides these build-time ENV defaults.
ENV DJANGO_SECRET_KEY=build-time-placeholder-not-for-production \
    DJANGO_ALLOWED_HOSTS=localhost \
    DJANGO_SETTINGS_MODULE=config.settings.prod

RUN python manage.py collectstatic --noinput

EXPOSE 8000

CMD ["gunicorn", "config.wsgi:application", "--bind", "0.0.0.0:8000"]

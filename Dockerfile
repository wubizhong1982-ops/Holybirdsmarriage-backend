# Dockerfile.render - 专门用于Render部署
FROM ghcr.io/astral-sh/uv:python3.13-bookworm-slim AS python-build-stage

ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy UV_PYTHON_DOWNLOADS=0

ARG APP_HOME=/app
WORKDIR ${APP_HOME}

# Install apt packages
RUN apt-get update && apt-get install --no-install-recommends -y \
  build-essential \
  libpq-dev \
  && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-install-project --no-dev

COPY . ${APP_HOME}

RUN --mount=type=cache,target=/root/.cache/uv \
    --mount=type=bind,source=uv.lock,target=uv.lock \
    --mount=type=bind,source=pyproject.toml,target=pyproject.toml \
    uv sync --locked --no-dev

# Production stage
FROM python:3.13-slim-bookworm AS python-run-stage

ARG APP_HOME=/app
WORKDIR ${APP_HOME}

RUN addgroup --system django && adduser --system --ingroup django django

# Install system dependencies
RUN apt-get update && apt-get install --no-install-recommends -y \
  libpq-dev \
  gettext \
  && apt-get purge -y --auto-remove -o APT::AutoRemove::RecommendsImportant=false \
  && rm -rf /var/lib/apt/lists/*

# Copy application
COPY --from=python-build-stage --chown=django:django ${APP_HOME} ${APP_HOME}

# Create media directory
RUN mkdir -p ${APP_HOME}/holy_marriage_backend/media
RUN chown django:django ${APP_HOME}

# Make start script executable
RUN chmod +x ${APP_HOME}/start.sh

# Set PATH
ENV PATH="/app/.venv/bin:$PATH"

USER django

# Compile messages
RUN DATABASE_URL="" \
  DJANGO_SETTINGS_MODULE="config.settings.test" \
  python manage.py compilemessages

# Expose port (Render uses PORT environment variable)
EXPOSE $PORT

# Start command
CMD python manage.py collectstatic --noinput && \
    (python manage.py migrate --fake-initial || python manage.py migrate --fake || true) && \
    gunicorn config.wsgi --bind 0.0.0.0:$PORT --chdir=/app

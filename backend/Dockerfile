FROM python:3.12-slim

# uv pinned so a rebuild resolves the same way (deploy-5.0)
COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /uvx /bin/

WORKDIR /app

# Dependencies first, to reuse the Docker cache when only the code changes
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-install-project --no-dev

COPY . .

# The venv's tools (uvicorn, alembic, python) without `uv run`, which would sync the dev group at start-up
ENV PATH="/app/.venv/bin:$PATH"

# One process: the assistant's SSE streams and the in-memory rate limits live in it. Behind Caddy, FORWARDED_ALLOW_IPS
# (set in docker-compose.prod.yml) lets X-Forwarded-For give the real client IP
CMD ["sh", "-c", "uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers"]

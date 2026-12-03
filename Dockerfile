# ---------- Étape 1 : construction ----------
FROM python:3.12-slim AS construction

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy

WORKDIR /app

COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project

COPY README.md ./
COPY src ./src
RUN uv sync --locked --no-dev


# ---------- Étape 2 : exécution ----------
FROM python:3.12-slim

RUN useradd --create-home docflow \
    && mkdir /donnees \
    && chown docflow:docflow /donnees

WORKDIR /app
COPY --from=construction --chown=docflow:docflow /app /app

ENV PATH="/app/.venv/bin:$PATH" \
    DOCFLOW_BASE=/donnees/docflow.db

USER docflow

ENTRYPOINT ["docflow"]
CMD ["--help"]
# Stage 1: Fast dependency installation using uv
FROM astral-sh/uv:python3.11-bookworm-slim AS builder

WORKDIR /app

ENV UV_COMPILE_BYTECODE=1

# Copy dependency definitions
COPY pyproject.toml .

# Create virtual environment and install dependencies
RUN uv venv /app/.venv && uv pip install -r pyproject.toml

# Stage 2: Minimal runtime image
FROM python:3.11-slim-bookworm

WORKDIR /app

# Copy virtual environment from builder stage
COPY --from=builder /app/.venv /app/.venv

# Set PATH to prioritize virtual environment binaries
ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONUNBUFFERED=1

# Copy application code
COPY . .

EXPOSE 8003

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]

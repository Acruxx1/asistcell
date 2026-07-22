# Use Python 3.11 slim image
FROM python:3.11-slim-bookworm

# Copy UV binary from official Astral GitHub Container Registry image
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

WORKDIR /app

# Enable bytecode compilation for performance
ENV UV_COMPILE_BYTECODE=1
ENV PYTHONUNBUFFERED=1

# Copy dependency definition
COPY pyproject.toml .

# Install dependencies into virtualenv using uv
RUN uv venv /app/.venv && uv pip install -r pyproject.toml

# Set PATH to prioritize virtual environment binaries
ENV PATH="/app/.venv/bin:$PATH"

# Copy source code
COPY . .

EXPOSE 8003

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8003"]

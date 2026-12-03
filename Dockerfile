# ===== Stage 1: Install dependencies =====
FROM python:3.12-slim AS builder

# Install system dependencies required for asyncpg and other libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install the application and its dependencies from pyproject.toml
COPY pyproject.toml README.md LICENSE ./
COPY main.py config.py ./
COPY apps ./apps
COPY services ./services
COPY infrastructure ./infrastructure
COPY tools ./tools

# Install Python dependencies into a separate directory
RUN pip install --upgrade pip \
    && pip install --prefix=/install .

# ===== Stage 2: Runtime image =====
FROM python:3.12-slim

# Install only runtime dependencies for PostgreSQL
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Copy installed Python packages from the builder stage
COPY --from=builder /install /usr/local

# Copy the entire application source code
COPY . .

# Set environment variables in the runtime container
ENV PYTHONUNBUFFERED=1

# Expose the port for uvicorn
EXPOSE 13000

# Run the application with uvicorn
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "13000"]

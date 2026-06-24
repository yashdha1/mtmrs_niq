FROM python:3.13-alpine

WORKDIR /app
ENV PYTHONPATH=/app

# Install uv
RUN pip install --no-cache-dir uv

# Copy dependency files first (better caching)
COPY pyproject.toml uv.lock ./

RUN uv sync --frozen

# Copy entire source directory
COPY src ./src

# Make entrypoint executable
RUN chmod +x src/entrypoint.sh

ENTRYPOINT ["./src/entrypoint.sh"]
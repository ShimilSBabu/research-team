# 1. Base image
FROM python:3.14-slim

# 2. Working directory
WORKDIR /app

# 3. Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# 4. Copy the dependency file
COPY pyproject.toml uv.lock ./

# 5. Install dependencies
RUN uv sync --frozen --no-dev --no-install-project

# 6. Copy application
COPY . .

# 7. Document application port
EXPOSE 8080

# 8. Start the application
CMD ["uv", "run", "--no-sync", "python", "main.py"]
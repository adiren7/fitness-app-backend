# Backend Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install poetry

# Copy dependency files
COPY pyproject.toml poetry.lock* ./

# Configure Poetry to not create virtual env in container
RUN poetry config virtualenvs.create false

# Install dependencies (no dev deps)
RUN poetry install --only main --no-interaction --no-ansi

# Copy application code
COPY . .

# Create directories for data and reports
RUN mkdir -p /app/data /app/reports

# Expose port
EXPOSE 9999

# Run the application
CMD ["uvicorn", "src.api.app:app", "--host", "0.0.0.0", "--port", "9999"]

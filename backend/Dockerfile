# Start from an official Python image that matches your local version.
# "-slim" = a trimmed-down Linux with Python, far smaller than the full image.
FROM python:3.14-slim

# Inside the container, do everything under /app.
WORKDIR /app

# --- Layer caching trick ---
# Copy ONLY requirements first, install, THEN copy code.
# Docker caches each step; as long as requirements.txt doesn't change,
# it reuses the installed-packages layer and skips the slow pip install
# on every code edit.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Now copy the actual application code.
COPY ./src ./src

# Document that the app listens on 8000 (informational).
EXPOSE 8000

# How to start the app when the container runs.
# --host 0.0.0.0 is MANDATORY inside a container (see Wrinkle #3).
CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]

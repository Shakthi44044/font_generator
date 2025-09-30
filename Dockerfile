# Simple Dockerfile for running the web frontend and pipeline
FROM python:3.12-slim

# Install system deps for potrace and fontforge (deb-based)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    wget \
    ca-certificates \
    build-essential \
    pkg-config \
    fontforge \
    potrace \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY . /app
RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 5000
CMD ["python", "app.py"]

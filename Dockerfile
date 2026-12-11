# =================================================================
# Dockerfile: Unified Production Build
# AI-BASED DIGITAL ARREST AND VOICE SCAM DETECTION
# Serves React Frontend SPA + FastAPI Backend on a Single Port
# Compatible with Hugging Face Spaces (Docker, port 7860) & Render
# =================================================================

# Stage 1: Build React Frontend
FROM node:20-slim AS frontend-builder
WORKDIR /app/frontend

COPY frontend/package*.json ./
RUN npm ci

COPY frontend/ ./
RUN npm run build

# Stage 2: Python Backend Runtime
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PORT=7860 \
    WHISPER_MODEL_SIZE=base \
    HF_HOME=/app/.cache/huggingface

# Install system dependencies including FFmpeg
RUN apt-get update && apt-get install -y --no-install-recommends \
    ffmpeg \
    curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Install CPU-only PyTorch first to avoid ~2 GB CUDA bloat, then app dependencies
COPY requirements.txt ./
RUN pip install --no-cache-dir torch --index-url https://download.pytorch.org/whl/cpu \
    && pip install --no-cache-dir -r requirements.txt

# Pre-download Faster-Whisper base model into /app/.cache/huggingface
RUN mkdir -p /app/.cache/huggingface \
    && python -c "from faster_whisper import WhisperModel; WhisperModel('base', device='cpu', compute_type='int8')"

# Copy application code, trained ML models, and sample audio
COPY backend/ ./backend/
COPY ml/ ./ml/
COPY models/ ./models/
COPY data/sample_audio/ ./data/sample_audio/

# Copy built frontend assets from Stage 1 into frontend/dist
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Ensure SQLite dir and Hugging Face cache are writable by non-root HF Spaces user (uid 1000)
RUN mkdir -p /app/backend/data && chmod -R 777 /app/backend/data /app/.cache

# Expose Hugging Face Spaces default port
EXPOSE 7860

# Start unified FastAPI server
CMD ["sh", "-c", "uvicorn backend.app.main:app --host 0.0.0.0 --port ${PORT:-7860}"]

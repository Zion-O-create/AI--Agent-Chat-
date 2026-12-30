FROM python:3.12-slim

WORKDIR /app

# Install system dependencies (curl for downloading Piper voice, portaudio for audio libs)
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    libportaudio2 \
    libsndfile1 \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Copy dependency files and install packages
COPY pyproject.toml uv.lock* ./
RUN uv sync --no-dev --no-install-project

# Download the offline Piper neural voice model once at build time
RUN mkdir -p voices && \
    curl -fsSL -o voices/en_US-lessac-medium.onnx \
      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx && \
    curl -fsSL -o voices/en_US-lessac-medium.onnx.json \
      https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/lessac/medium/en_US-lessac-medium.onnx.json

# Copy application code
COPY app.py .

EXPOSE 8501

ENV STREAMLIT_SERVER_HEADLESS=true \
    STREAMLIT_SERVER_ADDRESS=0.0.0.0 \
    STREAMLIT_SERVER_PORT=8501

CMD ["uv", "run", "--no-sync", "streamlit", "run", "app.py"]
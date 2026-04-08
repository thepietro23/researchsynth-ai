# ResearchSynth AI — Backend Dockerfile
# Builds the FastAPI backend with all Python dependencies

FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install system dependencies needed by sentence-transformers and chromadb
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy and install Python dependencies first (layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy backend source
COPY backend/ ./backend/

# Create ChromaDB data directory
RUN mkdir -p ./backend/data/chromadb

# Set environment (GROQ_API_KEY must be passed at runtime)
ENV PYTHONPATH=/app/backend
ENV CHROMA_PERSIST_DIR=/app/backend/data/chromadb

# Expose API port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=20s --retries=3 \
  CMD curl -f http://localhost:8000/health || exit 1

# Run the FastAPI server
CMD ["uvicorn", "backend.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

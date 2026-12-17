FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1

WORKDIR /app

# System libraries required by Pillow/TensorFlow
RUN apt-get update \
    && apt-get install -y --no-install-recommends libgl1 libglib2.0-0 curl \
    && rm -rf /var/lib/apt/lists/*

COPY backend/requirements.txt ./requirements.txt
RUN pip install -r requirements.txt

COPY backend/app ./app
COPY ml/outputs/export ./artifacts

RUN mkdir -p /app/runtime/uploads

ENV MODEL_PATH=/app/artifacts/model.keras \
    CLASS_NAMES_PATH=/app/artifacts/class_names.json \
    DATABASE_URL=sqlite:////app/runtime/smart_agri.db \
    UPLOAD_DIR=/app/runtime/uploads \
    CORS_ORIGINS=http://localhost:3000,http://localhost:5173

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -fsS http://localhost:8000/api/health || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

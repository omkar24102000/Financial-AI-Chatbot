
FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONPATH=/app

WORKDIR /app

COPY requirements.txt /app/requirements.txt

RUN python -m pip install --upgrade pip \
    && pip install -r /app/requirements.txt

COPY src /app/src

RUN mkdir -p /app/data/database \
    /app/data/uploads \
    /app/data/secrets \
    /app/.cache/huggingface

EXPOSE 8000 8501

#CMD ["sh", "-c", "uvicorn src.api:app --host 0.0.0.0 --port 8000 & streamlit run src/main.py --server.address 0.0.0.0 --server.port 8501"]

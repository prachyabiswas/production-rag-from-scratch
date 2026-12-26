FROM python:3.12-slim
WORKDIR /app
COPY requirements-api.txt .
RUN pip install --no-cache-dir -r requirements-api.txt
COPY legalrag ./legalrag
COPY data/injection.onnx data/parents.json data/lineage.json ./data/
COPY models ./models
ENV EMBED_DIR=/app/models/minilm RERANK_DIR=/app/models/reranker
RUN useradd --system --no-create-home app
USER app
EXPOSE 8000
HEALTHCHECK --interval=15s --start-period=60s CMD python -c \
  "import urllib.request as u; u.urlopen('http://localhost:8000/health')"
CMD ["uvicorn", "legalrag.api:app", "--host", "0.0.0.0", "--port", "8000"]

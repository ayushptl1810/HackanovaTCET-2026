FROM node:22-slim AS web
WORKDIR /web
COPY frontend/package*.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim
# Chromium is used by the help-centre lookup and live scheme verification.
RUN apt-get update && apt-get install -y --no-install-recommends chromium chromium-driver && rm -rf /var/lib/apt/lists/*
WORKDIR /app/backend
COPY backend/requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY backend/ ./
COPY --from=web /web/dist /app/frontend/dist
# Build the scheme database from the bundled dataset (no API key needed).
RUN python scraper/ingest_openny_dataset.py > /dev/null && python scraper/backfill_rules.py

ENV ENVIRONMENT=production DEBUG=false DIGILOCKER_DEMO=true SEMANTIC_EMBEDDER=tfidf \
    CHROMEDRIVER_PATH=/usr/bin/chromedriver
EXPOSE 8000
# One worker: call state and rate limits live in memory.
CMD ["sh", "-c", "uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --proxy-headers --forwarded-allow-ips='*'"]

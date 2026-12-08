# CodeLab — Render (және кез келген Docker хостинг) үшін БІР сервистік образ:
# FastAPI API + құрастырылған React сайты бір адрестен таратылады.
# Жергілікті әзірлеу үшін docker-compose.yml-ді қолданыңыз.

# --- 1-кезең: frontend-ті құрастыру ---
FROM node:22-slim AS frontend
WORKDIR /web
COPY virtual-lab/package.json virtual-lab/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY virtual-lab/ ./
# API сайтпен бір адресте, сондықтан салыстырмалы жол жеткілікті
ENV VITE_API_BASE_URL=/api/v1
RUN npm run build

# --- 2-кезең: backend + студент кодын тексеретін компиляторлар ---
FROM python:3.12-slim-bookworm
WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends \
        g++ \
        libpq-dev \
        default-jdk-headless \
        mono-mcs \
        nodejs \
    && rm -rf /var/lib/apt/lists/* \
    # Студент коды осы артықшылықсыз пайдаланушы атынан орындалады
    && useradd --system --no-create-home --shell /usr/sbin/nologin coderunner

COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/ ./
COPY --from=frontend /web/dist /app/frontend

ENV FRONTEND_DIST_DIR=/app/frontend \
    CODE_EXECUTION_RUN_AS_USER=coderunner \
    PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["sh", "/app/scripts/start.sh"]

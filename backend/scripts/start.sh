#!/bin/sh
# Контейнер іске қосылғанда: миграциялар → демо деректер мен курстар
# (идемпотентті) → API сервері. Render PORT айнымалысын өзі береді.
set -e
cd /app
if [ -z "$DATABASE_URL" ]; then
  echo "ҚАТЕ: DATABASE_URL берілмеген. Render → codelab → Environment бөліміне"
  echo "DATABASE_URL атымен Neon-ның postgresql://... жолын қосып, Save басыңыз."
  exit 1
fi
alembic upgrade head
python scripts/seed_data.py
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --proxy-headers --forwarded-allow-ips='*'

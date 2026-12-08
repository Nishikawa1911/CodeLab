#!/bin/sh
# Контейнер іске қосылғанда: миграциялар → демо деректер мен курстар
# (идемпотентті) → API сервері. Render PORT айнымалысын өзі береді.
set -e
cd /app
alembic upgrade head
python scripts/seed_data.py
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-8000}" --proxy-headers --forwarded-allow-ips='*'

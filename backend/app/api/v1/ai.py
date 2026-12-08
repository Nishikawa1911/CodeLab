"""
DEPRECATED SHIM: AI Assistant endpoint-тері енді толығымен
`app.ai_assistant.router` модулінде орналасқан (модульдік архитектура талабы
бойынша оқшауланған пакетке көшірілді).

Бұл файл ескі импорт жолын (`from app.api.v1 import ai`) бұзбау үшін ғана
қалдырылды — нақты роутер осы жерден қайта экспортталады.
"""
from app.ai_assistant.router import router  # noqa: F401

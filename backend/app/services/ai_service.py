"""
DEPRECATED SHIM: AI бизнес-логикасы енді `app.ai_assistant.service` модулінде
(модульдік архитектура: промпттар, LLM клиенті, rate limiter, модельдер —
барлығы бір оқшауланған `app/ai_assistant/` пакетінде).
"""
from app.ai_assistant.service import AIAssistantService  # noqa: F401

# Ескі атаумен үйлесімділік
AIService = AIAssistantService

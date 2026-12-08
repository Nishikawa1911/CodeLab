"""
LLM провайдерімен байланыс қабаты.

Үш режим қолдайды (`.env` ішіндегі AI_PROVIDER арқылы таңдалады):

  * "mock"      — нақты сыртқы API шақырылмайды, детерминделген демо-жауап қайтарылады.
                  Бұл әдепкі режим — жоба AI кілтісіз-ақ толық жұмыс істейді.
  * "openai"    — кез-келген OpenAI Chat Completions форматымен үйлесімді API
                  (OpenAI-дың өзі, Azure OpenAI, немесе көптеген ашық LLM-гейтвейлер).
  * "anthropic" — Anthropic Messages API (Claude) — AI_API_BASE_URL бос қалдырылса,
                  әдепкі бойынша https://api.anthropic.com/v1 қолданылады.

Бұл модуль ешқашан API кілтін frontend-ке жібермейді және оны тек осы жерде,
backend ортасында, тек серверден-серверге сұраныста қолданады (қауіпсіздік талабы).
"""
import httpx

from app.core.config import settings


class LLMUnavailableError(Exception):
    """AI провайдері конфигурацияланбаған немесе 'mock' режимі таңдалған кезде көтеріледі."""


def call_llm(system_prompt: str, user_prompt: str) -> str:
    """
    Таңдалған провайдерге сұраныс жібереді және модель жауабының мәтінін қайтарады.

    Қате болған жағдайда (API қолжетімсіз, желі қатесі, т.б.) `httpx.HTTPError`
    немесе `LLMUnavailableError` көтеріледі — оны шақырушы (service.py) ұстап,
    mock жауапқа graceful-fallback жасайды, сол арқылы студенттің тәжірибесі
    үзілмейді.
    """
    provider = (settings.AI_PROVIDER or "mock").lower()

    if provider == "mock" or not settings.AI_API_KEY:
        raise LLMUnavailableError("AI_PROVIDER=mock немесе AI_API_KEY орнатылмаған")

    if provider == "anthropic":
        return _call_anthropic(system_prompt, user_prompt)

    # Әдепкі бойынша OpenAI-үйлесімді Chat Completions форматы деп есептейміз
    return _call_openai_compatible(system_prompt, user_prompt)


def _call_openai_compatible(system_prompt: str, user_prompt: str) -> str:
    base_url = (settings.AI_API_BASE_URL or "https://api.openai.com/v1").rstrip("/")
    response = httpx.post(
        f"{base_url}/chat/completions",
        headers={
            "Authorization": f"Bearer {settings.AI_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": settings.AI_MODEL,
            "messages": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            "temperature": 0.4,
            "max_tokens": 1200,
        },
        timeout=30.0,
    )
    response.raise_for_status()
    data = response.json()
    return data["choices"][0]["message"]["content"]


def _call_anthropic(system_prompt: str, user_prompt: str) -> str:
    base_url = (settings.AI_API_BASE_URL or "https://api.anthropic.com/v1").rstrip("/")
    response = httpx.post(
        f"{base_url}/messages",
        headers={
            "x-api-key": settings.AI_API_KEY,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        },
        json={
            "model": settings.AI_MODEL,
            "system": system_prompt,
            "max_tokens": 1200,
            "messages": [{"role": "user", "content": user_prompt}],
        },
        timeout=30.0,
    )
    response.raise_for_status()
    data = response.json()
    return "".join(block.get("text", "") for block in data.get("content", []) if block.get("type") == "text")

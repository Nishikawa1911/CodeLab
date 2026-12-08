"""
AI Assistant бизнес-логикасы.

Жұмыс алгоритмі (техникалық тапсырмада сұралғандай):
  Студент кодты енгізеді
    → Frontend Backend-ке сұраныс жібереді
      → Backend кодты және тапсырма контекстін жинайды (_task_statement)
        → rate limit тексеріледі (rate_limiter.ensure_within_limit)
          → промпт құрылады (prompts.build_prompt)
            → AI провайдеріне сұраныс жіберіледі (llm_client.call_llm)
              → провайдер қолжетімсіз болса — mock жауапқа graceful fallback
                → нәтиже AIInteraction ретінде БД-ға сақталады
                  → AIResponse студентке қайтарылады
"""
import uuid

import httpx
from sqlalchemy.orm import Session

from app.ai_assistant.llm_client import LLMUnavailableError, call_llm
from app.ai_assistant.mock_responses import mock_answer
from app.ai_assistant.models import AIInteraction
from app.ai_assistant.prompts import build_prompt
from app.ai_assistant.rate_limiter import ensure_within_limit
from app.ai_assistant.schemas import (
    AIMode,
    AIResponse,
    AlgorithmExplanationRequest,
    ChatRequest,
    CodeReviewRequest,
    ComplexityAnalysisRequest,
    DebugRequest,
    ExplainCodeRequest,
    HintRequest,
)
from app.core.exceptions import ValidationFailedError
from app.models.task import Task
from app.models.user import User

_SUGGESTIONS: dict[AIMode, list[str]] = {
    AIMode.EXPLAIN_CODE: ["Нақты жолды түсіндір", "Қарапайым тілмен айт"],
    AIMode.DEBUG: ["Қатені қалай түзетемін?", "Осы жолды тексер"],
    AIMode.HINT: ["Келесі деңгей кеңес", "Басқа бағыттан кеңес бер"],
    AIMode.CODE_REVIEW: ["Қалай оңтайландыруға болады?", "Ең маңызды түзету қайсы?"],
    AIMode.ALGORITHM_EXPLANATION: ["Мысалмен түсіндір", "Басқа алгоритм ұсын"],
    AIMode.COMPLEXITY_ANALYSIS: ["Қалай жылдамдатуға болады?", "Жады бойынша түсіндір"],
    AIMode.CHAT: ["Мысал келтір", "Қадамдап түсіндір"],
}


class AIAssistantService:
    def __init__(self, db: Session):
        self.db = db

    # --- Жария (router.py шақыратын) әдістер — техникалық тапсырмадағы 7 функция ---

    def explain_code(self, user: User, payload: ExplainCodeRequest) -> AIResponse:
        if not payload.code:
            raise ValidationFailedError("Түсіндіру үшін 'code' өрісі қажет")
        return self._run(
            user,
            mode=AIMode.EXPLAIN_CODE,
            question="Кодты жол-жолымен түсіндір",
            payload=payload,
        )

    def debug(self, user: User, payload: DebugRequest) -> AIResponse:
        return self._run(
            user,
            mode=AIMode.DEBUG,
            question="Кодтағы қатені талдап, себебін түсіндір",
            payload=payload,
        )

    def hint(self, user: User, payload: HintRequest) -> AIResponse:
        return self._run(
            user,
            mode=AIMode.HINT,
            question="Тапсырманы шешуге бағыттаушы кеңес бер",
            payload=payload,
            hint_level=payload.hint_level,
        )

    def code_review(self, user: User, payload: CodeReviewRequest) -> AIResponse:
        if not payload.code:
            raise ValidationFailedError("Код шолу үшін 'code' өрісі қажет")
        return self._run(
            user,
            mode=AIMode.CODE_REVIEW,
            question="Кодтың сапасын, құрылымын және тиімділігін талда",
            payload=payload,
        )

    def algorithm_explanation(self, user: User, payload: AlgorithmExplanationRequest) -> AIResponse:
        return self._run(
            user,
            mode=AIMode.ALGORITHM_EXPLANATION,
            question="Алгоритмнің қалай жұмыс істейтінін түсіндір",
            payload=payload,
            algorithm_name=payload.algorithm_name,
        )

    def complexity_analysis(self, user: User, payload: ComplexityAnalysisRequest) -> AIResponse:
        if not payload.code:
            raise ValidationFailedError("Күрделілікті талдау үшін 'code' өрісі қажет")
        return self._run(
            user,
            mode=AIMode.COMPLEXITY_ANALYSIS,
            question="Уақыттық және жадылық күрделілікті талда",
            payload=payload,
        )

    def chat(self, user: User, payload: ChatRequest) -> AIResponse:
        history = [(h.role, h.text) for h in payload.history]
        return self._run(
            user,
            mode=AIMode.CHAT,
            question=payload.message,
            payload=payload,
            history=history,
        )

    # --- Ортақ жүргізуші логика ---

    def _task_statement(self, task_id: uuid.UUID | None) -> str | None:
        if not task_id:
            return None
        task = self.db.get(Task, task_id)
        if not task:
            return None
        return f"{task.title}\n{task.description}".strip()

    def _run(
        self,
        user: User,
        *,
        mode: AIMode,
        question: str,
        payload,
        hint_level: int | None = None,
        algorithm_name: str | None = None,
        history: list[tuple[str, str]] | None = None,
    ) -> AIResponse:
        # 1) Rate limit — лимит толса, бұл жерде RateLimitExceededError (HTTP 429) көтеріледі
        remaining = ensure_within_limit(self.db, user.id)

        # 2) Тапсырма контекстін жинау
        task_statement = self._task_statement(getattr(payload, "task_id", None))

        system_prompt, user_prompt = build_prompt(
            mode,
            question=question,
            task_statement=task_statement,
            language=getattr(payload, "language", None),
            code=getattr(payload, "code", None),
            execution_output=getattr(payload, "execution_output", None),
            error_message=getattr(payload, "error_message", None),
            hint_level=hint_level,
            algorithm_name=algorithm_name,
            history=history,
        )

        # 3) AI провайдеріне сұраныс (қолжетімсіз болса — mock-қа graceful fallback)
        is_mock = False
        try:
            answer = call_llm(system_prompt, user_prompt)
        except (LLMUnavailableError, httpx.HTTPError):
            is_mock = True
            answer = mock_answer(
                mode,
                code=getattr(payload, "code", None),
                error_message=getattr(payload, "error_message", None),
                hint_level=hint_level,
                algorithm_name=algorithm_name,
                message=question,
            )

        # 4) Тарихқа сақтау
        code_value = getattr(payload, "code", None)
        interaction = AIInteraction(
            user_id=user.id,
            task_id=getattr(payload, "task_id", None),
            mode=mode.value,
            language=getattr(payload, "language", None),
            question=question,
            code_snapshot=(code_value[:4000] if code_value else None),
            answer=answer,
            is_mock=is_mock,
        )
        self.db.add(interaction)
        self.db.commit()
        self.db.refresh(interaction)

        # 5) Жауап
        return AIResponse(
            mode=mode,
            answer=answer,
            suggestions=_SUGGESTIONS.get(mode, []),
            code_snippet=None,
            is_partial_hint=(mode == AIMode.HINT),
            is_mock=is_mock,
            created_at=interaction.created_at,
            remaining_requests=remaining,
        )

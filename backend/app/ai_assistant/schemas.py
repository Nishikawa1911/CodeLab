"""AI Assistant модуліне қатысты Pydantic схемалары."""
import enum
import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class AIMode(str, enum.Enum):
    """AI көмекшісінің жұмыс режимдері (техникалық тапсырмадағы 7 функция)."""

    EXPLAIN_CODE = "explain_code"
    DEBUG = "debug"
    HINT = "hint"
    CODE_REVIEW = "code_review"
    ALGORITHM_EXPLANATION = "algorithm_explanation"
    COMPLEXITY_ANALYSIS = "complexity_analysis"
    CHAT = "chat"


class AIBaseContext(BaseModel):
    """Барлық AI сұраныстарында ортақ қолданылатын контекст өрістері."""

    code: str | None = Field(default=None, max_length=20000, description="Студенттің ағымдағы коды")
    language: str | None = Field(default=None, examples=["python"], description="Программалау тілі")
    task_id: uuid.UUID | None = Field(default=None, description="Байланысты тапсырма (контекст үшін)")
    execution_output: str | None = Field(
        default=None, max_length=8000, description="Кодты орындау нәтижесі (stdout)"
    )
    error_message: str | None = Field(
        default=None, max_length=4000, description="Орындау/компиляция кезіндегі қате хабарламасы"
    )


class ExplainCodeRequest(AIBaseContext):
    """1) Explain Code — кодты жол-жолымен түсіндіру сұранысы."""


class DebugRequest(AIBaseContext):
    """2) Debug Assistant — қатені талдау сұранысы."""


class HintRequest(AIBaseContext):
    """3) Hint Generator — бағыттаушы кеңес сұранысы."""

    hint_level: int = Field(
        default=1,
        ge=1,
        le=3,
        description="1 — жалпы бағыт, 2 — нақтырақ кеңес, 3 — шешімге жақын кеңес (толық код ешқашан берілмейді)",
    )


class CodeReviewRequest(AIBaseContext):
    """4) Code Review — кодтың сапасын/құрылымын/тиімділігін талдау."""


class AlgorithmExplanationRequest(AIBaseContext):
    """5) Algorithm Explanation — алгоритмнің қалай жұмыс істейтінін түсіндіру."""

    algorithm_name: str | None = Field(default=None, description="Егер белгілі болса, алгоритм атауы")


class ComplexityAnalysisRequest(AIBaseContext):
    """6) Complexity Analysis — уақыттық/жадылық күрделілікті талдау."""


class ChatHistoryItem(BaseModel):
    role: str = Field(examples=["user", "assistant"])
    text: str = Field(max_length=4000)


class ChatRequest(AIBaseContext):
    """7) AI Chat — студенттің еркін сұрағы."""

    message: str = Field(min_length=1, max_length=4000)
    history: list[ChatHistoryItem] = Field(default_factory=list, max_length=10)


class AIResponse(BaseModel):
    mode: AIMode
    answer: str
    suggestions: list[str] = Field(default_factory=list)
    code_snippet: str | None = None
    is_partial_hint: bool = False
    is_mock: bool = False
    created_at: datetime
    remaining_requests: int


class AIUsageInfo(BaseModel):
    limit_per_hour: int
    used_this_hour: int
    remaining_this_hour: int

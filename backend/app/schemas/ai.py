"""
DEPRECATED SHIM: AI схемалары енді `app.ai_assistant.schemas` модулінде.
Ескі импорттарды бұзбау үшін негізгі аттар осы жерден қайта экспортталады.
"""
from app.ai_assistant.schemas import (  # noqa: F401
    AIBaseContext,
    AIMode,
    AIResponse,
    AIUsageInfo,
    AlgorithmExplanationRequest,
    ChatHistoryItem,
    ChatRequest,
    CodeReviewRequest,
    ComplexityAnalysisRequest,
    DebugRequest,
    ExplainCodeRequest,
    HintRequest,
)

# Ескі атаулармен үйлесімділік (бұрынғы MVP-ге сілтеме жасайтын кез-келген код үшін)
AIExplainRequest = ExplainCodeRequest
AIExplainResponse = AIResponse

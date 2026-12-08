"""AI Programming Assistant endpoint-тері (/api/v1/ai/...)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.ai_assistant.rate_limiter import count_recent_requests
from app.ai_assistant.schemas import (
    AIResponse,
    AIUsageInfo,
    AlgorithmExplanationRequest,
    ChatRequest,
    CodeReviewRequest,
    ComplexityAnalysisRequest,
    DebugRequest,
    ExplainCodeRequest,
    HintRequest,
)
from app.ai_assistant.service import AIAssistantService
from app.core.config import settings
from app.core.database import get_db
from app.core.dependencies import get_current_user
from app.models.user import User
from app.schemas.common import SuccessResponse

router = APIRouter(prefix="/ai", tags=["AI Assistant"])


def get_ai_service(db: Session = Depends(get_db)) -> AIAssistantService:
    return AIAssistantService(db)


@router.post(
    "/explain",
    response_model=SuccessResponse[AIResponse],
    summary="1) Explain Code — кодты жол-жолымен түсіндіру",
)
def explain_code(
    payload: ExplainCodeRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.explain_code(current_user, payload))


@router.post(
    "/debug",
    response_model=SuccessResponse[AIResponse],
    summary="2) Debug Assistant — қатені талдау",
)
def debug_assistant(
    payload: DebugRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.debug(current_user, payload))


@router.post(
    "/hint",
    response_model=SuccessResponse[AIResponse],
    summary="3) Hint Generator — бағыттаушы кеңес (толық шешім берілмейді)",
)
def hint_generator(
    payload: HintRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.hint(current_user, payload))


@router.post(
    "/review",
    response_model=SuccessResponse[AIResponse],
    summary="4) Code Review — кодтың сапасын/құрылымын/тиімділігін талдау",
)
def code_review(
    payload: CodeReviewRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.code_review(current_user, payload))


@router.post(
    "/algorithm",
    response_model=SuccessResponse[AIResponse],
    summary="5) Algorithm Explanation — алгоритмді түсіндіру",
)
def algorithm_explanation(
    payload: AlgorithmExplanationRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.algorithm_explanation(current_user, payload))


@router.post(
    "/complexity",
    response_model=SuccessResponse[AIResponse],
    summary="6) Complexity Analysis — уақыттық/жадылық күрделілікті талдау",
)
def complexity_analysis(
    payload: ComplexityAnalysisRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.complexity_analysis(current_user, payload))


@router.post(
    "/chat",
    response_model=SuccessResponse[AIResponse],
    summary="7) AI Chat — программалау бойынша еркін сұрақ-жауап",
)
def ai_chat(
    payload: ChatRequest,
    current_user: User = Depends(get_current_user),
    service: AIAssistantService = Depends(get_ai_service),
):
    return SuccessResponse(data=service.chat(current_user, payload))


@router.get(
    "/usage",
    response_model=SuccessResponse[AIUsageInfo],
    summary="Ағымдағы пайдаланушының сағаттық AI сұраныс лимиті",
)
def ai_usage(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    used = count_recent_requests(db, current_user.id)
    limit = settings.AI_RATE_LIMIT_PER_HOUR
    return SuccessResponse(
        data=AIUsageInfo(
            limit_per_hour=limit,
            used_this_hour=used,
            remaining_this_hour=max(limit - used, 0),
        )
    )

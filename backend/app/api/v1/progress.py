"""Студенттің оқу прогресіне қатысты endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.dependencies import require_student
from app.models.user import User
from app.schemas.common import SuccessResponse
from app.schemas.progress import ProgressOverview
from app.services.progress_service import ProgressService

router = APIRouter(prefix="/progress", tags=["Progress"])


@router.get(
    "",
    response_model=SuccessResponse[ProgressOverview],
    summary="Студенттің жалпы оқу прогресі (Dashboard беті үшін)",
)
def get_progress(student: User = Depends(require_student), db: Session = Depends(get_db)):
    overview = ProgressService(db).get_overview(student.id)
    return SuccessResponse(data=overview)

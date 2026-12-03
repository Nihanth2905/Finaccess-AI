import logging

from fastapi import APIRouter

from app.models.schemas import GuideRequest, GuideResponse
from app.services.guide_service import answer_question

router = APIRouter()
logger = logging.getLogger(__name__)


@router.post("/ask", response_model=GuideResponse)
def ask_guide(request: GuideRequest) -> GuideResponse:
    logger.info("Guide question received for language %s.", request.language)
    return answer_question(request)

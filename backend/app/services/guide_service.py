import logging

from fastapi import HTTPException
from openai import OpenAIError

from app.core.rag_engine import DISCLAIMER, GuideNotConfiguredError, generate_answer
from app.models.schemas import GuideRequest, GuideResponse

logger = logging.getLogger(__name__)


def answer_question(request: GuideRequest) -> GuideResponse:
    """Return a model-generated answer grounded in retrieved references when available."""
    try:
        answer, sources = generate_answer(request)
    except GuideNotConfiguredError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except (OpenAIError, RuntimeError) as exc:
        logger.exception("Guide AI provider request failed.")
        raise HTTPException(
            status_code=503,
            detail="The Guide could not reach its AI provider. Please try again shortly.",
        ) from exc

    return GuideResponse(
        answer=answer,
        language=request.language,
        sources=sources,
        disclaimer=DISCLAIMER.get(request.language, DISCLAIMER["en"]),
    )

import logging

from openai import OpenAIError

from app.core.rag_engine import DISCLAIMER, fallback_answer, generate_answer
from app.models.schemas import GuideRequest, GuideResponse

logger = logging.getLogger(__name__)


def answer_question(request: GuideRequest) -> GuideResponse:
    """Return a retrieved answer, falling back to the local multilingual knowledge base."""
    try:
        answer, sources = generate_answer(request)
    except (OpenAIError, RuntimeError) as exc:
        # A provider outage should not disable the basic Guide demo.
        logger.warning("Guide LLM unavailable; using local answer (%s).", type(exc).__name__)
        answer, sources = fallback_answer(request)

    return GuideResponse(
        answer=answer,
        language=request.language,
        sources=sources,
        disclaimer=DISCLAIMER[request.language],
    )

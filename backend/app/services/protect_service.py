import logging

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.language import protection_copy, protection_disclaimer
from app.core.ocr_engine import (
    NoTextDetectedError,
    OCRUnavailableError,
    extract_text,
    validate_image_file,
)
from app.core.scam_engine import ScamAssessment, extract_qr_contents, inspect_message
from app.models.schemas import LanguageCode, ProtectRequest, ProtectResponse
from app.utils.file_handler import temporary_upload

logger = logging.getLogger(__name__)


def _to_response(assessment: ScamAssessment, language: LanguageCode) -> ProtectResponse:
    signals, next_steps = protection_copy(
        language,
        assessment.signal_codes,
        assessment.risk_level,
    )
    return ProtectResponse(
        risk_level=assessment.risk_level,
        signal_codes=assessment.signal_codes,
        signals=signals,
        next_steps=next_steps,
        disclaimer=protection_disclaimer(language),
    )


def analyze_message(request: ProtectRequest) -> ProtectResponse:
    """Analyze provided SMS text, URLs, and any user-supplied QR payloads."""
    assessment = inspect_message(
        request.message,
        urls=request.urls,
        qr_contents=request.qr_contents,
    )
    return _to_response(assessment, request.language)


async def analyze_image(
    upload: UploadFile,
    max_upload_mb: int,
    language: LanguageCode,
) -> ProtectResponse:
    """Temporarily OCR/decode a screenshot, then discard the image file."""
    async with temporary_upload(upload, max_upload_mb) as temp_path:
        await run_in_threadpool(validate_image_file, temp_path)
        try:
            qr_contents = await run_in_threadpool(extract_qr_contents, temp_path)
        except Exception as exc:
            # A QR decoder failure should not prevent the OCR fallback from
            # checking a readable image.
            logger.exception("QR decoding failed (%s).", type(exc).__name__)
            qr_contents = []
        # The QR-image mode is primarily a QR scanner. Once a QR payload has
        # been decoded, OCR adds no useful signal and can fail on large or
        # stylized images, turning a valid scan into a generic server error.
        text = ""
        ocr_error: NoTextDetectedError | OCRUnavailableError | None = None
        if not qr_contents:
            try:
                text = await run_in_threadpool(extract_text, temp_path, language)
            except (NoTextDetectedError, OCRUnavailableError) as exc:
                ocr_error = exc

        if not text.strip() and not qr_contents:
            if isinstance(ocr_error, NoTextDetectedError):
                raise ValueError("No readable text or QR code was found in the image.") from ocr_error
            if ocr_error is not None:
                raise RuntimeError(
                    "Image OCR is unavailable and no QR code could be decoded."
                ) from ocr_error
            raise ValueError("No readable text or QR code was found in the image.")

        assessment = inspect_message(text, qr_contents=qr_contents)

    return _to_response(assessment, language)

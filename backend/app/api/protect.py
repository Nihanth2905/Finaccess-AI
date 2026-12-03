from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import get_settings
from app.models.schemas import LanguageCode, ProtectRequest, ProtectResponse
from app.services.protect_service import analyze_image, analyze_message
from app.utils.file_handler import UploadTooLargeError

router = APIRouter()
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp", "image/tiff"}
ALLOWED_IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff"}


@router.post("/analyze", response_model=ProtectResponse)
def analyze_protection_request(request: ProtectRequest) -> ProtectResponse:
    return analyze_message(request)


@router.post("/analyze-image", response_model=ProtectResponse)
async def analyze_protection_image(
    file: UploadFile = File(..., description="A screenshot or image containing a QR code"),
    language: LanguageCode = Form("en"),
) -> ProtectResponse:
    try:
        extension = Path(file.filename or "").suffix.lower()
        if (
            file.content_type not in ALLOWED_IMAGE_TYPES
            and extension not in ALLOWED_IMAGE_EXTENSIONS
        ):
            raise HTTPException(
                status_code=415,
                detail="Use a JPEG, PNG, WEBP, or TIFF image.",
            )
        return await analyze_image(file, get_settings().max_upload_mb, language)
    except UploadTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        await file.close()

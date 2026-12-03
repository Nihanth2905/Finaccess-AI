from pathlib import Path

from fastapi import APIRouter, File, Form, HTTPException, UploadFile

from app.config import get_settings
from app.models.schemas import (
    DocumentCheckResponse,
    LanguageCode,
    StatementComparisonResponse,
)
from app.services.check_service import check_documents
from app.services.statement_service import compare_statements
from app.utils.file_handler import UploadTooLargeError

router = APIRouter()
ALLOWED_CONTENT_TYPES = {
    "image/jpeg",
    "image/png",
    "image/webp",
    "image/tiff",
    "application/pdf",
}
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".pdf"}


def _validate_file_types(files: list[UploadFile]) -> None:
    for uploaded_file in files:
        extension = Path(uploaded_file.filename or "").suffix.lower()
        if (
            uploaded_file.content_type not in ALLOWED_CONTENT_TYPES
            and extension not in ALLOWED_EXTENSIONS
        ):
            raise HTTPException(
                status_code=415,
                detail=(
                    f"Unsupported file type for {uploaded_file.filename or 'upload'}. "
                    "Use JPEG, PNG, WEBP, TIFF, or PDF."
                ),
            )


@router.post("/documents", response_model=DocumentCheckResponse)
async def check_document_uploads(
    files: list[UploadFile] = File(..., description="One or more bank/document images"),
    language: LanguageCode = Form("en"),
) -> DocumentCheckResponse:
    try:
        _validate_file_types(files)
        if len(files) > 10:
            raise HTTPException(status_code=413, detail="Upload no more than 10 documents at a time.")
        return await check_documents(files, get_settings().max_upload_mb, language)
    except UploadTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        for uploaded_file in files:
            await uploaded_file.close()


@router.post("/statements", response_model=StatementComparisonResponse)
async def compare_bank_statements(
    files: list[UploadFile] = File(..., description="Two or more bank statements"),
    language: LanguageCode = Form("en"),
) -> StatementComparisonResponse:
    try:
        if len(files) < 2:
            raise HTTPException(
                status_code=422,
                detail="Upload at least two bank statements to compare.",
            )
        _validate_file_types(files)
        if len(files) > 10:
            raise HTTPException(status_code=413, detail="Upload no more than 10 statements at a time.")
        return await compare_statements(files, get_settings().max_upload_mb, language)
    except UploadTooLargeError as exc:
        raise HTTPException(status_code=413, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    finally:
        for uploaded_file in files:
            await uploaded_file.close()

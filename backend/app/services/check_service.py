import re
import unicodedata
from pathlib import Path

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.document_ocr import extract_document_text
from app.models.schemas import (
    DocumentCheckResponse,
    DocumentOCRResult,
    LanguageCode,
    NameConsistency,
)
from app.utils.file_handler import temporary_upload

NAME_PATTERN = re.compile(
    r"(?im)^\s*(?:"
    r"name\s+of\s+applicant|applicant\s+name|name|"
    r"దరఖాస్తుదారు\s*పేరు|దరఖాస్తుదారుని\s*పేరు|పేరు|"
    r"ಅರ್ಜಿದಾರರ\s*ಹೆಸರು|ಹೆಸರು"
    r")\s*[:：\-]\s*(.+?)\s*$"
)
def _normalize_name(value: str) -> str:
    normalized = unicodedata.normalize("NFKC", value).casefold()
    return "".join(character for character in normalized if character.isalnum())


def _compare_names(extracted_names: list[str]) -> tuple[NameConsistency, str]:
    if len(extracted_names) < 2:
        return (
            "not_enough_data",
            "A labeled applicant name was not detected in at least two documents.",
        )
    if len({_normalize_name(name) for name in extracted_names}) == 1:
        return "match", "The detected applicant names match across the documents."
    return "mismatch", "The detected applicant names differ. Review the documents manually."


async def check_documents(
    files: list[UploadFile],
    max_upload_mb: int,
    language: LanguageCode = "en",
) -> DocumentCheckResponse:
    """OCR each uploaded image temporarily and compare labeled names in memory."""
    document_results: list[DocumentOCRResult] = []
    extracted_names: list[str] = []

    for index, uploaded_file in enumerate(files, start=1):
        display_name = Path(uploaded_file.filename or f"document-{index}").name
        async with temporary_upload(uploaded_file, max_upload_mb) as temp_path:
            is_pdf = (
                uploaded_file.content_type == "application/pdf"
                or temp_path.suffix.lower() == ".pdf"
            )
            text = await run_in_threadpool(
                extract_document_text,
                temp_path,
                language,
                is_pdf,
            )

        match = NAME_PATTERN.search(text)
        if match:
            extracted_names.append(match.group(1).strip())
        document_results.append(
            DocumentOCRResult(
                document=display_name,
                text_detected=bool(text.strip()),
                name_detected=match is not None,
                character_count=len(text),
            )
        )

    consistency, detail = _compare_names(extracted_names)
    return DocumentCheckResponse(
        documents=document_results,
        name_consistency=consistency,
        names_compared=len(extracted_names),
        detail=detail,
        disclaimer=(
            "OCR can make mistakes. Review original documents; uploaded files, "
            "extracted text, and detected names are not retained."
        ),
    )

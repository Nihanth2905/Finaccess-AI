import tempfile
from contextlib import asynccontextmanager
from pathlib import Path
from typing import AsyncIterator

from fastapi import UploadFile


class UploadTooLargeError(ValueError):
    """Raised when an upload exceeds the configured per-file size limit."""


@asynccontextmanager
async def temporary_upload(upload: UploadFile, max_upload_mb: int) -> AsyncIterator[Path]:
    """Stream an upload to a private temporary file and always remove it afterward."""
    max_bytes = max_upload_mb * 1024 * 1024
    temp_path: Path | None = None
    total_bytes = 0
    suffix = Path(upload.filename or "").suffix[:10]

    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as temporary_file:
            temp_path = Path(temporary_file.name)
            while chunk := await upload.read(64 * 1024):
                total_bytes += len(chunk)
                if total_bytes > max_bytes:
                    raise UploadTooLargeError(
                        f"{upload.filename or 'Upload'} exceeds the {max_upload_mb} MB limit."
                    )
                temporary_file.write(chunk)

        if total_bytes == 0:
            raise ValueError(f"{upload.filename or 'Upload'} is empty.")
        yield temp_path
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)

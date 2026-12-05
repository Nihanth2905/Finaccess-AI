import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

from PIL import Image, UnidentifiedImageError

from app.config import get_settings

logger = logging.getLogger(__name__)
PADDLE_LANGUAGES = {"en": "en", "te": "te", "kn": "ka"}
TESSERACT_LANGUAGES = {"en": "eng", "te": "tel", "kn": "kan"}
SUPPORTED_IMAGE_FORMATS = {"JPEG", "PNG", "WEBP", "TIFF"}
MAX_IMAGE_PIXELS = 40_000_000


class OCRUnavailableError(RuntimeError):
    """Raised when neither configured OCR implementation can process an image."""


class NoTextDetectedError(ValueError):
    """Raised when OCR ran successfully but found no readable text."""


def validate_image_file(image_path: str | Path) -> None:
    """Check that the upload is a supported, decodable image before OCR."""
    try:
        with Image.open(image_path) as image:
            if image.format not in SUPPORTED_IMAGE_FORMATS:
                raise ValueError("Use a JPEG, PNG, WEBP, or TIFF image.")
            if image.width * image.height > MAX_IMAGE_PIXELS:
                raise ValueError("The image dimensions are too large to process safely.")
            image.verify()
    except (
        UnidentifiedImageError,
        OSError,
        Image.DecompressionBombError,
        SyntaxError,
    ) as exc:
        raise ValueError("The uploaded file is not a valid supported image.") from exc


@lru_cache(maxsize=3)
def _paddle_engine(language: str) -> Any:
    # Keep model initialization lazy and reuse it between requests.
    from paddleocr import PaddleOCR

    return PaddleOCR(use_angle_cls=True, lang=language, show_log=False)


def _paddle_text(image_path: str, language: str) -> str:
    result = _paddle_engine(PADDLE_LANGUAGES.get(language, "en")).ocr(image_path, cls=True)
    lines: list[str] = []
    for page in result or []:
        for item in page or []:
            if item and len(item) > 1 and item[1]:
                text = str(item[1][0]).strip()
                if text:
                    lines.append(text)
    return "\n".join(lines)


def _bundled_tesseract_text(image_path: Path, language: str) -> str:
    """Use the project's bundled Tesseract wheel when no system binary is installed."""
    import tessdata
    from tesserocr import get_languages, image_to_text

    data_path = tessdata.data_path()
    available_languages = set(get_languages(data_path)[1])
    requested_language = TESSERACT_LANGUAGES.get(language, "eng")
    ocr_language = requested_language if requested_language in available_languages else "eng"
    with Image.open(image_path) as image:
        return image_to_text(image, lang=ocr_language, path=data_path).strip()


def extract_text(image_path: str | Path, language: str = "en") -> str:
    """Extract image text with PaddleOCR first and Tesseract as a fallback."""
    path = Path(image_path)
    validate_image_file(path)
    paddle_error: Exception | None = None

    try:
        text = _paddle_text(str(path), language)
        if text:
            return text
    except (ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
        paddle_error = exc
        logger.warning("PaddleOCR failed; trying Tesseract (%s).", type(exc).__name__)

    try:
        import pytesseract

        settings = get_settings()
        if settings.tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = settings.tesseract_cmd
        with Image.open(path) as image:
            text = pytesseract.image_to_string(
                image,
                lang=TESSERACT_LANGUAGES.get(language, "eng"),
            ).strip()
    except (ImportError, OSError, RuntimeError, TypeError, ValueError) as exc:
        logger.error("Tesseract OCR is unavailable (%s).", type(exc).__name__)
        try:
            text = _bundled_tesseract_text(path, language)
        except (ImportError, OSError, RuntimeError, TypeError, ValueError) as bundled_exc:
            raise OCRUnavailableError(
                "OCR could not process this image. Install the backend OCR dependencies."
            ) from bundled_exc

    if text:
        return text
    if paddle_error is not None:
        raise OCRUnavailableError(
            "PaddleOCR failed and Tesseract did not detect readable text."
        ) from paddle_error
    raise NoTextDetectedError("No readable text was detected in this image.")

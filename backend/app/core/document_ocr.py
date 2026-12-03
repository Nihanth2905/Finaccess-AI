import tempfile
from contextlib import contextmanager
from pathlib import Path
from typing import Generator

from app.core.ocr_engine import extract_text
from app.models.schemas import LanguageCode

MAX_PDF_PAGES = 10
PDF_RENDER_SCALE = 2


@contextmanager
def _pdf_page_images(pdf_path: Path) -> Generator[list[Path], None, None]:
    """Render a bounded PDF to temporary page images, always deleting page files."""
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise RuntimeError(
            "PDF processing requires pypdfium2. Install backend requirements."
        ) from exc

    with tempfile.TemporaryDirectory(prefix="finaccess-pdf-") as temp_dir:
        document = pdfium.PdfDocument(str(pdf_path))
        page_paths: list[Path] = []
        try:
            page_count = len(document)
            if page_count == 0:
                raise ValueError("The PDF does not contain any pages.")
            if page_count > MAX_PDF_PAGES:
                raise ValueError(f"PDFs may contain no more than {MAX_PDF_PAGES} pages.")

            for page_index in range(page_count):
                page = document[page_index]
                try:
                    width, height = page.get_size()
                    if width * height * PDF_RENDER_SCALE**2 > 40_000_000:
                        raise ValueError("A PDF page is too large to process safely.")
                    bitmap = page.render(scale=PDF_RENDER_SCALE)
                    image = bitmap.to_pil()
                    image_path = Path(temp_dir) / f"page-{page_index + 1}.png"
                    image.save(image_path, format="PNG")
                    page_paths.append(image_path)
                    bitmap.close()
                finally:
                    page.close()
            yield page_paths
        finally:
            document.close()


def extract_pdf_text(pdf_path: Path, language: LanguageCode) -> str:
    """Read embedded PDF text first, using OCR only for pages without readable text."""
    try:
        import pypdfium2 as pdfium
    except ImportError as exc:
        raise RuntimeError(
            "PDF processing requires pypdfium2. Install backend requirements."
        ) from exc

    document = pdfium.PdfDocument(str(pdf_path))
    native_text: list[str] = []
    try:
        page_count = len(document)
        if page_count == 0:
            raise ValueError("The PDF does not contain any pages.")
        if page_count > MAX_PDF_PAGES:
            raise ValueError(f"PDFs may contain no more than {MAX_PDF_PAGES} pages.")

        for page_index in range(page_count):
            page = document[page_index]
            try:
                text_page = page.get_textpage()
                try:
                    native_text.append(text_page.get_text_range().strip())
                finally:
                    text_page.close()
            finally:
                page.close()
    finally:
        document.close()

    if all(text for text in native_text):
        return "\n".join(native_text)

    page_texts: list[str] = []
    with _pdf_page_images(pdf_path) as page_paths:
        for index, page_path in enumerate(page_paths):
            if native_text[index]:
                page_texts.append(native_text[index])
            else:
                page_texts.append(extract_text(page_path, language))
    return "\n".join(page_texts)


def extract_document_text(
    file_path: Path,
    language: LanguageCode,
    is_pdf: bool,
) -> str:
    """Extract temporary OCR text from a statement image or PDF."""
    if is_pdf or file_path.suffix.lower() == ".pdf":
        return extract_pdf_text(file_path, language)
    return extract_text(file_path, language)

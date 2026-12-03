import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from app.core.document_ocr import extract_pdf_text


class _TextPage:
    def __init__(self, text: str) -> None:
        self.text = text

    def get_text_range(self) -> str:
        return self.text

    def close(self) -> None:
        pass


class _Page:
    def __init__(self, text: str) -> None:
        self.text = text

    def get_textpage(self) -> _TextPage:
        return _TextPage(self.text)

    def close(self) -> None:
        pass


class _Document:
    def __init__(self, _path: str) -> None:
        self.pages = [_Page("HDFC Bank statement")]

    def __len__(self) -> int:
        return len(self.pages)

    def __getitem__(self, index: int) -> _Page:
        return self.pages[index]

    def close(self) -> None:
        pass


class DocumentOcrTest(unittest.TestCase):
    def test_extracts_embedded_pdf_text_without_requiring_ocr(self) -> None:
        pdfium = SimpleNamespace(PdfDocument=_Document)
        with (
            patch.dict(sys.modules, {"pypdfium2": pdfium}),
            patch("app.core.document_ocr.extract_text") as ocr,
        ):
            result = extract_pdf_text(Path("statement.pdf"), "en")

        self.assertEqual(result, "HDFC Bank statement")
        ocr.assert_not_called()


if __name__ == "__main__":
    unittest.main()

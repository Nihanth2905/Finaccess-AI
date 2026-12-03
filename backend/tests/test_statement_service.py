import asyncio
import unittest
from io import BytesIO
from unittest.mock import patch

from fastapi import UploadFile

from app.services.statement_service import compare_statements


class StatementComparisonServiceTest(unittest.TestCase):
    def test_compares_multiple_uploaded_statements_and_discards_temporary_files(self) -> None:
        extracted_text = [
            "HDFC Bank\nStatement period: 01/01/2025 to 31/01/2025\n"
            "Date Debit Credit Balance\nOpening balance 1000.00\n"
            "01/01/2025 salary 500.00 1500.00",
            "State Bank of India\nStatement period: 01/01/2025 to 31/01/2025\n"
            "Date Debit Credit Balance\nOpening balance 500.00\n"
            "02/01/2025 deposit 250.00 750.00",
        ]
        temporary_paths = []

        def fake_extract(path, _language, _is_pdf):
            temporary_paths.append(path)
            return extracted_text.pop(0)

        files = [
            UploadFile(filename="hdfc.pdf", file=BytesIO(b"statement one")),
            UploadFile(filename="sbi.pdf", file=BytesIO(b"statement two")),
        ]

        async def run_comparison():
            with patch(
                "app.services.statement_service.extract_document_text",
                side_effect=fake_extract,
            ):
                return await compare_statements(files, 1, "en")

        result = asyncio.run(run_comparison())

        self.assertEqual(
            [statement.bank_name for statement in result.statements],
            ["HDFC Bank", "State Bank of India"],
        )
        self.assertEqual(result.statements[0].monthly_summary[0].money_in, 500.0)
        self.assertEqual(result.statements[1].monthly_summary[0].money_in, 250.0)
        self.assertTrue(all(not path.exists() for path in temporary_paths))

    def test_requires_at_least_two_statements(self) -> None:
        one_file = [UploadFile(filename="statement.pdf", file=BytesIO(b"statement"))]

        async def run_comparison():
            return await compare_statements(one_file, 1, "en")

        with self.assertRaisesRegex(ValueError, "at least two"):
            asyncio.run(run_comparison())

    def test_comparison_disclaimer_uses_the_selected_language(self) -> None:
        expected_phrases = {
            "te": "స్పష్టంగా చదవగలిగిన లావాదేవీలను మాత్రమే",
            "kn": "ಸ್ಪಷ್ಟವಾಗಿ ಓದಬಹುದಾದ ವ್ಯವಹಾರಗಳನ್ನು ಮಾತ್ರ",
        }

        for language, expected_phrase in expected_phrases.items():
            with self.subTest(language=language):
                files = [
                    UploadFile(filename="first.pdf", file=BytesIO(b"statement one")),
                    UploadFile(filename="second.pdf", file=BytesIO(b"statement two")),
                ]

                async def run_comparison():
                    with patch(
                        "app.services.statement_service.extract_document_text",
                        return_value="HDFC Bank",
                    ):
                        return await compare_statements(files, 1, language)

                result = asyncio.run(run_comparison())

                self.assertIn(expected_phrase, result.disclaimer)


if __name__ == "__main__":
    unittest.main()

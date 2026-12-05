from pathlib import Path

from fastapi import UploadFile
from starlette.concurrency import run_in_threadpool

from app.core.document_ocr import extract_document_text
from app.core.statement_parser import parse_bank_statement
from app.models.schemas import (
    BankStatementResult,
    LanguageCode,
    MonthlyStatementSummary,
    StatementComparisonResponse,
)
from app.utils.file_handler import temporary_upload

DISCLAIMER: dict[LanguageCode, str] = {
    "en": (
        "Totals include only transactions that could be read confidently. Money in/out "
        "means statement credits/debits, not confirmed income or spending. OCR can miss "
        "entries; check the original statements. Uploaded files and extracted text are "
        "processed temporarily and are not saved."
    ),
    "te": (
        "స్పష్టంగా చదవగలిగిన లావాదేవీలను మాత్రమే మొత్తాల్లో కలిపాము. జమలు/ఖర్చులు అంటే "
        "స్టేట్‌మెంట్‌లోని క్రెడిట్/డెబిట్‌లు మాత్రమే; అవి తప్పనిసరిగా ఆదాయం/ఖర్చు అని కాదు. "
        "OCR కొన్ని వివరాలు మిస్ కావచ్చు; అసలు స్టేట్‌మెంట్‌లతో సరిపోల్చండి. అప్‌లోడ్ చేసిన "
        "ఫైళ్లు, తీసిన పాఠ్యం తాత్కాలికంగా మాత్రమే ప్రాసెస్ అవుతాయి; నిల్వ చేయబడవు."
    ),
    "kn": (
        "ಸ್ಪಷ್ಟವಾಗಿ ಓದಬಹುದಾದ ವ್ಯವಹಾರಗಳನ್ನು ಮಾತ್ರ ಮೊತ್ತದಲ್ಲಿ ಸೇರಿಸಲಾಗಿದೆ. ಹಣ ಒಳಬರುವುದು/ಹೊರಹೋಗುವುದು "
        "ಎಂದರೆ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ನ ಕ್ರೆಡಿಟ್/ಡೆಬಿಟ್‌ಗಳು ಮಾತ್ರ; ಅವು ಖಚಿತ ಆದಾಯ/ಖರ್ಚು ಎಂದಲ್ಲ. OCR ಕೆಲವು "
        "ವಿವರಗಳನ್ನು ತಪ್ಪಿಸಬಹುದು; ಮೂಲ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ಗಳೊಂದಿಗೆ ಪರಿಶೀಲಿಸಿ. ಅಪ್‌ಲೋಡ್ ಮಾಡಿದ ಫೈಲ್‌ಗಳು "
        "ಮತ್ತು ಪಠ್ಯವನ್ನು ತಾತ್ಕಾಲಿಕವಾಗಿ ಮಾತ್ರ ಸಂಸ್ಕರಿಸಲಾಗುತ್ತದೆ; ಉಳಿಸಲಾಗುವುದಿಲ್ಲ."
    ),
}


async def compare_statements(
    files: list[UploadFile],
    max_upload_mb: int,
    language: LanguageCode = "en",
) -> StatementComparisonResponse:
    """Temporarily OCR statements and compare their bank, period, and monthly totals."""
    if len(files) < 2:
        raise ValueError("Upload at least two bank statements to compare.")

    statement_results: list[BankStatementResult] = []
    for index, uploaded_file in enumerate(files, start=1):
        display_name = Path(uploaded_file.filename or f"statement-{index}").name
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

        parsed = parse_bank_statement(text, display_name)
        statement_results.append(
            BankStatementResult(
                document=display_name,
                bank_name=parsed.bank_name,
                period_start=parsed.period_start,
                period_end=parsed.period_end,
                text_detected=bool(text.strip()),
                transactions_found=parsed.transactions_found,
                transactions_parsed=parsed.transactions_parsed,
                monthly_summary=[
                    MonthlyStatementSummary(
                        month=month.month,
                        money_in=float(month.money_in),
                        money_out=float(month.money_out),
                        transactions=month.transactions,
                    )
                    for month in parsed.monthly_summary
                ],
            )
        )

    return StatementComparisonResponse(
        statements=statement_results,
        disclaimer=DISCLAIMER.get(language, DISCLAIMER["en"]),
    )

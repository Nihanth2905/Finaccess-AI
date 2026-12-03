import re
from collections import defaultdict
from dataclasses import dataclass
from datetime import date, datetime
from decimal import Decimal

DATE_TOKEN = (
    r"(?:\d{4}[./-]\d{1,2}[./-]\d{1,2}"
    r"|\d{1,2}[./-]\d{1,2}[./-]\d{2,4}"
    r"|\d{1,2}[\s-](?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r"[\s-]\d{2,4}"
    r"|(?:Jan|Feb|Mar|Apr|May|Jun|Jul|Aug|Sep|Oct|Nov|Dec)"
    r"\s+\d{1,2},?\s+\d{2,4})"
)
DATE_AT_START = re.compile(
    rf"^\s*(?P<date>{DATE_TOKEN})(?=\s|$)(?P<rest>.*)$",
    re.IGNORECASE,
)
PERIOD_PATTERN = re.compile(
    rf"(?:statement\s+period|period)\s*:?\s*(?:from\s+)?"
    rf"(?P<start>{DATE_TOKEN})\s*(?:to|through|[-–])\s*(?P<end>{DATE_TOKEN})",
    re.IGNORECASE,
)
AMOUNT_PATTERN = re.compile(
    r"(?<![\w/])(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d{1,2})?(?![\w/])"
)
OPENING_BALANCE_PATTERN = re.compile(
    r"\b(?:opening balance|balance brought forward|brought forward)\b",
    re.IGNORECASE,
)
NON_TRANSACTION_BALANCE_PATTERN = re.compile(
    r"\b(?:opening balance|balance brought forward|brought forward|"
    r"closing balance|balance carried forward)\b",
    re.IGNORECASE,
)
CREDIT_MARKER = re.compile(r"\b(?:CR|CREDIT)\s*$", re.IGNORECASE)
DEBIT_MARKER = re.compile(r"\b(?:DR|DEBIT)\s*$", re.IGNORECASE)

BANK_PATTERNS = (
    ("State Bank of India", re.compile(r"\b(?:State Bank of India|SBI)\b", re.I)),
    ("HDFC Bank", re.compile(r"\bHDFC(?:\s+Bank)?\b", re.I)),
    ("ICICI Bank", re.compile(r"\bICICI(?:\s+Bank)?\b", re.I)),
    ("Axis Bank", re.compile(r"\bAxis(?:\s+Bank)?\b", re.I)),
    ("Kotak Mahindra Bank", re.compile(r"\bKotak(?:\s+Mahindra)?(?:\s+Bank)?\b", re.I)),
    ("Punjab National Bank", re.compile(r"\b(?:Punjab National Bank|PNB)\b", re.I)),
    ("Bank of Baroda", re.compile(r"\b(?:Bank of Baroda|BOB)\b", re.I)),
    ("Canara Bank", re.compile(r"\bCanara(?:\s+Bank)?\b", re.I)),
    ("Union Bank of India", re.compile(r"\bUnion Bank of India\b", re.I)),
    ("Indian Bank", re.compile(r"\bIndian Bank\b", re.I)),
    ("IDFC FIRST Bank", re.compile(r"\bIDFC(?:\s+FIRST)?(?:\s+Bank)?\b", re.I)),
    ("IndusInd Bank", re.compile(r"\bIndusInd(?:\s+Bank)?\b", re.I)),
    ("Federal Bank", re.compile(r"\bFederal(?:\s+Bank)?\b", re.I)),
    ("Yes Bank", re.compile(r"\bYES(?:\s+Bank)?\b", re.I)),
    ("Bank of India", re.compile(r"\bBank of India\b", re.I)),
    ("Central Bank of India", re.compile(r"\bCentral Bank of India\b", re.I)),
    ("Bank of Maharashtra", re.compile(r"\bBank of Maharashtra\b", re.I)),
    ("Indian Overseas Bank", re.compile(r"\bIndian Overseas Bank\b", re.I)),
    ("Karnataka Bank", re.compile(r"\bKarnataka Bank\b", re.I)),
)


@dataclass(frozen=True)
class MonthlyStatementSummary:
    month: str
    money_in: Decimal
    money_out: Decimal
    transactions: int


@dataclass(frozen=True)
class ParsedBankStatement:
    bank_name: str | None
    period_start: str | None
    period_end: str | None
    transactions_found: int
    transactions_parsed: int
    monthly_summary: list[MonthlyStatementSummary]


@dataclass(frozen=True)
class _TransactionLine:
    transaction_date: date
    rest: str
    amounts: list[Decimal]


def _parse_date(value: str) -> date | None:
    value = value.strip().replace(",", "")
    formats = (
        "%Y-%m-%d",
        "%Y/%m/%d",
        "%Y.%m.%d",
        "%d/%m/%Y",
        "%d-%m-%Y",
        "%d.%m.%Y",
        "%d/%m/%y",
        "%d-%m-%y",
        "%d.%m.%y",
        "%d-%b-%Y",
        "%d %b %Y",
        "%d-%B-%Y",
        "%d %B %Y",
        "%b %d %Y",
        "%B %d %Y",
    )
    for date_format in formats:
        try:
            return datetime.strptime(value, date_format).date()
        except ValueError:
            continue
    return None


def _parse_amounts(text: str) -> list[Decimal]:
    amounts: list[Decimal] = []
    for match in AMOUNT_PATTERN.finditer(text):
        try:
            amounts.append(Decimal(match.group().replace(",", "")))
        except ArithmeticError:
            continue
    return amounts


def _bank_name(text: str, filename: str) -> str | None:
    source = f"{text}\n{filename}"
    for name, pattern in BANK_PATTERNS:
        if pattern.search(source):
            return name
    return None


def _statement_period(text: str) -> tuple[str | None, str | None]:
    match = PERIOD_PATTERN.search(text)
    if not match:
        return None, None
    start = _parse_date(match.group("start"))
    end = _parse_date(match.group("end"))
    return (
        start.isoformat() if start else match.group("start"),
        end.isoformat() if end else match.group("end"),
    )


def parse_bank_statement(text: str, filename: str) -> ParsedBankStatement:
    """Extract only bank, period, and confidently classified monthly totals."""
    bank_name = _bank_name(text, filename)
    period_start, period_end = _statement_period(text)
    has_balance_column = re.search(r"\bbalance\b", text, re.IGNORECASE) is not None
    opening_balance: Decimal | None = None
    transaction_lines: list[_TransactionLine] = []

    for line in text.splitlines():
        if OPENING_BALANCE_PATTERN.search(line):
            opening_amounts = _parse_amounts(line)
            if opening_amounts:
                opening_balance = opening_amounts[-1]

        match = DATE_AT_START.match(line)
        if not match or NON_TRANSACTION_BALANCE_PATTERN.search(match.group("rest")):
            continue
        transaction_date = _parse_date(match.group("date"))
        if transaction_date is None:
            continue
        transaction_lines.append(
            _TransactionLine(
                transaction_date=transaction_date,
                rest=match.group("rest"),
                amounts=_parse_amounts(match.group("rest")),
            )
        )

    transaction_lines.sort(key=lambda item: item.transaction_date)
    monthly: dict[str, list[Decimal | int]] = defaultdict(
        lambda: [Decimal("0"), Decimal("0"), 0]
    )
    previous_balance = opening_balance
    parsed_dates: list[date] = []
    transactions_parsed = 0

    for transaction in transaction_lines:
        amounts = transaction.amounts
        if not amounts:
            continue

        balance = amounts[-1] if has_balance_column and len(amounts) > 1 else None
        direction: str | None = None
        amount: Decimal | None = None

        if previous_balance is not None and balance is not None:
            difference = balance - previous_balance
            if difference:
                for candidate in reversed(amounts[:-1]):
                    if abs(abs(difference) - candidate) <= Decimal("0.02"):
                        direction = "in" if difference > 0 else "out"
                        amount = candidate
                        break

        if amount is None:
            if CREDIT_MARKER.search(transaction.rest):
                direction = "in"
            elif DEBIT_MARKER.search(transaction.rest):
                direction = "out"
            if direction:
                amount = amounts[-2] if has_balance_column and len(amounts) > 1 else amounts[-1]

        if balance is not None:
            previous_balance = balance
        if not direction or amount is None or amount <= 0:
            continue

        month = transaction.transaction_date.strftime("%Y-%m")
        if direction == "in":
            monthly[month][0] = Decimal(monthly[month][0]) + amount
        else:
            monthly[month][1] = Decimal(monthly[month][1]) + amount
        monthly[month][2] = int(monthly[month][2]) + 1
        parsed_dates.append(transaction.transaction_date)
        transactions_parsed += 1

    if period_start is None and parsed_dates:
        period_start = min(parsed_dates).isoformat()
        period_end = max(parsed_dates).isoformat()

    summaries = [
        MonthlyStatementSummary(
            month=month,
            money_in=Decimal(values[0]),
            money_out=Decimal(values[1]),
            transactions=int(values[2]),
        )
        for month, values in sorted(monthly.items())
    ]
    return ParsedBankStatement(
        bank_name=bank_name,
        period_start=period_start,
        period_end=period_end,
        transactions_found=len(transaction_lines),
        transactions_parsed=transactions_parsed,
        monthly_summary=summaries,
    )

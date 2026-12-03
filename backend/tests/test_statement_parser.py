import unittest
from decimal import Decimal

from app.core.statement_parser import MonthlyStatementSummary, parse_bank_statement


class BankStatementParserTest(unittest.TestCase):
    def test_extracts_bank_period_and_monthly_totals_from_running_balances(self) -> None:
        text = """HDFC Bank
Statement period: 01/01/2025 to 28/02/2025
Date Description Debit Credit Balance
Opening balance 10000.00
01/01/2025 UPI transfer 500.00 10500.00
15/01/2025 ATM withdrawal 2000.00 8500.00
01/02/2025 Salary credit 5000.00 13500.00
Closing balance 13500.00
"""

        statement = parse_bank_statement(text, "statement.pdf")

        self.assertEqual(statement.bank_name, "HDFC Bank")
        self.assertEqual(statement.period_start, "2025-01-01")
        self.assertEqual(statement.period_end, "2025-02-28")
        self.assertEqual(statement.transactions_found, 3)
        self.assertEqual(statement.transactions_parsed, 3)
        self.assertEqual(
            statement.monthly_summary,
            [
                MonthlyStatementSummary(
                    month="2025-01",
                    money_in=Decimal("500"),
                    money_out=Decimal("2000"),
                    transactions=2,
                ),
                MonthlyStatementSummary(
                    month="2025-02",
                    money_in=Decimal("5000"),
                    money_out=Decimal("0"),
                    transactions=1,
                ),
            ],
        )

    def test_uses_explicit_credit_and_debit_markers_without_balances(self) -> None:
        text = """State Bank of India
01/02/2025 ATM withdrawal 250.00 DR
02/02/2025 Cash deposit 1000.00 CR
"""

        statement = parse_bank_statement(text, "statement.pdf")

        self.assertEqual(statement.bank_name, "State Bank of India")
        self.assertEqual(statement.transactions_parsed, 2)
        self.assertEqual(statement.monthly_summary[0].money_in, Decimal("1000"))
        self.assertEqual(statement.monthly_summary[0].money_out, Decimal("250"))

    def test_does_not_invent_totals_for_ambiguous_transaction_rows(self) -> None:
        text = """ICICI Bank
Date Description Amount
01/02/2025 UPI transfer 250.00
"""

        statement = parse_bank_statement(text, "statement.pdf")

        self.assertEqual(statement.bank_name, "ICICI Bank")
        self.assertEqual(statement.transactions_found, 1)
        self.assertEqual(statement.transactions_parsed, 0)
        self.assertEqual(statement.monthly_summary, [])


if __name__ == "__main__":
    unittest.main()

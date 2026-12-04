import unittest

from app.core.scam_engine import inspect_message


class ScamEngineTest(unittest.TestCase):
    def test_detects_brand_impersonation_in_url(self) -> None:
        assessment = inspect_message("", urls=["https://sbi-kyc-update.example.com/login"])

        self.assertEqual(assessment.risk_level, "high")
        self.assertIn("brand_impersonation", assessment.signal_codes)
        self.assertIn("suspicious_domain", assessment.signal_codes)

    def test_does_not_flag_official_brand_domain(self) -> None:
        assessment = inspect_message("", urls=["https://retail.onlinesbi.sbi.co.in/login"])

        self.assertEqual(assessment.risk_level, "low")
        self.assertNotIn("brand_impersonation", assessment.signal_codes)

    def test_detects_common_telugu_and_kannada_scam_phrases(self) -> None:
        cases = (
            (
                "మీ ఖాతా బ్లాక్ అవుతుంది. వెంటనే OTP చెప్పండి",
                {"account_threat", "otp_pin"},
            ),
            (
                "ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗುತ್ತದೆ. ತಕ್ಷಣ OTP ನೀಡಿ",
                {"account_threat", "otp_pin"},
            ),
            (
                "యాప్ ఇన్‌స్టాల్ చేసి డబ్బు పంపండి వెంటనే",
                {"remote_access", "payment_pressure"},
            ),
            (
                "ಆ್ಯಪ್ ಸ್ಥಾಪಿಸಿ. ಈಗಲೇ ಹಣ ಕಳುಹಿಸಿ",
                {"remote_access", "payment_pressure"},
            ),
        )

        for message, expected_signals in cases:
            with self.subTest(message=message):
                assessment = inspect_message(message)

                self.assertEqual(assessment.risk_level, "high")
                self.assertTrue(expected_signals.issubset(assessment.signal_codes))


if __name__ == "__main__":
    unittest.main()

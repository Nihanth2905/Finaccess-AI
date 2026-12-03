import unittest

from app.models.schemas import ProtectRequest
from app.services.protect_service import analyze_message


class ProtectServiceTest(unittest.TestCase):
    def test_protection_results_are_localized_for_each_supported_language(self) -> None:
        expected_signals = {
            "en": "request for OTP or PIN",
            "te": "OTP లేదా PIN అడగడం",
            "kn": "OTP ಅಥವಾ PIN ಕೇಳುವುದು",
        }

        for language, expected_signal in expected_signals.items():
            with self.subTest(language=language):
                result = analyze_message(
                    ProtectRequest(
                        message="Please share your OTP now",
                        language=language,
                    )
                )

                self.assertEqual(result.risk_level, "high")
                self.assertIn(expected_signal, result.signals)
                self.assertTrue(result.disclaimer)
                if language != "en":
                    self.assertNotIn("automated check", result.disclaimer)


if __name__ == "__main__":
    unittest.main()

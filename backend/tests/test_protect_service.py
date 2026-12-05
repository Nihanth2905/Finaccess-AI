import unittest

from app.models.schemas import ProtectRequest
from app.services.protect_service import analyze_message
from app.core.language import PROTECTION_COPY


class ProtectServiceTest(unittest.TestCase):
    def test_protection_results_are_localized_for_each_supported_language(self) -> None:
        expected_signals = {
            "en": "request for OTP or PIN",
            "hi": "OTP या PIN माँगना",
            "te": "OTP లేదా PIN అడగడం",
            "kn": "OTP ಅಥವಾ PIN ಕೇಳುವುದು",
        }

        self.assertEqual(PROTECTION_COPY["en"].keys(), PROTECTION_COPY["hi"].keys())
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

import unittest
from unittest.mock import patch

from app.core.rag_engine import generate_answer, retrieve_references
from app.models.schemas import GuideRequest


class LoanDocumentAnswersTest(unittest.TestCase):
    def test_returns_matching_simple_checklist_for_each_loan_type(self) -> None:
        cases = (
            ("education loan", "Education loan documents", "examination marksheets"),
            ("car loan", "Car or vehicle loan documents", "Vehicle pro-forma invoice/price quotation"),
            ("gold loan", "Gold loan documents", "gold items to be appraised and pledged"),
            ("home loan", "Home loan documents", "sale agreement/deed"),
            ("agriculture loan", "Agriculture and crop loan documents", "land ownership, lease, or cultivation proof"),
            ("business loan", "Business loan documents", "COMMON DOCUMENTS"),
            ("personal loan", "Personal loan documents", "Common documents for a personal loan"),
        )
        for loan_type, expected_source, expected_content in cases:
            with self.subTest(loan_type=loan_type):
                request = GuideRequest(
                    question=f"What documents do I need for a {loan_type}?",
                    language="en",
                )
                answer, sources = generate_answer(request)

                self.assertEqual([source.split("|||")[0] for source in sources], [expected_source])
                self.assertIn(expected_content.casefold(), answer.casefold())
                self.assertNotIn("crop details", answer)
                self.assertNotIn("land or tenancy", answer)
                if loan_type in {"education loan", "gold loan", "home loan", "car loan", "agriculture loan"}:
                    self.assertEqual(sources, [])

    def test_document_answers_do_not_call_the_language_model(self) -> None:
        request = GuideRequest(
            question="What documents do I need for a car loan?",
            language="en",
        )
        with patch(
            "app.core.rag_engine.get_settings",
            side_effect=AssertionError("Document checklists should use reviewed local copy."),
        ):
            answer, _ = generate_answer(request)

        self.assertIn("Vehicle dealer quotation/pro-forma invoice", answer)

    def test_direct_loan_document_question_works_without_ai_key_after_prior_turns(self) -> None:
        request = GuideRequest(
            question="documents for gold loan",
            language="en",
            history=[
                {
                    "question": "What is the interest rate on a personal loan?",
                    "answer": "Rates vary by lender.",
                }
            ],
        )
        with patch("app.core.rag_engine._llm_is_configured", return_value=False):
            answer, sources = generate_answer(request)

        self.assertIn("gold ornaments or other eligible gold items to be appraised and pledged", answer)
        self.assertEqual([source.split("|||")[0] for source in sources], ["Gold loan documents"])

    def test_business_loan_answer_omits_repeated_lender_checklist_message(self) -> None:
        request = GuideRequest(
            question="What documents are required for a business loan?",
            language="en",
        )

        answer, _ = generate_answer(request)

        self.assertNotIn("Requirements vary by bank and business", answer)
        self.assertNotIn("current checklist", answer)

    def test_business_loan_checklist_is_localized_in_all_supported_languages(self) -> None:
        cases = (
            ("What documents do I need for a business loan?", "en", "Common documents"),
            ("ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ವ್ಯವಹಾರ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ"),
            ("వ్యాపార రుణం పత్రాలు", "te", "వ్యాపార రుణానికి సాధారణంగా"),
        )

        for question, language, expected_phrase in cases:
            with self.subTest(language=language):
                answer, _ = generate_answer(
                    GuideRequest(question=question, language=language)
                )

                self.assertIn(expected_phrase.casefold(), answer.casefold())
                self.assertNotIn("Requirements vary by bank and business", answer)

    def test_education_loan_answer_is_available_in_hindi_without_an_ai_provider(self) -> None:
        with patch("app.core.rag_engine._llm_is_configured", return_value=False):
            answer, sources = generate_answer(
                GuideRequest(
                    question="I want apply for education loan what documents I have submit to bank",
                    language="hi",
                )
            )

        self.assertIn("शिक्षा ऋण के लिए आम तौर पर", answer)
        self.assertNotIn("Common documents", answer)
        self.assertEqual(sources, [])

    def test_non_document_loan_question_does_not_return_document_checklist(self) -> None:
        references = retrieve_references("What is the interest rate on a car loan?", "en")

        self.assertFalse(any(entry["topic"].startswith("loan_documents_") for entry in references))

    def test_telugu_and_kannada_document_questions_match_their_loan_types(self) -> None:
        cases = (
            ("విద్యా రుణం పత్రాలు", "te", "విద్యా రుణానికి అవసరమయ్యే పత్రాలు"),
            ("ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು"),
        )
        for question, language, expected_title in cases:
            with self.subTest(language=language):
                references = retrieve_references(question, language)

                self.assertEqual([entry["title"][language] for entry in references], [expected_title])

    def test_all_loan_document_types_match_localized_questions(self) -> None:
        cases = (
            ("విద్యా రుణ పత్రాలు", "te", "విద్యా రుణానికి అవసరమయ్యే పత్రాలు"),
            ("కారు రుణ పత్రాలు", "te", "కారు లేదా వాహన రుణ పత్రాలు"),
            ("బంగారు రుణ పత్రాలు", "te", "బంగారు రుణ పత్రాలు"),
            ("గృహ రుణ పత్రాలు", "te", "గృహ రుణ పత్రాలు"),
            ("వ్యాపార రుణ పత్రాలు", "te", "వ్యాపార రుణ పత్రాలు"),
            ("వ్యక్తిగత రుణ పత్రాలు", "te", "వ్యక్తిగత రుణ పత్రాలు"),
            ("ಶಿಕ್ಷಣ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ಶಿಕ್ಷಣ ಸಾಲಕ್ಕೆ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು"),
            ("ಕಾರು ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ಕಾರು ಅಥವಾ ವಾಹನ ಸಾಲದ ದಾಖಲೆಗಳು"),
            ("ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು"),
            ("ಮನೆ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ಮನೆ ಸಾಲದ ದಾಖಲೆಗಳು"),
            ("ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು"),
            ("ವೈಯಕ್ತಿಕ ಸಾಲದ ದಾಖಲೆಗಳು", "kn", "ವೈಯಕ್ತಿಕ ಸಾಲದ ದಾಖಲೆಗಳು"),
        )

        for question, language, expected_title in cases:
            with self.subTest(language=language, question=question):
                references = retrieve_references(question, language)

                self.assertEqual(
                    [entry["title"][language] for entry in references],
                    [expected_title],
                )


if __name__ == "__main__":
    unittest.main()

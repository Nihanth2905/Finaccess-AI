import re
import unicodedata
from typing import TypedDict

from openai import OpenAI

from app.config import get_settings
from app.core.language import language_name
from app.models.schemas import GuideRequest, LanguageCode


class KnowledgeEntry(TypedDict):
    topic: str
    title: dict[LanguageCode, str]
    keywords: dict[LanguageCode, tuple[str, ...]]
    content: dict[LanguageCode, str]


# The fallback is intentionally limited to stable, general guidance. Current
# rates, eligibility, limits, and document checklists vary by lender and scheme.
KNOWLEDGE_BASE: tuple[KnowledgeEntry, ...] = (
    {
        "topic": "kcc",
        "title": {
            "en": "Farmer credit card",
            "te": "రైతు క్రెడిట్ కార్డు",
            "kn": "ರೈತ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್",
        },
        "keywords": {
            "en": ("kcc", "kisan credit card", "farmer credit card"),
            "te": ("కిసాన్ క్రెడిట్ కార్డ్", "కిసిసి", "కెసిసి", "రైతు క్రెడిట్", "రైతు కార్డు"),
            "kn": ("ಕಿಸಾನ್ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್", "ಕೆಸಿಸಿ", "ಕೆಸಿಸಿ ಕಾರ್ಡ್", "ರೈತ ಕ್ರೆಡಿಟ್", "ರೈತ ಕಾರ್ಡ್"),
        },
        "content": {
            "en": (
                "A farmer credit card is a bank credit facility for eligible farmers "
                "to meet farming and certain related needs. Ask a participating bank or "
                "cooperative about eligibility, the credit limit, permitted uses, interest, "
                "repayment dates, and any applicable interest benefit. Requirements and "
                "terms depend on the lender and current rules."
            ),
            "te": (
                "రైతు క్రెడిట్ కార్డు అర్హత ఉన్న రైతులకు వ్యవసాయం మరియు కొన్ని "
                "సంబంధిత అవసరాల కోసం బ్యాంకు ఇచ్చే రుణ సౌకర్యం. అర్హత, రుణ పరిమితి, "
                "ఏ అవసరాలకు వాడవచ్చు, వడ్డీ, చెల్లింపు తేదీలు మరియు వర్తించే వడ్డీ "
                "రాయితీ గురించి బ్యాంకు లేదా సహకార సంస్థను అడగండి. షరతులు బ్యాంకు "
                "మరియు ప్రస్తుత నిబంధనలపై ఆధారపడి ఉంటాయి."
            ),
            "kn": (
                "ರೈತ ಕ್ರೆಡಿಟ್ ಕಾರ್ಡ್ ಅರ್ಹ ರೈತರಿಗೆ ಕೃಷಿ ಮತ್ತು ಕೆಲವು ಸಂಬಂಧಿತ "
                "ಅಗತ್ಯಗಳಿಗಾಗಿ ಬ್ಯಾಂಕ್ ನೀಡುವ ಸಾಲ ಸೌಲಭ್ಯ. ಅರ್ಹತೆ, ಸಾಲದ ಮಿತಿ, ಬಳಸಬಹುದಾದ "
                "ಉದ್ದೇಶಗಳು, ಬಡ್ಡಿ, ಮರುಪಾವತಿ ದಿನಾಂಕಗಳು ಮತ್ತು ಅನ್ವಯಿಸುವ ಬಡ್ಡಿ ರಿಯಾಯಿತಿ "
                "ಬಗ್ಗೆ ಬ್ಯಾಂಕ್ ಅಥವಾ ಸಹಕಾರಿ ಸಂಸ್ಥೆಯನ್ನು ಕೇಳಿ. ಷರತ್ತುಗಳು ಬ್ಯಾಂಕ್ ಮತ್ತು "
                "ಪ್ರಸ್ತುತ ನಿಯಮಗಳ ಮೇಲೆ ಅವಲಂಬಿತವಾಗಿವೆ."
            ),
        },
    },
    {
        "topic": "crop_loan",
        "title": {
            "en": "Crop loans",
            "te": "పంట రుణాలు",
            "kn": "ಬೆಳೆ ಸಾಲಗಳು",
        },
        "keywords": {
            "en": ("crop loan", "farm loan", "agriculture loan", "seasonal loan", "cultivation loan"),
            "te": ("పంట రుణం", "పంట రుణాలు", "వ్యవసాయ రుణం", "రైతు రుణం", "సాగు రుణం"),
            "kn": ("ಬೆಳೆ ಸಾಲ", "ಬೆಳೆ ಸಾಲಗಳು", "ಕೃಷಿ ಸಾಲ", "ರೈತರ ಸಾಲ", "ಕೃಷಿ ಸಾಲಗಳು"),
        },
        "content": {
            "en": (
                "A crop loan can help cover eligible seasonal farming costs such as "
                "seeds, fertilizer, and other approved inputs. Before accepting one, ask "
                "the lender about eligible crops and costs, the approved amount, when "
                "repayment is due, interest and fees, and what happens if a crop is delayed "
                "or damaged. Do not assume every cost or crop is covered."
            ),
            "te": (
                "పంట రుణం ద్వారా విత్తనాలు, ఎరువులు మరియు అనుమతించిన ఇతర సాగు ఖర్చులకు "
                "సహాయం పొందవచ్చు. తీసుకునే ముందు అర్హమైన పంటలు, ఖర్చులు, మంజూరయ్యే "
                "మొత్తం, చెల్లింపు గడువు, వడ్డీ మరియు ఇతర ఛార్జీలు, పంట ఆలస్యమైతే లేదా "
                "నష్టపోతే ఏమవుతుందో బ్యాంకును అడగండి. ప్రతి ఖర్చు లేదా పంటకు రుణం "
                "వర్తిస్తుందని భావించవద్దు."
            ),
            "kn": (
                "ಬೆಳೆ ಸಾಲವು ಬೀಜ, ರಸಗೊಬ್ಬರ ಮತ್ತು ಅನುಮೋದಿತ ಕೃಷಿ ಒಳಿತುಗಳಂತಹ ಅರ್ಹ ಋತುಮಾನ "
                "ವೆಚ್ಚಗಳಿಗೆ ಸಹಾಯ ಮಾಡಬಹುದು. ಸಾಲ ಪಡೆಯುವ ಮೊದಲು ಅರ್ಹ ಬೆಳೆಗಳು ಮತ್ತು ವೆಚ್ಚಗಳು, "
                "ಅನುಮೋದಿತ ಮೊತ್ತ, ಮರುಪಾವತಿ ದಿನಾಂಕ, ಬಡ್ಡಿ ಮತ್ತು ಶುಲ್ಕಗಳು, ಬೆಳೆ ತಡವಾದರೆ "
                "ಅಥವಾ ಹಾನಿಯಾದರೆ ಏನಾಗುತ್ತದೆ ಎಂಬುದನ್ನು ಬ್ಯಾಂಕ್‌ನಲ್ಲಿ ಕೇಳಿ. ಪ್ರತಿಯೊಂದು "
                "ವೆಚ್ಚ ಅಥವಾ ಬೆಳೆಗೆ ಸಾಲ ಸಿಗುತ್ತದೆ ಎಂದು ಊಹಿಸಬೇಡಿ."
            ),
        },
    },
    {
        "topic": "interest",
        "title": {
            "en": "Loan interest and charges",
            "te": "రుణ వడ్డీ మరియు ఛార్జీలు",
            "kn": "ಸಾಲದ ಬಡ್ಡಿ ಮತ್ತು ಶುಲ್ಕಗಳು",
        },
        "keywords": {
            "en": ("interest rate", "interest", "loan rate", "apr", "processing fee", "charges", "emi"),
            "te": ("వడ్డీ రేటు", "వడ్డీ", "రుణ వడ్డీ", "ప్రాసెసింగ్ ఫీజు", "ఛార్జీలు", "ఈఎంఐ"),
            "kn": ("ಬಡ್ಡಿ ದರ", "ಬಡ್ಡಿ", "ಸಾಲದ ಬಡ್ಡಿ", "ಸಂಸ್ಕರಣಾ ಶುಲ್ಕ", "ಶುಲ್ಕಗಳು", "ಕಂತು"),
        },
        "content": {
            "en": (
                "There is no single interest rate for every agricultural or personal "
                "loan. The rate and any subsidy depend on the lender, loan type, eligibility, "
                "and current rules. Ask for the annual rate, whether it is fixed or variable, "
                "all fees, late-payment charges, repayment schedule, and total amount payable "
                "in writing. Compare the lender's Key Fact Statement before signing."
            ),
            "te": (
                "ప్రతి వ్యవసాయ లేదా వ్యక్తిగత రుణానికి ఒకే వడ్డీ రేటు ఉండదు. రేటు, "
                "రాయితీ ఉంటే అది కూడా, బ్యాంకు, రుణ రకం, అర్హత మరియు ప్రస్తుత నిబంధనలపై "
                "ఆధారపడి ఉంటుంది. వార్షిక వడ్డీ రేటు, అది స్థిరమా మారుతుందా, అన్ని ఫీజులు, "
                "ఆలస్య చెల్లింపు ఛార్జీలు, చెల్లింపు షెడ్యూల్ మరియు మొత్తం చెల్లించాల్సిన "
                "మొత్తాన్ని రాతపూర్వకంగా అడగండి. సంతకం చేసే ముందు Key Fact Statement "
                "పోల్చండి."
            ),
            "kn": (
                "ಎಲ್ಲಾ ಕೃಷಿ ಅಥವಾ ವೈಯಕ್ತಿಕ ಸಾಲಗಳಿಗೆ ಒಂದೇ ಬಡ್ಡಿ ದರವಿರುವುದಿಲ್ಲ. ದರ ಮತ್ತು "
                "ಯಾವುದೇ ರಿಯಾಯಿತಿ ಬ್ಯಾಂಕ್, ಸಾಲದ ಪ್ರಕಾರ, ಅರ್ಹತೆ ಮತ್ತು ಪ್ರಸ್ತುತ ನಿಯಮಗಳ ಮೇಲೆ "
                "ಅವಲಂಬಿತವಾಗಿರುತ್ತದೆ. ವಾರ್ಷಿಕ ಬಡ್ಡಿ ದರ, ಅದು ಸ್ಥಿರವೋ ಬದಲಾಗುವುದೋ, ಎಲ್ಲಾ ಶುಲ್ಕಗಳು, "
                "ತಡ ಪಾವತಿ ದಂಡ, ಮರುಪಾವತಿ ವೇಳಾಪಟ್ಟಿ ಮತ್ತು ಒಟ್ಟು ಪಾವತಿಸಬೇಕಾದ ಮೊತ್ತವನ್ನು "
                "ಬರಹದಲ್ಲಿ ಕೇಳಿ. ಸಹಿ ಮಾಡುವ ಮೊದಲು Key Fact Statement ಅನ್ನು ಹೋಲಿಸಿ."
            ),
        },
    },
    {
        "topic": "documents",
        "title": {
            "en": "Documents commonly requested for a loan",
            "te": "రుణానికి సాధారణంగా అడిగే పత్రాలు",
            "kn": "ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಕೇಳುವ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": ("documents", "document", "papers", "paperwork", "proof", "aadhaar", "pan", "land record", "passbook"),
            "te": ("పత్రాలు", "డాక్యుమెంట్లు", "ఆధార్", "పాన్", "భూమి రికార్డు", "భూమి పత్రం", "పాస్‌బుక్", "ఏ పత్రాలు"),
            "kn": ("ದಾಖಲೆಗಳು", "ದಾಖಲೆ", "ಆಧಾರ್", "ಪ್ಯಾನ್", "ಭೂ ದಾಖಲೆ", "ಭೂಮಿ ದಾಖಲೆ", "ಪಾಸ್‌ಬುಕ್", "ಯಾವ ದಾಖಲೆ"),
        },
        "content": {
            "en": (
                "For many bank loans, start with ID and address proof, proof of income, "
                "and a recent bank statement. Extra papers depend on the kind of loan. "
                "Ask your bank for its current checklist and submit documents only through "
                "an official bank channel."
            ),
            "te": (
                "చాలా బ్యాంకు రుణాలకు ముందుగా గుర్తింపు, చిరునామా రుజువు, ఆదాయ రుజువు, "
                "ఇటీవలి బ్యాంకు స్టేట్‌మెంట్ సిద్ధం చేసుకోండి. అదనపు పత్రాలు రుణ రకాన్ని బట్టి "
                "మారతాయి. మీ బ్యాంకు నుంచి ప్రస్తుత జాబితా తీసుకొని, పత్రాలను అధికారిక "
                "బ్యాంకు మార్గంలోనే సమర్పించండి."
            ),
            "kn": (
                "ಹೆಚ್ಚಿನ ಬ್ಯಾಂಕ್ ಸಾಲಗಳಿಗೆ ಮೊದಲು ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ, ಆದಾಯದ ಪುರಾವೆ "
                "ಮತ್ತು ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್ ಸಿದ್ಧಪಡಿಸಿ. ಹೆಚ್ಚುವರಿ ದಾಖಲೆಗಳು ಸಾಲದ "
                "ಪ್ರಕಾರಕ್ಕೆ ಅನುಗುಣವಾಗಿ ಬದಲಾಗುತ್ತವೆ. ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನಿಂದ ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು ಪಡೆದು, "
                "ದಾಖಲೆಗಳನ್ನು ಅಧಿಕೃತ ಬ್ಯಾಂಕ್ ಮಾರ್ಗದಲ್ಲೇ ಸಲ್ಲಿಸಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_education",
        "title": {
            "en": "Education loan documents",
            "te": "విద్యా రుణానికి అవసరమయ్యే పత్రాలు",
            "kn": "ಶಿಕ್ಷಣ ಸಾಲಕ್ಕೆ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "education loan",
                "educational loan",
                "loan for education",
                "apply for education loan",
                "apply for educational loan",
                "student loan",
                "study loan",
                "college loan",
                "education loan documents",
                "education loan papers",
                "education documents",
                "educational documents",
                "documents for education",
                "documents for student loan",
                "documents for study loan",
            ),
            "te": (
                "విద్యా రుణం",
                "విద్యా రుణానికి",
                "విద్యార్థి రుణం",
                "విద్యార్థి రుణానికి",
                "చదువు రుణం",
                "విద్యా రుణానికి పత్రాలు",
                "విద్యా",
            ),
            "kn": (
                "ಶಿಕ್ಷಣ ಸಾಲ",
                "ಶಿಕ್ಷಣ ಸಾಲಕ್ಕೆ",
                "ವಿದ್ಯಾರ್ಥಿ ಸಾಲ",
                "ವಿದ್ಯಾರ್ಥಿ ಸಾಲಕ್ಕೆ",
                "ವಿದ್ಯಾಭ್ಯಾಸ ಸಾಲ",
                "ಶಿಕ್ಷಣ ಸಾಲದ ದಾಖಲೆಗಳು",
                "ಶಿಕ್ಷಣ",
            ),
        },
        "content": {
            "en": (
                "Common documents for an education loan:\n"
                "• Student: ID and address proof, college admission letter, course fee list, "
                "and latest marksheets.\n"
                "• Parent or guardian applying with the student: ID and address proof, proof "
                "of income (such as salary slips or a tax return), and a recent bank statement.\n"
                "• Property papers only if the bank asks for security.\n\n"
                "This is a simple starting list. Ask your bank for its current checklist."
            ),
            "te": (
                "విద్యా రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• విద్యార్థి: గుర్తింపు, చిరునామా రుజువు, కాలేజీ ప్రవేశ లేఖ, ఫీజుల జాబితా, "
                "తాజా మార్కుల పత్రాలు.\n"
                "• విద్యార్థితో కలిసి దరఖాస్తు చేసే తల్లిదండ్రులు లేదా సంరక్షకులు: గుర్తింపు, "
                "చిరునామా రుజువు, ఆదాయ రుజువు (జీతపు స్లిప్‌లు లేదా పన్ను రిటర్న్), "
                "ఇటీవలి బ్యాంకు స్టేట్‌మెంట్.\n"
                "• బ్యాంకు భద్రత కోసం అడిగితేనే ఆస్తి పత్రాలు.\n\n"
                "ఇది ప్రారంభానికి సరళమైన జాబితా. మీ బ్యాంకు నుంచి ప్రస్తుత పత్రాల జాబితా అడగండి."
            ),
            "kn": (
                "ಶಿಕ್ಷಣ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ವಿದ್ಯಾರ್ಥಿ: ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ, ಕಾಲೇಜಿನ ಪ್ರವೇಶ ಪತ್ರ, ಶುಲ್ಕದ ಪಟ್ಟಿ, "
                "ಇತ್ತೀಚಿನ ಅಂಕಪಟ್ಟಿಗಳು.\n"
                "• ವಿದ್ಯಾರ್ಥಿಯೊಂದಿಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಪೋಷಕರು ಅಥವಾ ಪಾಲಕರು: ಗುರುತು ಮತ್ತು "
                "ವಿಳಾಸದ ಪುರಾವೆ, ಆದಾಯದ ಪುರಾವೆ (ಉದಾಹರಣೆಗೆ ಸಂಬಳದ ಚೀಟಿ ಅಥವಾ ತೆರಿಗೆ ರಿಟರ್ನ್), "
                "ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್.\n"
                "• ಬ್ಯಾಂಕ್ ಭದ್ರತೆ ಕೇಳಿದರೆ ಮಾತ್ರ ಆಸ್ತಿ ದಾಖಲೆಗಳು.\n\n"
                "ಇದು ಆರಂಭಕ್ಕೆ ಸರಳ ಪಟ್ಟಿ. ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನಿಂದ ಇತ್ತೀಚಿನ ದಾಖಲೆಗಳ ಪಟ್ಟಿಯನ್ನು ಕೇಳಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_vehicle",
        "title": {
            "en": "Car or vehicle loan documents",
            "te": "కారు లేదా వాహన రుణ పత్రాలు",
            "kn": "ಕಾರು ಅಥವಾ ವಾಹನ ಸಾಲದ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "car loan", "auto loan", "vehicle loan", "motorcycle loan",
                "two wheeler loan", "car loan documents", "vehicle loan documents",
                "documents for car loan", "papers for car loan", "documents for vehicle loan",
            ),
            "te": (
                "కారు రుణం", "వాహన రుణం", "కారు లోన్", "వాహన లోన్",
                "కారు రుణ పత్రాలు", "వాహన రుణ పత్రాలు",
            ),
            "kn": (
                "ಕಾರು ಸಾಲ", "ವಾಹನ ಸಾಲ", "ಕಾರು ಲೋನ್", "ವಾಹನ ಲೋನ್",
                "ಕಾರು ಸಾಲದ ದಾಖಲೆಗಳು", "ವಾಹನ ಸಾಲದ ದಾಖಲೆಗಳು",
            ),
        },
        "content": {
            "en": (
                "Common documents for a car or vehicle loan:\n"
                "• ID and address proof.\n"
                "• Proof of income (salary slips, or a recent tax return if self-employed).\n"
                "• A recent bank statement.\n"
                "• The dealer's written price quote for the vehicle.\n"
                "• For a used vehicle, the bank may also ask for the seller's and vehicle's papers.\n\n"
                "The list can vary by lender. Ask your bank for its current checklist."
            ),
            "te": (
                "కారు లేదా వాహన రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• గుర్తింపు, చిరునామా రుజువు.\n"
                "• ఆదాయ రుజువు (జీతపు స్లిప్‌లు లేదా స్వయం ఉపాధి వారికి ఇటీవలి పన్ను రిటర్న్).\n"
                "• ఇటీవలి బ్యాంకు స్టేట్‌మెంట్.\n"
                "• డీలర్ ఇచ్చిన వాహనం ధర అంచనా.\n"
                "• వాడిన వాహనం అయితే, విక్రేత మరియు వాహన పత్రాలను కూడా బ్యాంకు అడగవచ్చు.\n\n"
                "బ్యాంకును బట్టి జాబితా మారుతుంది. ప్రస్తుత జాబితాను మీ బ్యాంకును అడగండి."
            ),
            "kn": (
                "ಕಾರು ಅಥವಾ ವಾಹನ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ.\n"
                "• ಆದಾಯದ ಪುರಾವೆ (ಸಂಬಳದ ಚೀಟಿ ಅಥವಾ ಸ್ವಂತ ಉದ್ಯೋಗಿಗಳಿಗೆ ಇತ್ತೀಚಿನ ತೆರಿಗೆ ರಿಟರ್ನ್).\n"
                "• ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್.\n"
                "• ಡೀಲರ್ ನೀಡಿದ ವಾಹನದ ಬೆಲೆ ಉಲ್ಲೇಖ.\n"
                "• ಹಳೆಯ ವಾಹನವಾದರೆ, ಮಾರಾಟಗಾರ ಮತ್ತು ವಾಹನದ ದಾಖಲೆಗಳನ್ನು ಬ್ಯಾಂಕ್ ಕೇಳಬಹುದು.\n\n"
                "ಬ್ಯಾಂಕ್‌ಗೆ ಅನುಗುಣವಾಗಿ ಪಟ್ಟಿ ಬದಲಾಗಬಹುದು. ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನಿಂದ ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು ಕೇಳಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_gold",
        "title": {
            "en": "Gold loan documents",
            "te": "బంగారు రుణ పత్రాలు",
            "kn": "ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "gold loan", "loan against gold", "gold jewellery loan",
                "gold jewelry loan", "gold loan documents", "documents for gold loan",
                "papers for gold loan",
            ),
            "te": (
                "బంగారు రుణం", "బంగారం పై రుణం", "బంగారం మీద రుణం", "గోల్డ్ లోన్",
                "బంగారు రుణ పత్రాలు",
            ),
            "kn": (
                "ಚಿನ್ನದ ಸಾಲ", "ಚಿನ್ನದ ಮೇಲೆ ಸಾಲ", "ಚಿನ್ನದ ಸಾಲದ ದಾಖಲೆಗಳು",
                "ಗೋಲ್ಡ್ ಲೋನ್",
            ),
        },
        "content": {
            "en": (
                "Common documents for a gold loan:\n"
                "• ID and address proof.\n"
                "• The gold you want to pledge, so the bank can check it.\n"
                "• Bank account details for receiving the loan.\n\n"
                "The lender may ask for something else. Check its current list before visiting."
            ),
            "te": (
                "బంగారు రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• గుర్తింపు, చిరునామా రుజువు.\n"
                "• బ్యాంకు పరిశీలన కోసం తాకట్టు పెట్టే బంగారం.\n"
                "• రుణం జమ కావడానికి బ్యాంకు ఖాతా వివరాలు.\n\n"
                "బ్యాంకు మరికొన్ని పత్రాలు అడగవచ్చు. వెళ్లే ముందు ప్రస్తుత జాబితాను అడగండి."
            ),
            "kn": (
                "ಚಿನ್ನದ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ.\n"
                "• ಬ್ಯಾಂಕ್ ಪರಿಶೀಲಿಸಲು ಸಾಲಕ್ಕೆ ಅಡವಿಡುವ ಚಿನ್ನ.\n"
                "• ಸಾಲದ ಹಣ ಜಮೆಯಾಗಲು ಬ್ಯಾಂಕ್ ಖಾತೆಯ ವಿವರಗಳು.\n\n"
                "ಬ್ಯಾಂಕ್ ಬೇರೆ ದಾಖಲೆಗಳನ್ನು ಕೇಳಬಹುದು. ಹೋಗುವ ಮೊದಲು ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು ಕೇಳಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_home",
        "title": {
            "en": "Home loan documents",
            "te": "గృహ రుణ పత్రాలు",
            "kn": "ಮನೆ ಸಾಲದ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "home loan", "housing loan", "mortgage loan", "home loan documents",
                "documents for home loan", "papers for home loan",
            ),
            "te": (
                "గృహ రుణం", "ఇంటి రుణం", "హౌసింగ్ లోన్", "గృహ రుణ పత్రాలు",
                "ఇంటి రుణ పత్రాలు",
            ),
            "kn": ("ಗೃಹ ಸಾಲ", "ಮನೆ ಸಾಲ", "ಹೌಸಿಂಗ್ ಸಾಲ", "ಮನೆ ಸಾಲದ ದಾಖಲೆಗಳು"),
        },
        "content": {
            "en": (
                "Common documents for a home loan:\n"
                "• ID and address proof.\n"
                "• Proof of income (salary slips, or recent tax returns if self-employed).\n"
                "• Recent bank statements.\n"
                "• Papers for the house or land, such as the sale agreement and ownership papers.\n"
                "• If applying with someone else, their ID and income proof too.\n\n"
                "The bank checks the property papers and may ask for more. Get its current checklist."
            ),
            "te": (
                "గృహ రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• గుర్తింపు, చిరునామా రుజువు.\n"
                "• ఆదాయ రుజువు (జీతపు స్లిప్‌లు లేదా స్వయం ఉపాధి వారికి ఇటీవలి పన్ను రిటర్నులు).\n"
                "• ఇటీవలి బ్యాంకు స్టేట్‌మెంట్లు.\n"
                "• ఇల్లు లేదా స్థల పత్రాలు, ఉదాహరణకు అమ్మకపు ఒప్పందం, యాజమాన్య పత్రాలు.\n"
                "• మరొకరితో కలిసి దరఖాస్తు చేస్తే, వారి గుర్తింపు, ఆదాయ రుజువు కూడా.\n\n"
                "బ్యాంకు ఆస్తి పత్రాలను పరిశీలించి మరిన్ని అడగవచ్చు. ప్రస్తుత జాబితాను తీసుకోండి."
            ),
            "kn": (
                "ಮನೆ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ.\n"
                "• ಆದಾಯದ ಪುರಾವೆ (ಸಂಬಳದ ಚೀಟಿ ಅಥವಾ ಸ್ವಂತ ಉದ್ಯೋಗಿಗಳಿಗೆ ಇತ್ತೀಚಿನ ತೆರಿಗೆ ರಿಟರ್ನ್).\n"
                "• ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ಗಳು.\n"
                "• ಮನೆ ಅಥವಾ ಜಮೀನಿನ ದಾಖಲೆಗಳು, ಉದಾಹರಣೆಗೆ ಮಾರಾಟ ಒಪ್ಪಂದ ಮತ್ತು ಮಾಲೀಕತ್ವದ ದಾಖಲೆ.\n"
                "• ಮತ್ತೊಬ್ಬರೊಂದಿಗೆ ಅರ್ಜಿ ಸಲ್ಲಿಸಿದರೆ, ಅವರ ಗುರುತು ಮತ್ತು ಆದಾಯದ ಪುರಾವೆಯೂ ಬೇಕು.\n\n"
                "ಬ್ಯಾಂಕ್ ಆಸ್ತಿ ದಾಖಲೆಗಳನ್ನು ಪರಿಶೀಲಿಸಿ ಇನ್ನಷ್ಟು ಕೇಳಬಹುದು. ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು ಪಡೆಯಿರಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_business",
        "title": {
            "en": "Business loan documents",
            "te": "వ్యాపార రుణ పత్రాలు",
            "kn": "ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "business loan", "small business loan", "msme loan", "startup loan",
                "shop loan", "business loan documents", "documents for business loan",
                "papers for business loan",
            ),
            "te": (
                "వ్యాపార రుణం", "చిన్న వ్యాపార రుణం", "ఎంఎస్ఎంఇ రుణం", "దుకాణం రుణం",
                "వ్యాపార రుణ పత్రాలు", "చిన్న వ్యాపార రుణ పత్రాలు",
            ),
            "kn": (
                "ವ್ಯವಹಾರ ಸಾಲ", "ಸಣ್ಣ ವ್ಯವಹಾರ ಸಾಲ", "ಎಂಎಸ್ಎಂಇ ಸಾಲ", "ಅಂಗಡಿ ಸಾಲ",
                "ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು", "ಸಣ್ಣ ವ್ಯವಹಾರ ಸಾಲದ ದಾಖಲೆಗಳು",
            ),
        },
        "content": {
            "en": (
                "Common documents for a business loan:\n"
                "• ID and address proof.\n"
                "• Recent bank statements and proof of business income, such as sales records "
                "or a tax return.\n"
                "• Business registration or GST papers, if the business has them.\n"
                "• A short note explaining what the loan is for.\n"
                "• Property papers only if offering property as security."
            ),
            "te": (
                "వ్యాపార రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• గుర్తింపు, చిరునామా రుజువు.\n"
                "• ఇటీవలి బ్యాంకు స్టేట్‌మెంట్లు, అమ్మకాల వివరాలు లేదా పన్ను రిటర్న్ వంటి "
                "వ్యాపార ఆదాయ రుజువు.\n"
                "• వ్యాపార నమోదు లేదా GST పత్రాలు ఉంటే.\n"
                "• రుణం ఎందుకు కావాలో చిన్న వివరణ.\n"
                "• ఆస్తిని భద్రతగా ఇస్తే మాత్రమే ఆస్తి పత్రాలు."
            ),
            "kn": (
                "ವ್ಯವಹಾರ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ.\n"
                "• ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ಗಳು ಮತ್ತು ಮಾರಾಟದ ವಿವರ ಅಥವಾ ತೆರಿಗೆ ರಿಟರ್ನ್‌ನಂತಹ "
                "ವ್ಯವಹಾರದ ಆದಾಯದ ಪುರಾವೆ.\n"
                "• ಇದ್ದರೆ ವ್ಯವಹಾರ ನೋಂದಣಿ ಅಥವಾ GST ದಾಖಲೆಗಳು.\n"
                "• ಸಾಲ ಏಕೆ ಬೇಕು ಎಂಬುದರ ಚಿಕ್ಕ ವಿವರಣೆ.\n"
                "• ಆಸ್ತಿಯನ್ನು ಭದ್ರತೆಯಾಗಿ ನೀಡಿದರೆ ಮಾತ್ರ ಆಸ್ತಿ ದಾಖಲೆಗಳು."
            ),
        },
    },
    {
        "topic": "loan_documents_personal",
        "title": {
            "en": "Personal loan documents",
            "te": "వ్యక్తిగత రుణ పత్రాలు",
            "kn": "ವೈಯಕ್ತಿಕ ಸಾಲದ ದಾಖಲೆಗಳು",
        },
        "keywords": {
            "en": (
                "personal loan", "personal loan documents", "documents for personal loan",
                "papers for personal loan",
            ),
            "te": ("వ్యక్తిగత రుణం", "వ్యక్తిగత రుణ పత్రాలు"),
            "kn": ("ವೈಯಕ್ತಿಕ ಸಾಲ", "ವೈಯಕ್ತಿಕ ಸಾಲದ ದಾಖಲೆಗಳು"),
        },
        "content": {
            "en": (
                "Common documents for a personal loan:\n"
                "• ID and address proof.\n"
                "• Proof of income (salary slips, or a recent tax return if self-employed).\n"
                "• Recent bank statements.\n"
                "• Work or business details.\n\n"
                "The bank may ask for a co-applicant's papers or other documents. Ask for its "
                "current checklist."
            ),
            "te": (
                "వ్యక్తిగత రుణానికి సాధారణంగా కావాల్సిన పత్రాలు:\n"
                "• గుర్తింపు, చిరునామా రుజువు.\n"
                "• ఆదాయ రుజువు (జీతపు స్లిప్‌లు లేదా స్వయం ఉపాధి వారికి ఇటీవలి పన్ను రిటర్న్).\n"
                "• ఇటీవలి బ్యాంకు స్టేట్‌మెంట్లు.\n"
                "• ఉద్యోగం లేదా వ్యాపార వివరాలు.\n\n"
                "బ్యాంకు సహ-దరఖాస్తుదారుడి పత్రాలు లేదా మరికొన్ని పత్రాలు అడగవచ్చు. ప్రస్తుత జాబితాను అడగండి."
            ),
            "kn": (
                "ವೈಯಕ್ತಿಕ ಸಾಲಕ್ಕೆ ಸಾಮಾನ್ಯವಾಗಿ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n"
                "• ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ.\n"
                "• ಆದಾಯದ ಪುರಾವೆ (ಸಂಬಳದ ಚೀಟಿ ಅಥವಾ ಸ್ವಂತ ಉದ್ಯೋಗಿಗಳಿಗೆ ಇತ್ತೀಚಿನ ತೆರಿಗೆ ರಿಟರ್ನ್).\n"
                "• ಇತ್ತೀಚಿನ ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್‌ಮೆಂಟ್‌ಗಳು.\n"
                "• ಕೆಲಸ ಅಥವಾ ವ್ಯವಹಾರದ ವಿವರಗಳು.\n\n"
                "ಬ್ಯಾಂಕ್ ಸಹ-ಅರ್ಜಿದಾರರ ದಾಖಲೆಗಳು ಅಥವಾ ಇತರ ದಾಖಲೆಗಳನ್ನು ಕೇಳಬಹುದು. ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು ಕೇಳಿ."
            ),
        },
    },
    {
        "topic": "safe_borrowing",
        "title": {
            "en": "Borrowing safely",
            "te": "సురక్షితంగా రుణం తీసుకోవడం",
            "kn": "ಸುರಕ್ಷಿತವಾಗಿ ಸಾಲ ಪಡೆಯುವುದು",
        },
        "keywords": {
            "en": ("loan", "borrow", "repayment", "repay", "key fact statement", "lender"),
            "te": ("రుణం", "అప్పు", "తిరిగి చెల్లింపు", "చెల్లింపు", "బ్యాంకు"),
            "kn": ("ಸಾಲ", "ಸಾಲ ಪಡೆಯ", "ಮರುಪಾವತಿ", "ಪಾವತಿ", "ಬ್ಯಾಂಕ್"),
        },
        "content": {
            "en": (
                "Before borrowing, compare the amount received with the total amount "
                "you will repay. Check the annual interest rate, fees, repayment dates, "
                "late charges, and whether the rate can change. Ask questions and get the "
                "terms in writing; never sign a blank form. Use the bank's official contact "
                "details if anything is unclear."
            ),
            "te": (
                "రుణం తీసుకునే ముందు చేతికి వచ్చే మొత్తాన్ని, తిరిగి చెల్లించాల్సిన మొత్తం "
                "తో పోల్చండి. వార్షిక వడ్డీ, ఫీజులు, చెల్లింపు తేదీలు, ఆలస్య ఛార్జీలు మరియు "
                "వడ్డీ మారుతుందా లేదా చూడండి. సందేహాలు అడిగి షరతులను రాతపూర్వకంగా "
                "తీసుకోండి; ఖాళీ ఫారంపై ఎప్పుడూ సంతకం చేయకండి. స్పష్టత కోసం బ్యాంకు "
                "అధికారిక సంప్రదింపు వివరాలనే ఉపయోగించండి."
            ),
            "kn": (
                "ಸಾಲ ಪಡೆಯುವ ಮೊದಲು ಕೈಗೆ ಸಿಗುವ ಮೊತ್ತವನ್ನು ನೀವು ಮರುಪಾವತಿಸಬೇಕಾದ ಒಟ್ಟು "
                "ಮೊತ್ತದೊಂದಿಗೆ ಹೋಲಿಸಿ. ವಾರ್ಷಿಕ ಬಡ್ಡಿ, ಶುಲ್ಕಗಳು, ಪಾವತಿ ದಿನಾಂಕಗಳು, ತಡ ಪಾವತಿ "
                "ದಂಡ ಮತ್ತು ಬಡ್ಡಿ ಬದಲಾಗಬಹುದೇ ಎಂದು ಪರಿಶೀಲಿಸಿ. ಪ್ರಶ್ನೆಗಳನ್ನು ಕೇಳಿ ಮತ್ತು ಷರತ್ತುಗಳನ್ನು "
                "ಬರಹದಲ್ಲಿ ಪಡೆಯಿರಿ; ಖಾಲಿ ಫಾರ್ಮ್‌ಗೆ ಎಂದಿಗೂ ಸಹಿ ಮಾಡಬೇಡಿ. ಸ್ಪಷ್ಟತೆಗಾಗಿ ಬ್ಯಾಂಕ್‌ನ "
                "ಅಧಿಕೃತ ಸಂಪರ್ಕ ವಿವರಗಳನ್ನು ಬಳಸಿ."
            ),
        },
    },
)

NO_MATCH_ANSWER: dict[LanguageCode, str] = {
    "en": (
        "I can help with common document lists for education, car or vehicle, gold, home, "
        "business, and personal loans; crop loans; loan charges; and safe borrowing. Ask "
        "about one topic. Requirements vary by lender, so confirm the current list with "
        "your bank."
    ),
    "te": (
        "విద్యా, కారు లేదా వాహన, బంగారు, గృహ, వ్యాపార, వ్యక్తిగత రుణాల సాధారణ పత్రాల "
        "జాబితాలు, పంట రుణాలు, రుణ ఛార్జీలు, సురక్షిత రుణాలపై సహాయం చేయగలను. ఒక అంశం "
        "గురించి అడగండి. అవసరాలు బ్యాంకును బట్టి మారుతాయి; ప్రస్తుత జాబితాను మీ బ్యాంకుతో "
        "నిర్ధారించండి."
    ),
    "kn": (
        "ಶಿಕ್ಷಣ, ಕಾರು ಅಥವಾ ವಾಹನ, ಚಿನ್ನ, ಮನೆ, ವ್ಯವಹಾರ ಮತ್ತು ವೈಯಕ್ತಿಕ ಸಾಲಗಳ ಸಾಮಾನ್ಯ "
        "ದಾಖಲೆಗಳ ಪಟ್ಟಿ, ಬೆಳೆ ಸಾಲ, ಸಾಲದ ಶುಲ್ಕಗಳು ಮತ್ತು ಸುರಕ್ಷಿತ ಸಾಲದ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಹುದು. "
        "ಒಂದು ವಿಷಯ ಕೇಳಿ. ಅಗತ್ಯಗಳು ಬ್ಯಾಂಕ್‌ಗೆ ಅನುಗುಣವಾಗಿ ಬದಲಾಗುತ್ತವೆ; ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು "
        "ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನಿಂದ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."
    ),
}

DISCLAIMER: dict[LanguageCode, str] = {
    "en": "General guidance only. Rates, eligibility, and required documents vary; confirm current details with your bank or an official government source.",
    "te": "ఇది సాధారణ మార్గదర్శకం మాత్రమే. వడ్డీ, అర్హత, అవసరమైన పత్రాలు మారవచ్చు; ప్రస్తుత వివరాలను మీ బ్యాంకు లేదా అధికారిక ప్రభుత్వ వనరుతో నిర్ధారించండి.",
    "kn": "ಇದು ಸಾಮಾನ್ಯ ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ. ಬಡ್ಡಿ, ಅರ್ಹತೆ ಮತ್ತು ಅಗತ್ಯ ದಾಖಲೆಗಳು ಬದಲಾಗಬಹುದು; ಪ್ರಸ್ತುತ ವಿವರಗಳನ್ನು ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಅಥವಾ ಅಧಿಕೃತ ಸರ್ಕಾರಿ ಮೂಲದಿಂದ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
}


def _normalize(text: str) -> str:
    """Normalize punctuation/spacing while retaining Telugu and Kannada letters."""
    normalized = text.casefold()
    characters = (
        character
        if character.isspace() or unicodedata.category(character)[0] in {"L", "M", "N"}
        else " "
        for character in normalized
    )
    return re.sub(r"\s+", " ", "".join(characters)).strip()


def _keywords_for_language(
    entry: KnowledgeEntry,
    language: LanguageCode,
) -> tuple[str, ...]:
    language_keywords = entry["keywords"][language]
    if language == "en":
        return language_keywords
    return language_keywords + entry["keywords"]["en"]


def retrieve_references(question: str, language: LanguageCode, limit: int = 2) -> list[KnowledgeEntry]:
    """Rank the starter knowledge base using multilingual phrase and term matches."""
    normalized_question = f" {_normalize(question)} "
    question_terms = set(normalized_question.split())
    document_terms = {
        "document",
        "documents",
        "doc",
        "docs",
        "paper",
        "papers",
        "paperwork",
        "పత్రాలు",
        "పత్రం",
        "డాక్యుమెంట్లు",
        "ದಾಖಲೆ",
        "ದಾಖಲೆಗಳು",
    }
    if question_terms.intersection(document_terms):
        loan_document_matches: list[tuple[int, KnowledgeEntry]] = []
        for entry in KNOWLEDGE_BASE:
            if not entry["topic"].startswith("loan_documents_"):
                continue

            match_score = 0
            for keyword in _keywords_for_language(entry, language):
                normalized_keyword = _normalize(keyword)
                if normalized_keyword and f" {normalized_keyword} " in normalized_question:
                    match_score = max(match_score, len(normalized_keyword.split()))
            if match_score:
                loan_document_matches.append((match_score, entry))

        if loan_document_matches:
            best_score = max(score for score, _ in loan_document_matches)
            return [
                entry for score, entry in loan_document_matches
                if score == best_score
            ]

    ranked: list[tuple[int, KnowledgeEntry]] = []
    for entry in KNOWLEDGE_BASE:
        if entry["topic"].startswith("loan_documents_"):
            continue

        score = 0
        keywords = _keywords_for_language(entry, language)
        for keyword in keywords:
            normalized_keyword = _normalize(keyword)
            if normalized_keyword and f" {normalized_keyword} " in normalized_question:
                score = max(score, len(normalized_keyword.split()) * 2)

        # Add small term-overlap signals to catch natural variations without
        # allowing generic words such as "loan" to outrank a specific topic.
        keyword_terms = {
            term
            for keyword in keywords
            for term in _normalize(keyword).split()
            if len(term) > 2
        }
        score += len(question_terms & keyword_terms)
        if score:
            ranked.append((score, entry))

    ranked.sort(key=lambda result: result[0], reverse=True)
    return [entry for _, entry in ranked[:limit]]


def fallback_answer(
    request: GuideRequest,
    references: list[KnowledgeEntry] | None = None,
) -> tuple[str, list[str]]:
    """Return a direct, no-network answer in the selected UI language."""
    matched = references if references is not None else retrieve_references(request.question, request.language)
    if not matched:
        return NO_MATCH_ANSWER[request.language], []

    answer = "\n\n".join(entry["content"][request.language] for entry in matched)
    titles = [entry["title"][request.language] for entry in matched]
    return answer, titles


def _llm_is_configured() -> bool:
    settings = get_settings()
    if settings.llm_provider == "local":
        return bool(settings.llm_base_url)
    return bool(settings.llm_api_key)


def generate_answer(request: GuideRequest) -> tuple[str, list[str]]:
    """Use multilingual retrieval; answer from local knowledge if no LLM is configured."""
    references = retrieve_references(request.question, request.language)
    if references and all(
        entry["topic"].startswith("loan_documents_") for entry in references
    ):
        return fallback_answer(request, references)

    settings = get_settings()
    if not _llm_is_configured():
        return fallback_answer(request, references)

    client_options: dict[str, str | float | int] = {
        "api_key": settings.llm_api_key or "local",
        "timeout": 20.0,
        "max_retries": 1,
    }
    if settings.llm_base_url:
        client_options["base_url"] = settings.llm_base_url
    elif settings.llm_provider == "groq":
        client_options["base_url"] = "https://api.groq.com/openai/v1"
    client = OpenAI(**client_options)

    context = "\n\n".join(
        f"{entry['title'][request.language]}: {entry['content'][request.language]}"
        for entry in references
    )
    if not context:
        # Do not let an external model invent an answer outside the reviewed corpus.
        return fallback_answer(request, references)

    completion = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful financial information guide. Reply only in "
                    f"{language_name(request.language)} using simple language. Answer "
                    "only from the reference material below; do not invent rates, "
                    "eligibility, scheme rules, or document requirements. Say when "
                    "details depend on the lender and recommend checking with an "
                    "official bank or government source.\n\n"
                    f"Reference material:\n{context}"
                ),
            },
            {"role": "user", "content": request.question},
        ],
        temperature=0.2,
    )
    answer = completion.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("The configured language model returned an empty answer.")
    return answer.strip(), [entry["title"][request.language] for entry in references]

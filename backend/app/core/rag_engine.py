import re
import unicodedata
from typing import NotRequired, TypedDict

from openai import OpenAI

from app.config import get_settings
from app.core.language import language_name
from app.core.loan_document_translations import LOAN_DOCUMENT_TRANSLATIONS
from app.models.schemas import GuideRequest, LanguageCode


class KnowledgeEntry(TypedDict):
    topic: str
    title: dict[LanguageCode, str]
    keywords: dict[LanguageCode, tuple[str, ...]]
    content: dict[LanguageCode, str]
    source_url: NotRequired[str]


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
        "topic": "bank_services",
        "title": {
            "en": "Common bank account services",
            "te": "సాధారణ బ్యాంకు ఖాతా సేవలు",
            "kn": "ಸಾಮಾನ್ಯ ಬ್ಯಾಂಕ್ ಖಾತೆ ಸೇವೆಗಳು",
        },
        "keywords": {
            "en": (
                "check bank balance", "check account balance", "account balance", "mini statement",
                "bank statement", "download bank statement", "update mobile number", "change registered mobile",
                "update bank kyc", "update address in bank", "lost debit card", "block debit card",
                "lost atm card", "unauthorized bank transaction", "bank account services",
            ),
            "te": (
                "బ్యాంకు బ్యాలెన్స్", "ఖాతా బ్యాలెన్స్", "బ్యాంకు స్టేట్‌మెంట్", "మొబైల్ నంబర్ మార్చు",
                "బ్యాంకు kyc అప్డేట్", "చిరునామా మార్చు", "డెబిట్ కార్డు పోయింది", "కార్డు బ్లాక్",
            ),
            "kn": (
                "ಬ್ಯಾಂಕ್ ಬ್ಯಾಲೆನ್ಸ್", "ಖಾತೆ ಬ್ಯಾಲೆನ್ಸ್", "ಬ್ಯಾಂಕ್ ಸ್ಟೇಟ್ಮೆಂಟ್", "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ ಬದಲಿಸಿ",
                "ಬ್ಯಾಂಕ್ kyc ನವೀಕರಿಸಿ", "ವಿಳಾಸ ಬದಲಿಸಿ", "ಡೆಬಿಟ್ ಕಾರ್ಡ್ ಕಳೆದುಹೋಯಿತು", "ಕಾರ್ಡ್ ಬ್ಲಾಕ್",
            ),
        },
        "content": {
            "en": (
                "For common bank-account requests:\n"
                "• Check balance or download a statement using your bank's official mobile app or net banking; a passbook, ATM, or branch may also provide these services.\n"
                "• To change a registered mobile number/address or update KYC, use the bank's official app if supported or contact/visit the branch. The bank may require identity and address proof.\n"
                "• If a debit card is lost or you see a transaction you did not make, block the card and report it immediately through the bank's official app, verified customer-care channel, or branch.\n"
                "Never share your PIN, password, or OTP. Steps differ by bank; name your bank and the service for bank-specific guidance."
            ),
            "te": (
                "సాధారణ బ్యాంకు ఖాతా అభ్యర్థనల కోసం:\n"
                "• బ్యాలెన్స్ చూడటానికి లేదా స్టేట్‌మెంట్ డౌన్‌లోడ్ చేయడానికి మీ బ్యాంకు అధికారిక మొబైల్ యాప్/నెట్ బ్యాంకింగ్ ఉపయోగించండి; పాస్‌బుక్, ATM లేదా శాఖలో కూడా ఈ సేవలు ఉండవచ్చు.\n"
                "• నమోదైన మొబైల్ నంబర్/చిరునామా మార్చడానికి లేదా KYC నవీకరించడానికి, సౌకర్యం ఉంటే అధికారిక యాప్ ఉపయోగించండి లేదా శాఖను సంప్రదించండి. గుర్తింపు, చిరునామా రుజువు అడగవచ్చు.\n"
                "• డెబిట్ కార్డు పోయినా లేదా మీరు చేయని లావాదేవీ కనిపించినా, అధికారిక యాప్/ధృవీకరించిన కస్టమర్ కేర్/శాఖ ద్వారా వెంటనే కార్డును బ్లాక్ చేసి ఫిర్యాదు చేయండి.\n"
                "PIN, పాస్‌వర్డ్ లేదా OTP ఎవరితోనూ పంచుకోకండి. విధానం బ్యాంకును బట్టి మారుతుంది; మీ బ్యాంకు పేరు, సేవను చెబితే మరింత నిర్దిష్టంగా సహాయం చేస్తాను."
            ),
            "kn": (
                "ಸಾಮಾನ್ಯ ಬ್ಯಾಂಕ್ ಖಾತೆ ವಿನಂತಿಗಳಿಗಾಗಿ:\n"
                "• ಬ್ಯಾಲೆನ್ಸ್ ನೋಡಲು ಅಥವಾ ಸ್ಟೇಟ್ಮೆಂಟ್ ಡೌನ್‌ಲೋಡ್ ಮಾಡಲು ಬ್ಯಾಂಕಿನ ಅಧಿಕೃತ ಮೊಬೈಲ್ ಆಪ್/ನೆಟ್ ಬ್ಯಾಂಕಿಂಗ್ ಬಳಸಿ; ಪಾಸ್‌ಬುಕ್, ATM ಅಥವಾ ಶಾಖೆಯಲ್ಲಿಯೂ ಈ ಸೇವೆಗಳು ಇರಬಹುದು.\n"
                "• ನೋಂದಾಯಿತ ಮೊಬೈಲ್ ಸಂಖ್ಯೆ/ವಿಳಾಸ ಬದಲಿಸಲು ಅಥವಾ KYC ನವೀಕರಿಸಲು, ಲಭ್ಯವಿದ್ದರೆ ಅಧಿಕೃತ ಆಪ್ ಬಳಸಿ ಅಥವಾ ಶಾಖೆಯನ್ನು ಸಂಪರ್ಕಿಸಿ. ಗುರುತು ಮತ್ತು ವಿಳಾಸದ ಪುರಾವೆ ಕೇಳಬಹುದು.\n"
                "• ಡೆಬಿಟ್ ಕಾರ್ಡ್ ಕಳೆದುಹೋದರೆ ಅಥವಾ ನೀವು ಮಾಡದ ವ್ಯವಹಾರ ಕಂಡರೆ, ಅಧಿಕೃತ ಆಪ್/ಪರಿಶೀಲಿಸಿದ ಗ್ರಾಹಕ ಸೇವೆ/ಶಾಖೆಯ ಮೂಲಕ ತಕ್ಷಣ ಕಾರ್ಡ್ ಬ್ಲಾಕ್ ಮಾಡಿ ವರದಿ ಮಾಡಿ.\n"
                "PIN, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ OTP ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಕ್ರಮಗಳು ಬ್ಯಾಂಕಿಗೆ ಅನುಗುಣವಾಗಿ ಬದಲಾಗುತ್ತವೆ; ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಮತ್ತು ಸೇವೆಯ ಹೆಸರನ್ನು ತಿಳಿಸಿದರೆ ನಿರ್ದಿಷ್ಟವಾಗಿ ಸಹಾಯ ಮಾಡುತ್ತೇನೆ."
            ),
        },
    },
    {
        "topic": "loan_documents_agriculture",
        "title": {
            "en": "Agriculture and crop loan documents",
            "te": "Agriculture and crop loan documents (Telugu)",
            "kn": "Agriculture and crop loan documents (Kannada)",
        },
        "keywords": {
            "en": (
                "agriculture loan", "agricultural loan", "farm loan", "crop loan", "kcc",
                "kisan credit card", "agriculture loan documents", "crop loan documents",
                "documents for farmer loan", "documents for kcc",
            ),
            "te": (),
            "kn": (),
        },
        "content": {
            "en": (
                "• Completed agriculture/crop loan application.\n"
                "• Applicant identity and address proof and recent passport-size photographs.\n"
                "• Land ownership, lease, or cultivation proof, as applicable.\n"
                "• Crop details, acreage, and the requested loan purpose/amount.\n"
                "• Recent bank statements and income or repayment-capacity documents, if requested.\n"
                "• For equipment, irrigation, or other term loans: supplier quotation, project cost estimate, and land/site documents, as applicable.\n"
                "• Co-applicant, group, or collateral documents, if applicable."
            ),
            "te": (
                "వ్యవసాయ / పంట రుణానికి అవసరమయ్యే పత్రాలు:\n\n"
                "KCC / పంట రుణం:\n"
                "• Completed application form.\n"
                "• Two passport-size photographs.\n"
                "• Revenue-authority-certified proof of landholding.\n"
                "• Cropping pattern (crops and acreage).\n"
                "• Security/collateral papers and other lender-required documents, if applicable.\n\n"
                "వ్యవసాయ పరికరాలు లేదా నీటిపారుదల రుణానికి ప్రాజెక్టు ఖర్చు అంచనా, సరఫరాదారు కోట్, భూమి లేదా సాగు రుజువు కూడా అవసరం కావచ్చు. సహదరఖాస్తుదారు లేదా సమూహం ఉంటే వారి పత్రాలను జతచేయండి."
            ),
            "kn": (
                "ಕೃಷಿ / ಬೆಳೆ ಸಾಲಕ್ಕೆ ಬೇಕಾಗುವ ದಾಖಲೆಗಳು:\n\n"
                "KCC / ಬೆಳೆ ಸಾಲ:\n"
                "• Completed application form.\n"
                "• Two passport-size photographs.\n"
                "• Revenue-authority-certified proof of landholding.\n"
                "• Cropping pattern (crops and acreage).\n"
                "• Security/collateral papers and other lender-required documents, if applicable.\n\n"
                "ಕೃಷಿ ಉಪಕರಣ ಅಥವಾ ನೀರಾವರಿ ಸಾಲಕ್ಕೆ ಯೋಜನಾ ವೆಚ್ಚದ ಅಂದಾಜು, ಪೂರೈಕೆದಾರರ ಬೆಲೆಪಟ್ಟಿ ಮತ್ತು ಭೂಮಿ ಅಥವಾ ಕೃಷಿ ಪುರಾವೆಯೂ ಬೇಕಾಗಬಹುದು. ಸಹ-ಅರ್ಜಿದಾರರು ಅಥವಾ ಗುಂಪು ಇದ್ದರೆ ಅವರ ದಾಖಲೆಗಳನ್ನು ಸೇರಿಸಿ."
            ),
        },
    },
    {
        "topic": "loan_documents_education",
        "title": {
            "en": "Education loan documents",
            "hi": "शिक्षा ऋण के दस्तावेज़",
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
                "documents required for education loan",
                "required documents for education loan",
                "educational loan documents required",
                "education loan required documents",
                "education loan checklist",
                "study loan documents",
                "eduction loan documents",
                "eductional loan",
                "eductional loan documents",
            ),
            "hi": (
                "शिक्षा ऋण",
                "शिक्षा लोन",
                "पढ़ाई का ऋण",
                "शिक्षा ऋण के दस्तावेज",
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
                "STUDENT\n"
                "• Completed education-loan application and recent passport-size photographs.\n"
                "• Identity and address proof.\n"
                "• Previous examination marksheets and entrance-exam results, if applicable.\n"
                "• College/university admission or offer letter.\n"
                "• Course fee structure and estimated study expenses.\n"
                "• Scholarship letter and passport for study abroad, if applicable.\n\n"
                "PARENT / CO-APPLICANT, IF REQUIRED\n"
                "• Identity and address proof.\n"
                "• Income proof: salary slips/Form 16 for salaried applicants, or recent tax returns "
                "and business-income records for self-employed applicants.\n"
                "• Recent bank statements.\n"
                "• Guarantor or collateral papers, only if required for the application."
            ),
            "hi": (
                "शिक्षा ऋण के लिए आम तौर पर ये दस्तावेज़ माँगे जा सकते हैं:\n"
                "• विद्यार्थी: पहचान और पते का प्रमाण, कॉलेज का प्रवेश पत्र, कोर्स की फीस सूची "
                "और हाल की अंकसूची।\n"
                "• विद्यार्थी के साथ आवेदन करने वाले माता-पिता या अभिभावक: पहचान और पते का "
                "प्रमाण, आय का प्रमाण (जैसे वेतन पर्ची या टैक्स रिटर्न) और हाल का बैंक विवरण।\n"
                "• संपत्ति के कागज़ केवल तब, जब बैंक सुरक्षा के लिए माँगे।\n\n"
                "यह शुरुआत के लिए एक सरल सूची है। अपने बैंक से मौजूदा दस्तावेज़ों की सूची पूछें।"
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
                "• Completed car/vehicle loan application and recent passport-size photographs.\n"
                "• Applicant identity and address proof.\n"
                "• Income proof: recent salary slips/Form 16 for salaried applicants, or tax returns "
                "and business-income records for self-employed applicants.\n"
                "• Recent bank statements.\n"
                "• Vehicle dealer quotation/pro-forma invoice and booking receipt.\n"
                "• For a used vehicle: registration certificate, insurance, seller/ownership "
                "documents, and loan-closure/NOC papers if financed previously.\n"
                "• Co-applicant documents, if applicable."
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
                "• Completed gold loan application.\n"
                "• Applicant identity and address proof and recent passport-size photographs.\n"
                "• Gold ornaments or other eligible gold items to be appraised and pledged.\n"
                "• Bank account details for loan disbursement.\n"
                "• Co-applicant or collateral documents, if applicable."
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
                "• Completed home-loan application and recent passport-size photographs.\n"
                "• Applicant and co-applicant identity/address proof and PAN.\n"
                "• Income proof for each applicant whose income is used: salary slips/Form 16 for "
                "salaried applicants, or recent tax returns and business-income records for "
                "self-employed applicants.\n"
                "• Recent bank statements.\n"
                "• Property papers for the transaction: sale agreement/deed, allotment or builder "
                "papers, approved plan, and property title/ownership documents.\n"
                "• Construction/renovation estimate or contractor quotation, where applicable.\n"
                "• Co-applicant or guarantor identity and income documents, if applicable."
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
        "source_url": "https://sbi.bank.in/web/faq-s/faqs-on-commercial-loan",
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
                "SBI commercial/business loan checklist:\n"
                "COMMON DOCUMENTS\n"
                "• Completed loan application.\n"
                "• Identity proof (Aadhaar, voter ID, passport, driving licence, or PAN) and residence proof for the proprietor/partners/directors.\n"
                "• Proof of business address.\n"
                "• Business constitution papers: partnership deed, or company Memorandum and Articles of Association; other entity papers as applicable.\n"
                "• Promoters'/guarantors' assets-and-liabilities statement with latest income-tax returns.\n\n"
                "ADDITIONAL PAPERS, AS APPLICABLE TO THE BUSINESS AND FACILITY\n"
                "• Udyam/MSME registration and required licences/approvals, GST/VAT registration, or pollution-control approval.\n"
                "• Firm/company balance sheets (SBI's FAQ refers to the last 3 years) and projected balance sheets: next 2 years for working-capital limits, or for the term-loan period.\n"
                "• Company incorporation certificate and CIN/DIN details, or the relevant ownership/constitution documents.\n"
                "• Business profile, management/key-person details, and associate/group-company information and financials where relevant.\n"
                "• Bank-account and existing-loan/limit details; existing lenders' sanction letters and terms if applicable.\n"
                "• Lease agreement for rented premises; title/lease deeds for property offered as primary or collateral security.\n"
                "• For a term loan, a project report with proposed purchase, suppliers, cost, capacity, sales, and projected financials.\n\n"
                "SBI says the checklist is indicative and can vary with the loan, business activity, and branch review. Other banks may ask for different documents."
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
        "en": ("borrow", "repayment", "repay", "key fact statement", "lender"),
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
    {
        "topic": "kyc",
        "title": {"en": "KYC basics", "hi": "KYC", "kn": "KYC", "te": "KYC"},
        "keywords": {
            "en": ("kyc", "know your customer", "update kyc", "kyc update", "kyc meaning", "kyc documents", "re kyc"),
            "hi": ("kyc", "केवाईसी", "पहचान सत्यापन"),
            "kn": ("kyc", "ಕೆವೈಸಿ", "ಗುರುತು ಪರಿಶೀಲನೆ"),
            "te": ("kyc", "కేవైసీ", "గుర్తింపు ధృవీకరణ"),
        },
        "content": {
            "en": "KYC means Know Your Customer: a bank checks identity and address details to open or maintain an account. To update it, contact your bank through its official app, website, branch, or verified service channel. Ask which current documents it accepts; requirements depend on the account and situation. Never share an OTP, PIN, CVV, or password with anyone claiming to help with KYC.",
            "hi": "KYC का अर्थ Know Your Customer है। बैंक खाता खोलने या चालू रखने के लिए आपकी पहचान और पते की जाँच करता है। अपडेट के लिए बैंक के आधिकारिक ऐप, वेबसाइट या शाखा से संपर्क करें और स्वीकार्य दस्तावेज़ पूछें। OTP, PIN, CVV या पासवर्ड किसी को न बताएं।",
            "kn": "KYC ಎಂದರೆ Know Your Customer. ಖಾತೆ ತೆರೆಯಲು ಅಥವಾ ಮುಂದುವರಿಸಲು ಬ್ಯಾಂಕ್ ನಿಮ್ಮ ಗುರುತು ಮತ್ತು ವಿಳಾಸವನ್ನು ಪರಿಶೀಲಿಸುತ್ತದೆ. ನವೀಕರಿಸಲು ಬ್ಯಾಂಕಿನ ಅಧಿಕೃತ ಆ್ಯಪ್, ವೆಬ್‌ಸೈಟ್ ಅಥವಾ ಶಾಖೆಯನ್ನು ಸಂಪರ್ಕಿಸಿ; ಯಾವ ದಾಖಲೆಗಳು ಸ್ವೀಕಾರಾರ್ಹವೆಂದು ಕೇಳಿ. OTP, PIN, CVV ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
            "te": "KYC అంటే Know Your Customer. ఖాతా తెరవడానికి లేదా కొనసాగించడానికి బ్యాంక్ మీ గుర్తింపు, చిరునామాను పరిశీలిస్తుంది. నవీకరణ కోసం బ్యాంక్ అధికారిక యాప్, వెబ్‌సైట్ లేదా శాఖను సంప్రదించి అంగీకరించే పత్రాలను అడగండి. OTP, PIN, CVV లేదా పాస్‌వర్డ్‌ను ఎవరికీ చెప్పవద్దు.",
        },
        "source_url": "https://www.rbi.org.in/commonman/Upload/English/FAQs/PDFs/KYC09062025.pdf",
    },
    {
        "topic": "digital_transfers",
        "title": {"en": "UPI, NEFT, RTGS and IMPS", "hi": "डिजिटल धन हस्तांतरण", "kn": "ಡಿಜಿಟಲ್ ಹಣ ವರ್ಗಾವಣೆ", "te": "డిజిటల్ డబ్బు బదిలీ"},
        "keywords": {
            "en": ("upi", "neft", "rtgs", "imps", "money transfer", "fund transfer", "send money", "bank transfer", "payment transfer"),
            "hi": ("upi", "neft", "rtgs", "imps", "पैसे भेजें", "धन हस्तांतरण"),
            "kn": ("upi", "neft", "rtgs", "imps", "ಹಣ ಕಳುಹಿಸಿ", "ಹಣ ವರ್ಗಾವಣೆ"),
            "te": ("upi", "neft", "rtgs", "imps", "డబ్బు పంపండి", "డబ్బు బదిలీ"),
        },
        "content": {
            "en": "UPI is convenient for everyday payments using a UPI ID or QR code; IMPS is an instant bank transfer; NEFT transfers are processed in batches; RTGS settles each transfer individually and is generally used for larger transfers. Availability, limits, and fees can depend on your bank and current rules. Before confirming, check the recipient name and amount. Never enter a UPI PIN to receive money or share it with anyone.",
            "hi": "UPI रोज़मर्रा के भुगतान के लिए UPI ID या QR का उपयोग करता है; IMPS तुरंत बैंक हस्तांतरण है; NEFT बैच में हस्तांतरण करता है; RTGS हर हस्तांतरण का अलग निपटान करता है और आम तौर पर बड़ी राशि के लिए होता है। सीमा और शुल्क बैंक के अनुसार बदल सकते हैं। पुष्टि से पहले नाम और राशि जाँचें। पैसे प्राप्त करने के लिए UPI PIN न डालें और किसी से साझा न करें।",
            "kn": "UPI ದೈನಂದಿನ ಪಾವತಿಗೆ UPI ID ಅಥವಾ QR ಬಳಸುತ್ತದೆ; IMPS ತಕ್ಷಣದ ಬ್ಯಾಂಕ್ ವರ್ಗಾವಣೆ; NEFT ಬ್ಯಾಚ್‌ಗಳಲ್ಲಿ ವರ್ಗಾಯಿಸುತ್ತದೆ; RTGS ಪ್ರತಿ ವರ್ಗಾವಣೆಯನ್ನು ಪ್ರತ್ಯೇಕವಾಗಿ ಪಾವತಿಸುತ್ತದೆ ಮತ್ತು ಸಾಮಾನ್ಯವಾಗಿ ದೊಡ್ಡ ಮೊತ್ತಕ್ಕೆ ಬಳಸಲಾಗುತ್ತದೆ. ಮಿತಿ ಮತ್ತು ಶುಲ್ಕ ಬ್ಯಾಂಕ್‌ನಂತೆ ಬದಲಾಗಬಹುದು. ದೃಢೀಕರಿಸುವ ಮೊದಲು ಹೆಸರು ಮತ್ತು ಮೊತ್ತ ಪರಿಶೀಲಿಸಿ. ಹಣ ಪಡೆಯಲು UPI PIN ನಮೂದಿಸಬೇಡಿ ಅಥವಾ ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
            "te": "UPI రోజువారీ చెల్లింపులకు UPI ID లేదా QR ఉపయోగిస్తుంది; IMPS తక్షణ బ్యాంక్ బదిలీ; NEFT బ్యాచ్‌లలో బదిలీ చేస్తుంది; RTGS ప్రతి బదిలీని విడిగా సెటిల్ చేస్తుంది, సాధారణంగా పెద్ద మొత్తాలకు ఉపయోగిస్తారు. పరిమితులు, రుసుములు బ్యాంకును బట్టి మారవచ్చు. నిర్ధారించే ముందు పేరు, మొత్తాన్ని తనిఖీ చేయండి. డబ్బు అందుకోవడానికి UPI PIN నమోదు చేయకండి; ఎవరితోనూ పంచుకోకండి.",
        },
        "source_url": "https://www.rbi.org.in/scripts/FAQDisplay.aspx?Id=60",
    },
    {
        "topic": "deposits",
        "title": {"en": "Savings, fixed and recurring deposits", "hi": "बचत और सावधि जमा", "kn": "ಉಳಿತಾಯ ಮತ್ತು ಠೇವಣಿ", "te": "పొదుపు మరియు డిపాజిట్లు"},
        "keywords": {
            "en": ("savings account", "fixed deposit", "fd", "term deposit", "recurring deposit", "rd", "deposit", "maturity", "premature withdrawal"),
            "hi": ("बचत खाता", "फिक्स्ड डिपॉजिट", "सावधि जमा", "आरडी", "जमा"),
            "kn": ("ಉಳಿತಾಯ ಖಾತೆ", "ಸ್ಥಿರ ಠೇವಣಿ", "ಮರುಕಳಿಸುವ ಠೇವಣಿ", "ಠೇವಣಿ"),
            "te": ("పొదుపు ఖాతా", "ఫిక్స్‌డ్ డిపాజిట్", "రికరింగ్ డిపాజిట్", "డిపాజిట్"),
        },
        "content": {
            "en": "A savings account keeps money accessible for regular use. A fixed or term deposit keeps a lump sum for an agreed period. A recurring deposit lets you save a set amount regularly for a period. Before opening a deposit, check the current rate, term, interest payout, tax treatment, and any penalty or rate change for early closure with the bank. Rates and conditions vary by bank and date.",
            "hi": "बचत खाता रोज़मर्रा के उपयोग के लिए पैसा उपलब्ध रखता है। सावधि जमा में एकमुश्त राशि तय अवधि के लिए रखी जाती है। आवर्ती जमा में आप नियमित रूप से तय राशि बचाते हैं। खोलने से पहले बैंक से मौजूदा ब्याज दर, अवधि, ब्याज भुगतान, कर और समय से पहले बंद करने की शर्तें पूछें। दरें और शर्तें बैंक तथा तारीख के अनुसार बदलती हैं।",
            "kn": "ಉಳಿತಾಯ ಖಾತೆಯಲ್ಲಿ ಹಣವನ್ನು ದೈನಂದಿನ ಬಳಕೆಗೆ ಇಡಬಹುದು. ಸ್ಥಿರ ಠೇವಣಿಯಲ್ಲಿ ಒಟ್ಟು ಮೊತ್ತವನ್ನು ನಿಗದಿತ ಅವಧಿಗೆ ಇಡಲಾಗುತ್ತದೆ. ಮರುಕಳಿಸುವ ಠೇವಣಿಯಲ್ಲಿ ನಿಯಮಿತವಾಗಿ ನಿಗದಿತ ಮೊತ್ತ ಉಳಿಸಲಾಗುತ್ತದೆ. ತೆರೆಯುವ ಮೊದಲು ಪ್ರಸ್ತುತ ಬಡ್ಡಿದರ, ಅವಧಿ, ಬಡ್ಡಿ ಪಾವತಿ, ತೆರಿಗೆ ಮತ್ತು ಮುಂಚಿತವಾಗಿ ಮುಚ್ಚುವ ದಂಡವನ್ನು ಬ್ಯಾಂಕ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ. ದರ ಮತ್ತು ಷರತ್ತುಗಳು ಬದಲಾಗುತ್ತವೆ.",
            "te": "పొదుపు ఖాతాలో రోజువారీ అవసరాలకు డబ్బు అందుబాటులో ఉంటుంది. ఫిక్స్‌డ్/టర్మ్ డిపాజిట్‌లో ఒకేసారి మొత్తాన్ని నిర్ణీత కాలానికి ఉంచుతారు. రికరింగ్ డిపాజిట్‌లో క్రమం తప్పకుండా నిర్ణీత మొత్తాన్ని పొదుపు చేస్తారు. ప్రారంభించే ముందు ప్రస్తుత వడ్డీ రేటు, కాలం, వడ్డీ చెల్లింపు, పన్ను, ముందుగా మూసివేత జరిమానాను బ్యాంకులో తెలుసుకోండి. రేట్లు, షరతులు మారుతాయి.",
        },
    },
    {
        "topic": "government_schemes",
        "title": {"en": "Government banking schemes", "hi": "सरकारी बैंकिंग योजनाएँ", "kn": "ಸರ್ಕಾರಿ ಬ್ಯಾಂಕಿಂಗ್ ಯೋಜನೆಗಳು", "te": "ప్రభుత్వ బ్యాంకింగ్ పథకాలు"},
        "keywords": {
            "en": ("government scheme", "government schemes", "pmjdy", "jan dhan", "pmjjby", "pmsby", "atal pension", "apy", "mudra", "pm mudra", "jan samarth", "scheme benefit"),
            "hi": ("सरकारी योजना", "जन धन", "प्रधानमंत्री जन धन", "मुद्रा योजना", "अटल पेंशन", "बीमा योजना"),
            "kn": ("ಸರ್ಕಾರಿ ಯೋಜನೆ", "ಜನಧನ್", "ಮುದ್ರಾ ಯೋಜನೆ", "ಅಟಲ್ ಪಿಂಚಣಿ"),
            "te": ("ప్రభుత్వ పథకం", "జన్ ధన్", "ముద్రా పథకం", "అటల్ పెన్షన్"),
        },
        "content": {
            "en": "Examples of government-linked banking and social-security programmes include PM Jan Dhan Yojana (financial inclusion accounts), PMJJBY and PMSBY (insurance programmes), Atal Pension Yojana (pension), and MUDRA (credit support for eligible micro businesses). Their eligibility, benefits, premiums, and application rules differ and can change. Tell me the scheme name for a focused explanation, then verify current details on the official government portal or at an authorised bank.",
            "hi": "सरकार से जुड़ी बैंकिंग और सामाजिक सुरक्षा योजनाओं में PM जन धन (वित्तीय समावेशन खाते), PMJJBY और PMSBY (बीमा), अटल पेंशन योजना (पेंशन) और MUDRA (पात्र छोटे व्यवसायों के लिए ऋण सहायता) शामिल हैं। पात्रता, लाभ, प्रीमियम और आवेदन नियम अलग-अलग हैं और बदल सकते हैं। योजना का नाम बताएं; वर्तमान जानकारी आधिकारिक सरकारी पोर्टल या अधिकृत बैंक से सत्यापित करें।",
            "kn": "ಸರ್ಕಾರಕ್ಕೆ ಸಂಬಂಧಿಸಿದ ಬ್ಯಾಂಕಿಂಗ್ ಮತ್ತು ಸಾಮಾಜಿಕ ಭದ್ರತಾ ಯೋಜನೆಗಳಲ್ಲಿ PM ಜನಧನ್ (ಹಣಕಾಸು ಒಳಗೊಳ್ಳುವಿಕೆ ಖಾತೆ), PMJJBY ಮತ್ತು PMSBY (ವಿಮೆ), ಅಟಲ್ ಪಿಂಚಣಿ (ಪಿಂಚಣಿ), MUDRA (ಅರ್ಹ ಸಣ್ಣ ಉದ್ಯಮಗಳಿಗೆ ಸಾಲ ನೆರವು) ಸೇರಿವೆ. ಅರ್ಹತೆ, ಪ್ರಯೋಜನ, ಪ್ರೀಮಿಯಂ ಮತ್ತು ಅರ್ಜಿ ನಿಯಮಗಳು ಬದಲಾಗಬಹುದು. ಯೋಜನೆಯ ಹೆಸರನ್ನು ತಿಳಿಸಿ; ಪ್ರಸ್ತುತ ವಿವರಗಳನ್ನು ಅಧಿಕೃತ ಸರ್ಕಾರಿ ತಾಣ ಅಥವಾ ಅಧಿಕೃತ ಬ್ಯಾಂಕ್‌ನಲ್ಲಿ ಪರಿಶೀಲಿಸಿ.",
            "te": "ప్రభుత్వానికి సంబంధించిన బ్యాంకింగ్, సామాజిక భద్రత పథకాలలో PM జన్ ధన్ (ఆర్థిక చేర్పు ఖాతాలు), PMJJBY, PMSBY (బీమా), అటల్ పెన్షన్ (పెన్షన్), MUDRA (అర్హ చిన్న వ్యాపారాలకు రుణ సహాయం) ఉన్నాయి. అర్హత, ప్రయోజనాలు, ప్రీమియం, దరఖాస్తు నియమాలు మారవచ్చు. పథకం పేరు చెప్పండి; ప్రస్తుత వివరాలను అధికారిక ప్రభుత్వ పోర్టల్ లేదా అధీకృత బ్యాంకులో తనిఖీ చేయండి.",
        },
        "source_url": "https://financialservices.gov.in/schemes-and-services",
    },
    {
        "topic": "loan_terms",
        "title": {"en": "EMI, APR and loan terms", "hi": "EMI और ऋण की शर्तें", "kn": "EMI ಮತ್ತು ಸಾಲದ ನಿಯಮಗಳು", "te": "EMI మరియు రుణ నిబంధనలు"},
        "keywords": {
            "en": ("emi meaning", "what is emi", "emi", "apr", "annual percentage rate", "key fact statement", "kfs", "principal", "floating rate", "fixed rate", "loan tenure", "loan terms", "prepayment"),
            "hi": ("ईएमआई", "ऋण की शर्तें", "ब्याज दर", "मूलधन", "किस्त"),
            "kn": ("ಇಎಂಐ", "ಸಾಲದ ನಿಯಮಗಳು", "ಬಡ್ಡಿದರ", "ಅಸಲು"),
            "te": ("ఈఎంఐ", "రుణ నిబంధనలు", "వడ్డీ రేటు", "అసలు"),
        },
        "content": {
            "en": "EMI is a regular loan instalment that usually includes both principal (the amount borrowed) and interest. A longer repayment period often lowers each instalment but can increase total interest. Before agreeing, compare the annual percentage rate (APR), all fees, instalment schedule, total repayment, rate-change rules, and early-repayment terms in the lender’s Key Facts Statement (KFS). Exact terms depend on the lender and loan.",
            "hi": "EMI ऋण की नियमित किस्त है, जिसमें आम तौर पर मूलधन और ब्याज दोनों शामिल होते हैं। लंबी अवधि से किस्त कम हो सकती है, लेकिन कुल ब्याज बढ़ सकता है। सहमति से पहले ऋणदाता के KFS में APR, सभी शुल्क, किस्त का समय, कुल भुगतान, दर बदलने के नियम और समय से पहले भुगतान की शर्तें तुलना करें। शर्तें ऋणदाता और ऋण पर निर्भर हैं।",
            "kn": "EMI ಎಂದರೆ ನಿಯಮಿತ ಸಾಲದ ಕಂತು; ಅದರಲ್ಲಿ ಸಾಮಾನ್ಯವಾಗಿ ಅಸಲು ಮತ್ತು ಬಡ್ಡಿ ಎರಡೂ ಇರುತ್ತವೆ. ದೀರ್ಘ ಮರುಪಾವತಿ ಅವಧಿಯು ಕಂತನ್ನು ಕಡಿಮೆ ಮಾಡಬಹುದು, ಆದರೆ ಒಟ್ಟು ಬಡ್ಡಿಯನ್ನು ಹೆಚ್ಚಿಸಬಹುದು. ಒಪ್ಪುವ ಮೊದಲು ಸಾಲದ KFS‌ನಲ್ಲಿ APR, ಎಲ್ಲಾ ಶುಲ್ಕ, ಕಂತಿನ ವೇಳಾಪಟ್ಟಿ, ಒಟ್ಟು ಮರುಪಾವತಿ, ಬಡ್ಡಿದರ ಬದಲಾವಣೆ ಮತ್ತು ಮುಂಚಿತ ಪಾವತಿ ನಿಯಮಗಳನ್ನು ಹೋಲಿಸಿ. ಷರತ್ತುಗಳು ಸಾಲದಾತ ಮತ್ತು ಸಾಲದ ಮೇಲೆ ಅವಲಂಬಿತ.",
            "te": "EMI అనేది క్రమమైన రుణ వాయిదా; సాధారణంగా అసలు, వడ్డీ రెండూ ఉంటాయి. ఎక్కువ కాలం తీసుకుంటే వాయిదా తగ్గవచ్చు, కానీ మొత్తం వడ్డీ పెరగవచ్చు. అంగీకరించే ముందు రుణదాత KFSలో APR, అన్ని రుసుములు, వాయిదా షెడ్యూల్, మొత్తం చెల్లింపు, రేటు మార్పు, ముందస్తు చెల్లింపు నిబంధనలను పోల్చండి. ఖచ్చితమైన షరతులు రుణదాత, రుణంపై ఆధారపడతాయి.",
        },
        "source_url": "https://www.rbi.org.in/Scripts/NotificationUser.aspx?Id=12663",
    },
    {
        "topic": "bank_complaints",
        "title": {"en": "Bank complaints and disputed transfers", "hi": "बैंक शिकायत और विवादित लेनदेन", "kn": "ಬ್ಯಾಂಕ್ ದೂರು ಮತ್ತು ವಿವಾದಿತ ವರ್ಗಾವಣೆ", "te": "బ్యాంక్ ఫిర్యాదు మరియు వివాదిత బదిలీ"},
        "keywords": {
            "en": ("bank complaint", "complain to bank", "bank grievance", "ombudsman", "failed transaction", "wrong transfer", "upi fraud", "report fraud", "unauthorized transaction", "dispute transaction"),
            "hi": ("बैंक शिकायत", "गलत लेनदेन", "धोखाधड़ी", "शिकायत दर्ज"),
            "kn": ("ಬ್ಯಾಂಕ್ ದೂರು", "ತಪ್ಪು ವರ್ಗಾವಣೆ", "ವಂಚನೆ", "ದೂರು ದಾಖಲಿಸಿ"),
            "te": ("బ్యాంక్ ఫిర్యాదు", "తప్పు బదిలీ", "మోసం", "ఫిర్యాదు"),
        },
        "content": {
            "en": "For a failed, incorrect, or unauthorised transaction, contact your bank promptly using the number in its official app, card, or website. Keep the transaction reference, date, amount, and complaint number; never share OTP, PIN, CVV, or password. If the bank does not resolve the complaint within the applicable time, check the current RBI Complaint Management System/Ombudsman process. For suspected fraud, report it to your bank immediately and use India’s official cybercrime reporting channel.",
            "hi": "असफल, गलत या अनधिकृत लेनदेन के लिए बैंक के आधिकारिक ऐप, कार्ड या वेबसाइट पर दिए नंबर से तुरंत संपर्क करें। संदर्भ संख्या, तारीख, राशि और शिकायत संख्या रखें; OTP, PIN, CVV या पासवर्ड साझा न करें। समाधान न मिलने पर RBI की वर्तमान शिकायत/ओम्बड्समैन प्रक्रिया देखें। धोखाधड़ी का संदेह हो तो बैंक को तुरंत बताएं और भारत के आधिकारिक साइबर अपराध चैनल पर रिपोर्ट करें।",
            "kn": "ವಿಫಲ, ತಪ್ಪಾದ ಅಥವಾ ಅನಧಿಕೃತ ವಹಿವಾಟಿಗೆ ಬ್ಯಾಂಕಿನ ಅಧಿಕೃತ ಆ್ಯಪ್, ಕಾರ್ಡ್ ಅಥವಾ ವೆಬ್‌ಸೈಟ್‌ನ ಸಂಖ್ಯೆಯನ್ನು ಬಳಸಿ ತಕ್ಷಣ ಸಂಪರ್ಕಿಸಿ. ವಹಿವಾಟಿನ ಉಲ್ಲೇಖ, ದಿನಾಂಕ, ಮೊತ್ತ ಮತ್ತು ದೂರು ಸಂಖ್ಯೆಯನ್ನು ಉಳಿಸಿ; OTP, PIN, CVV ಅಥವಾ ಪಾಸ್‌ವರ್ಡ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ. ಪರಿಹಾರವಾಗದಿದ್ದರೆ RBIಯ ಪ್ರಸ್ತುತ ದೂರು/ಒಂಬುಡ್ಸ್‌ಮನ್ ವಿಧಾನ ಪರಿಶೀಲಿಸಿ. ವಂಚನೆ ಶಂಕೆಯಿದ್ದರೆ ತಕ್ಷಣ ಬ್ಯಾಂಕ್‌ಗೆ ತಿಳಿಸಿ ಮತ್ತು ಅಧಿಕೃತ ಸೈಬರ್ ಅಪರಾಧ ಚಾನೆಲ್‌ನಲ್ಲಿ ವರದಿ ಮಾಡಿ.",
            "te": "విఫలమైన, తప్పు లేదా అనధికార లావాదేవీకి బ్యాంక్ అధికారిక యాప్, కార్డ్ లేదా వెబ్‌సైట్‌లోని నంబర్ ద్వారా వెంటనే సంప్రదించండి. లావాదేవీ సూచన సంఖ్య, తేదీ, మొత్తం, ఫిర్యాదు సంఖ్యను భద్రపరచండి; OTP, PIN, CVV లేదా పాస్‌వర్డ్ పంచుకోకండి. పరిష్కారం కాకపోతే RBI ప్రస్తుత ఫిర్యాదు/ఓంబుడ్స్‌మన్ విధానాన్ని చూడండి. మోసం అనుమానం ఉంటే వెంటనే బ్యాంకుకు తెలియజేసి అధికారిక సైబర్ నేర ఛానెల్‌లో నివేదించండి.",
        },
        "source_url": "https://cms.rbi.org.in/",
    },
    {
        "topic": "banking_terms",
        "title": {"en": "Common banking terms", "hi": "आम बैंकिंग शब्द", "kn": "ಸಾಮಾನ್ಯ ಬ್ಯಾಂಕಿಂಗ್ ಪದಗಳು", "te": "సాధారణ బ్యాంకింగ్ పదాలు"},
        "keywords": {
            "en": ("ifsc", "micr", "banking term", "banking terms", "debit meaning", "credit meaning", "nominee meaning", "minimum balance", "overdraft meaning", "passbook", "bank statement", "available balance", "lien meaning"),
            "hi": ("आईएफएससी", "बैंकिंग शब्द", "नामांकित व्यक्ति", "न्यूनतम बैलेंस", "ओवरड्राफ्ट"),
            "kn": ("ಐಎಫ್‌ಎಸ್‌ಸಿ", "ಬ್ಯಾಂಕಿಂಗ್ ಪದಗಳು", "ನಾಮಿನಿ", "ಕನಿಷ್ಠ ಬಾಕಿ", "ಓವರ್‌ಡ್ರಾಫ್ಟ್"),
            "te": ("ఐఎఫ్ఎస్సీ", "బ్యాంకింగ్ పదాలు", "నామినీ", "కనీస నిల్వ", "ఓవర్‌డ్రాఫ్ట్"),
        },
        "content": {
            "en": "Quick meanings: IFSC identifies a bank branch for electronic transfers. MICR is a code printed on cheques to help identify the cheque-issuing branch. A debit reduces the balance; a credit adds money. A nominee is a person recorded to receive or claim eligible account proceeds under applicable rules; nomination does not make them a joint owner. Minimum-balance rules and any shortfall charges depend on the account and bank, so check its current schedule of charges.",
            "hi": "संक्षिप्त अर्थ: IFSC इलेक्ट्रॉनिक हस्तांतरण के लिए बैंक शाखा पहचानता है। MICR चेक पर छपा कोड है। डेबिट से शेष राशि घटती है; क्रेडिट से पैसा जुड़ता है। नामांकित व्यक्ति लागू नियमों के तहत खाते की राशि पाने/दावा करने के लिए दर्ज व्यक्ति है; इससे वह संयुक्त मालिक नहीं बनता। न्यूनतम शेष और शुल्क खाते तथा बैंक पर निर्भर करते हैं।",
            "kn": "ಸರಳ ಅರ್ಥಗಳು: ಎಲೆಕ್ಟ್ರಾನಿಕ್ ವರ್ಗಾವಣೆಗೆ IFSC ಬ್ಯಾಂಕ್ ಶಾಖೆಯನ್ನು ಗುರುತಿಸುತ್ತದೆ. MICR ಚೆಕ್‌ನಲ್ಲಿರುವ ಶಾಖೆ ಗುರುತು ಕೋಡ್. ಡೆಬಿಟ್ ಮಾಡಿದರೆ ಬಾಕಿ ಕಡಿಮೆಯಾಗುತ್ತದೆ; ಕ್ರೆಡಿಟ್ ಮಾಡಿದರೆ ಹಣ ಸೇರುತ್ತದೆ. ಅನ್ವಯಿಸುವ ನಿಯಮಗಳಡಿ ಖಾತೆಯ ಹಣವನ್ನು ಪಡೆಯಲು ನಾಮಿನಿಯನ್ನು ದಾಖಲಿಸುತ್ತಾರೆ; ಇದರಿಂದ ಅವರು ಜಂಟಿ ಮಾಲೀಕರಾಗುವುದಿಲ್ಲ. ಕನಿಷ್ಠ ಬಾಕಿ ಮತ್ತು ಶುಲ್ಕಗಳು ಖಾತೆ/ಬ್ಯಾಂಕ್‌ನಂತೆ ಬದಲಾಗುತ್ತವೆ.",
            "te": "సులభ అర్థాలు: ఎలక్ట్రానిక్ బదిలీలకు IFSC బ్యాంక్ శాఖను గుర్తిస్తుంది. MICR అనేది చెక్కుపై ఉండే శాఖ గుర్తింపు కోడ్. డెబిట్ అయితే నిల్వ తగ్గుతుంది; క్రెడిట్ అయితే డబ్బు చేరుతుంది. వర్తించే నియమాల ప్రకారం ఖాతా మొత్తాన్ని పొందేందుకు నామినీని నమోదు చేస్తారు; దీనివల్ల వారు జాయింట్ యజమాని కారు. కనీస నిల్వ, ఛార్జీలు ఖాతా/బ్యాంకును బట్టి మారతాయి.",
        },
    },
)

# Keep common loan-document answers available in the language selected in the UI,
# even when no external AI provider is configured.
_LOAN_DOCUMENT_TITLES_HI = {
    "loan_documents_agriculture": "कृषि ऋण के दस्तावेज़",
    "loan_documents_education": "शिक्षा ऋण के दस्तावेज़",
    "loan_documents_vehicle": "कार ऋण के दस्तावेज़",
    "loan_documents_gold": "गोल्ड लोन के दस्तावेज़",
    "loan_documents_home": "होम लोन के दस्तावेज़",
}
_LOAN_DOCUMENTS_HI = {
    "loan_documents_agriculture": (
        "कृषि/फसल ऋण के लिए आम तौर पर ये दस्तावेज़ तैयार रखें:\n"
        "• भरा हुआ कृषि या फसल ऋण आवेदन-पत्र।\n"
        "• आवेदक का पहचान और पता प्रमाण तथा हाल की पासपोर्ट आकार की तस्वीरें।\n"
        "• जहाँ लागू हो, भूमि स्वामित्व, पट्टे या खेती का प्रमाण।\n"
        "• फसल का विवरण, खेती का क्षेत्रफल और ऋण की ज़रूरत/राशि।\n"
        "• बैंक माँगे तो हाल के बैंक विवरण और आय या भुगतान क्षमता का प्रमाण।\n"
        "• कृषि उपकरण, सिंचाई या अन्य अवधि वाले ऋण के लिए, जहाँ लागू हो, आपूर्तिकर्ता का कोटेशन, परियोजना लागत और भूमि/स्थान के कागज़।\n"
        "• सह-आवेदक, समूह या गिरवी से जुड़े कागज़, यदि लागू हों।\n\n"
        "यह सामान्य तैयारी सूची है। बैंक, ऋण के प्रकार और स्थानीय भूमि/फसल नियमों के अनुसार दस्तावेज़ बदल सकते हैं; अपने बैंक से अंतिम सूची की पुष्टि करें।"
    ),
    "loan_documents_education": (
        "विद्यार्थी के दस्तावेज़:\n"
        "• भरा हुआ शिक्षा ऋण आवेदन-पत्र और हाल की पासपोर्ट आकार की तस्वीरें।\n"
        "• पहचान और पते का प्रमाण।\n"
        "• पिछली परीक्षाओं की अंकतालिकाएँ और प्रवेश परीक्षा का परिणाम, जहाँ लागू हो।\n"
        "• कॉलेज/विश्वविद्यालय का प्रवेश पत्र या ऑफर लेटर।\n"
        "• पाठ्यक्रम की फीस और अनुमानित पढ़ाई के खर्च का विवरण।\n"
        "• विदेश में पढ़ाई के लिए छात्रवृत्ति पत्र और पासपोर्ट, जहाँ लागू हो।\n\n"
        "माता-पिता/सह-आवेदक के दस्तावेज़, यदि बैंक माँगे:\n"
        "• पहचान और पते का प्रमाण।\n"
        "• वेतनभोगी के लिए वेतन पर्ची/Form 16; स्व-रोज़गार के लिए हाल के आयकर रिटर्न और व्यवसाय की आय का प्रमाण।\n"
        "• हाल के बैंक विवरण।\n"
        "• गारंटर या गिरवी के कागज़, केवल यदि आवेदन के लिए आवश्यक हों।\n\n"
        "आवश्यकताएँ बैंक और पाठ्यक्रम के अनुसार बदल सकती हैं; आवेदन करने वाले बैंक से अंतिम सूची लें।"
    ),
    "loan_documents_vehicle": (
        "कार/वाहन ऋण के लिए आम तौर पर ये दस्तावेज़ तैयार रखें:\n"
        "• भरा हुआ ऋण आवेदन-पत्र और हाल की पासपोर्ट आकार की तस्वीरें।\n"
        "• आवेदक का पहचान और पता प्रमाण।\n"
        "• वेतनभोगी के लिए हाल की वेतन पर्चियाँ/Form 16; स्व-रोज़गार के लिए आयकर रिटर्न और व्यवसाय की आय का प्रमाण।\n"
        "• हाल के बैंक विवरण।\n"
        "• डीलर का वाहन कोटेशन/प्रो-फॉर्मा इनवॉइस और बुकिंग रसीद।\n"
        "• पुरानी गाड़ी के लिए पंजीकरण प्रमाणपत्र, बीमा, विक्रेता/स्वामित्व के कागज़ और पहले ऋण पर खरीदी गई हो तो ऋण बंद होने का प्रमाण/NOC।\n"
        "• सह-आवेदक के कागज़, यदि लागू हों।\n\n"
        "यह सामान्य सूची है; बैंक और वाहन के अनुसार अतिरिक्त दस्तावेज़ माँगे जा सकते हैं।"
    ),
    "loan_documents_gold": (
        "गोल्ड लोन के लिए आम तौर पर ये दस्तावेज़ तैयार रखें:\n"
        "• भरा हुआ गोल्ड लोन आवेदन-पत्र।\n"
        "• आवेदक का पहचान और पता प्रमाण तथा हाल की पासपोर्ट आकार की तस्वीरें।\n"
        "• जाँच और गिरवी रखने के लिए सोने के आभूषण या पात्र सोने की वस्तुएँ।\n"
        "• ऋण राशि जमा कराने के लिए बैंक खाते का विवरण।\n"
        "• सह-आवेदक या अन्य गिरवी से जुड़े कागज़, यदि लागू हों।\n\n"
        "ऋणदाता सोने की जाँच के बाद अतिरिक्त कागज़ माँग सकता है। जाने से पहले अपने बैंक/ऋणदाता से वर्तमान सूची पूछें।"
    ),
    "loan_documents_home": (
        "होम लोन के लिए आम तौर पर ये दस्तावेज़ तैयार रखें:\n"
        "• भरा हुआ आवेदन-पत्र और हाल की पासपोर्ट आकार की तस्वीरें।\n"
        "• आवेदक और सह-आवेदक का पहचान/पता प्रमाण तथा PAN।\n"
        "• जिनकी आय जोड़ी जा रही है, उनके आय प्रमाण: वेतनभोगी के लिए वेतन पर्ची/Form 16; स्व-रोज़गार के लिए हाल के आयकर रिटर्न और व्यवसाय की आय का प्रमाण।\n"
        "• हाल के बैंक विवरण।\n"
        "• संपत्ति के कागज़: बिक्री समझौता/विलेख, आवंटन या बिल्डर के कागज़, स्वीकृत नक्शा और स्वामित्व/टाइटल दस्तावेज़।\n"
        "• निर्माण या नवीनीकरण के लिए लागत अनुमान/ठेकेदार का कोटेशन, जहाँ लागू हो।\n"
        "• सह-आवेदक या गारंटर के पहचान और आय दस्तावेज़, यदि लागू हों।\n\n"
        "संपत्ति और आवेदक की स्थिति के अनुसार अतिरिक्त कागज़ लग सकते हैं; अंतिम सूची अपने बैंक से लें।"
    ),
}
_LOAN_DOCUMENTS_TE = {
    "loan_documents_agriculture": (
        "వ్యవసాయ/పంట రుణానికి సాధారణంగా అవసరమయ్యే పత్రాలు:\n"
        "• పూర్తిగా నింపిన వ్యవసాయ లేదా పంట రుణ దరఖాస్తు.\n"
        "• దరఖాస్తుదారుడి గుర్తింపు, చిరునామా రుజువు మరియు ఇటీవలి పాస్‌పోర్ట్‌ పరిమాణం ఫోటోలు.\n"
        "• వర్తిస్తే, భూమి యాజమాన్యం, కౌలు లేదా సాగు చేస్తున్నట్లు రుజువు.\n"
        "• పంట వివరాలు, సాగు విస్తీర్ణం, రుణం ఎందుకు కావాలి మరియు కోరిన మొత్తం.\n"
        "• బ్యాంకు అడిగితే, ఇటీవలి ఖాతా వివరాలు మరియు ఆదాయం లేదా తిరిగి చెల్లించే సామర్థ్యానికి రుజువు.\n"
        "• వ్యవసాయ పరికరాలు, నీటిపారుదల లేదా ఇతర దీర్ఘకాల రుణాలకు, వర్తిస్తే, సరఫరాదారు ధరపత్రం, ప్రాజెక్టు ఖర్చు అంచనా, భూమి/స్థల పత్రాలు.\n"
        "• వర్తిస్తే, సహ-దరఖాస్తుదారు, సమూహం లేదా తాకట్టు పత్రాలు.\n\n"
        "ఇది సాధారణ సిద్ధత జాబితా మాత్రమే. బ్యాంకు, రుణ రకం, స్థానిక భూమి మరియు పంట నియమాల ప్రకారం పత్రాలు మారవచ్చు. తుది జాబితాను మీ బ్యాంకుతో నిర్ధారించండి."
    ),
}
for _entry in KNOWLEDGE_BASE:
    for _language, _translation in LOAN_DOCUMENT_TRANSLATIONS.get(_entry["topic"], {}).items():
        _entry["content"][_language] = _translation
    if _entry["topic"] in _LOAN_DOCUMENTS_HI:
        _entry["title"]["hi"] = _LOAN_DOCUMENT_TITLES_HI[_entry["topic"]]
        _entry["content"]["hi"] = _LOAN_DOCUMENTS_HI[_entry["topic"]]
    if _entry["topic"] in _LOAN_DOCUMENTS_TE:
        _entry["content"]["te"] = _LOAN_DOCUMENTS_TE[_entry["topic"]]

NO_MATCH_ANSWER: dict[LanguageCode, str] = {
    "en": (
        "I can answer common questions about loans and EMIs, KYC, accounts and deposits, "
        "UPI/NEFT/RTGS/IMPS, banking terms, government schemes, and bank complaints. "
        "Please name the specific topic or scheme. For current rates, charges, eligibility, "
        "or bank-specific rules, verify with the bank or official scheme source."
    ),
    "te": (
        "విద్యా, కారు లేదా వాహన, బంగారు, గృహ, వ్యాపార, వ్యక్తిగత రుణాల సాధారణ పత్రాల "
        "జాబితాలు, పంట రుణాలు, రుణ ఛార్జీలు, సురక్షిత రుణాలపై సహాయం చేయగలను. ఒక అంశం "
        "గురించి అడగండి. అవసరాలు బ్యాంకును బట్టి మారుతాయి; ప్రస్తుత జాబితాను మీ బ్యాంకుతో "
        "నిర్ధారించండి."
    ),
    "hi": (
        "मैं इस प्रश्न के लिए विश्वसनीय बैंकिंग संदर्भ नहीं ढूँढ़ पाया। कृपया बैंकिंग से जुड़ा प्रश्न पूछें, "
        "और बैंक-विशिष्ट जानकारी की पुष्टि संबंधित बैंक से करें।"
    ),
    "kn": (
        "ಶಿಕ್ಷಣ, ಕಾರು ಅಥವಾ ವಾಹನ, ಚಿನ್ನ, ಮನೆ, ವ್ಯವಹಾರ ಮತ್ತು ವೈಯಕ್ತಿಕ ಸಾಲಗಳ ಸಾಮಾನ್ಯ "
        "ದಾಖಲೆಗಳ ಪಟ್ಟಿ, ಬೆಳೆ ಸಾಲ, ಸಾಲದ ಶುಲ್ಕಗಳು ಮತ್ತು ಸುರಕ್ಷಿತ ಸಾಲದ ಬಗ್ಗೆ ಸಹಾಯ ಮಾಡಬಹುದು. "
        "ಒಂದು ವಿಷಯ ಕೇಳಿ. ಅಗತ್ಯಗಳು ಬ್ಯಾಂಕ್‌ಗೆ ಅನುಗುಣವಾಗಿ ಬದಲಾಗುತ್ತವೆ; ಇತ್ತೀಚಿನ ಪಟ್ಟಿಯನ್ನು "
        "ನಿಮ್ಮ ಬ್ಯಾಂಕ್‌ನಿಂದ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ."
    ),
}

OUT_OF_SCOPE_ANSWER: dict[LanguageCode, str] = {
    "en": "I’m sorry, but the FinAccess Guide focuses on banking help, such as accounts, loans, payments, and government banking schemes. Please ask a banking-related question.",
    "hi": "क्षमा करें, FinAccess Guide बैंकिंग सहायता—जैसे खाते, ऋण, भुगतान और सरकारी बैंकिंग योजनाओं—पर केंद्रित है। कृपया बैंकिंग से जुड़ा प्रश्न पूछें।",
    "kn": "ಕ್ಷಮಿಸಿ, FinAccess Guide ಖಾತೆ, ಸಾಲ, ಪಾವತಿ ಮತ್ತು ಸರ್ಕಾರಿ ಬ್ಯಾಂಕಿಂಗ್ ಯೋಜನೆಗಳಂತಹ ಬ್ಯಾಂಕಿಂಗ್ ಸಹಾಯಕ್ಕೆ ಮಾತ್ರ ಕೇಂದ್ರೀಕರಿಸಿದೆ. ದಯವಿಟ್ಟು ಬ್ಯಾಂಕಿಂಗ್ ಸಂಬಂಧಿತ ಪ್ರಶ್ನೆ ಕೇಳಿ.",
    "te": "క్షమించండి, FinAccess Guide ఖాతాలు, రుణాలు, చెల్లింపులు, ప్రభుత్వ బ్యాంకింగ్ పథకాల వంటి బ్యాంకింగ్ సహాయంపై దృష్టి పెడుతుంది. దయచేసి బ్యాంకింగ్‌కు సంబంధించిన ప్రశ్న అడగండి.",
}

NO_REVIEWED_ANSWER_IN_LANGUAGE: dict[LanguageCode, str] = {
    "en": "I do not have a reviewed answer for this topic in English yet. Please ask about another banking topic or check with your bank for help.",
    "hi": "इस विषय पर हिंदी में सत्यापित उत्तर अभी उपलब्ध नहीं है। कृपया बैंक से सहायता लें या बैंकिंग के किसी अन्य विषय के बारे में पूछें।",
    "kn": "ಈ ವಿಷಯಕ್ಕೆ ಕನ್ನಡದಲ್ಲಿ ಪರಿಶೀಲಿತ ಉತ್ತರ ಇನ್ನೂ ಲಭ್ಯವಿಲ್ಲ. ದಯವಿಟ್ಟು ಬ್ಯಾಂಕಿನಿಂದ ಸಹಾಯ ಪಡೆಯಿರಿ ಅಥವಾ ಬೇರೆ ಬ್ಯಾಂಕಿಂಗ್ ವಿಷಯವನ್ನು ಕೇಳಿ.",
    "te": "ఈ అంశంపై తెలుగులో ధృవీకరించిన సమాధానం ఇంకా లేదు. దయచేసి మీ బ్యాంకును సంప్రదించండి లేదా మరో బ్యాంకింగ్ అంశం గురించి అడగండి.",
}

_BANKING_SCOPE_TERMS = {
    "bank", "banking", "loan", "loans", "emi", "kyc", "account", "accounts",
    "deposit", "withdrawal", "withdraw", "interest", "charge", "charges", "fee",
    "upi", "neft", "rtgs", "imps", "atm", "debit", "credit", "card", "cards",
    "scheme", "schemes", "jan dhan", "mudra", "kcc", "ifsc", "micr", "fraud",
    "complaint", "complaints", "cheque", "passbook", "nominee", "overdraft",
    "बैंक", "खाता", "ऋण", "कर्ज", "ब्याज", "योजना", "बैंकिंग",
    "ಬ್ಯಾಂಕ್", "ಖಾತೆ", "ಸಾಲ", "ಬಡ್ಡಿ", "ಯೋಜನೆ", "ಬ್ಯಾಂಕಿಂಗ್",
    "బ్యాంక్", "ఖాతా", "రుణం", "వడ్డీ", "పథకం", "బ్యాంకింగ్",
}

DISCLAIMER: dict[LanguageCode, str] = {
    "en": "General guidance only. Rates, eligibility, and required documents vary; confirm current details with your bank or an official government source.",
    "hi": "यह सामान्य जानकारी है। ब्याज दरें, पात्रता और आवश्यक दस्तावेज़ बदल सकते हैं; वर्तमान जानकारी अपने बैंक या आधिकारिक सरकारी स्रोत से पुष्टि करें।",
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
    language_keywords = entry["keywords"].get(language, ())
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
        "required",
        "requirement",
        "need",
        "checklist",
        "submit",
        "పత్రాలు",
        "పత్రం",
        "డాక్యుమెంట్లు",
        "ದಾಖಲೆ",
        "ದಾಖಲೆಗಳು",
    }
    if question_terms.intersection(document_terms):
        loan_document_matches: list[tuple[int, KnowledgeEntry]] = []
        generic_document_terms = document_terms | {
            "loan", "loans", "for", "the", "a", "an", "my", "what", "which",
            "list", "show", "give", "me", "i", "do", "need", "are", "is",
        }
        specific_question_terms = question_terms - generic_document_terms
        for entry in KNOWLEDGE_BASE:
            if not entry["topic"].startswith("loan_documents_"):
                continue

            match_score = 0
            specific_keyword_terms: set[str] = set()
            for keyword in _keywords_for_language(entry, language):
                normalized_keyword = _normalize(keyword)
                if normalized_keyword and f" {normalized_keyword} " in normalized_question:
                    match_score = max(match_score, len(normalized_keyword.split()))
                specific_keyword_terms.update(
                    term for term in normalized_keyword.split()
                    if term not in generic_document_terms and len(term) > 2
                )
            # Also match when users put the loan type and "documents" in an
            # unusual order, such as "loan documents for education".
            match_score = max(
                match_score,
                len(specific_question_terms & specific_keyword_terms),
            )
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
        normalized_question = _normalize(request.question)
        if not any(_normalize(term) in normalized_question for term in _BANKING_SCOPE_TERMS):
            return OUT_OF_SCOPE_ANSWER.get(request.language, OUT_OF_SCOPE_ANSWER["en"]), []
        return NO_MATCH_ANSWER.get(request.language, NO_MATCH_ANSWER["en"]), []

    if any(request.language not in entry["content"] for entry in matched):
        return NO_REVIEWED_ANSWER_IN_LANGUAGE[request.language], []

    answer = "\n\n".join(
        entry["content"][request.language]
        for entry in matched
    )
    source_free_checklists = {
        "loan_documents_agriculture",
        "loan_documents_education",
        "loan_documents_gold",
        "loan_documents_home",
        "loan_documents_vehicle",
    }
    if all(entry["topic"] in source_free_checklists for entry in matched):
        return answer, []

    reference_titles = {
        "en": "Official reference",
        "hi": "\u0906\u0927\u093f\u0915\u093e\u0930\u093f\u0915 \u0938\u0902\u0926\u0930\u094d\u092d",
        "kn": "\u0c85\u0927\u0cbf\u0915\u0cc3\u0924 \u0c89\u0932\u094d\u0932\u0947\u0916",
        "te": "\u0c85\u0927\u0c3f\u0c15\u0c3e\u0c30\u0c3f\u0c15 \u0c38\u0c42\u0c1a\u0c28",
    }
    sources = [
        f"{entry['title'].get(request.language, reference_titles[request.language])}|||{entry['source_url']}"
        if entry.get("source_url") else entry["title"].get(request.language, reference_titles[request.language])
        for entry in matched
    ]
    return answer, sources


def _llm_is_configured() -> bool:
    settings = get_settings()
    if settings.llm_provider == "local":
        return bool(settings.llm_base_url)
    return bool(settings.llm_api_key)


class GuideNotConfiguredError(RuntimeError):
    """Raised when no model is configured and no reviewed answer can cover a query."""


def _redact_secrets(text: str) -> str:
    """Avoid forwarding obvious PIN/OTP/CVV values to a configured model."""
    return re.sub(
        r"(?i)\b(otp|one[- ]time password|upi\s*pin|atm\s*pin|pin|cvv|cvc|security code)"
        r"(\s*(?:is|:|=)\s*|\s+)[0-9][0-9\s-]{2,7}",
        r"\1\2[redacted]",
        text,
    )


def generate_answer(request: GuideRequest) -> tuple[str, list[str]]:
    """Generate a contextual answer, grounded in relevant local references when available."""
    direct_references = retrieve_references(request.question, request.language)
    if (
        direct_references
        and all(entry["topic"].startswith("loan_documents_") for entry in direct_references)
        and all(
            request.language in entry["content"]
            and request.language in entry["title"]
            for entry in direct_references
        )
    ):
        # A directly asked, reviewed checklist should remain available without an
        # AI key, even when earlier turns are present in the conversation.
        return fallback_answer(request, direct_references)

    retrieval_question = " ".join(
        [turn.question for turn in request.history[-3:]] + [request.question]
    )
    references = retrieve_references(retrieval_question, request.language)
    if (
        references
        and not request.history
        and all(entry["topic"].startswith("loan_documents_") for entry in references)
        and all(
            request.language in entry["content"]
            and request.language in entry["title"]
            for entry in references
        )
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
        f"{entry['title'].get(request.language, entry['title']['en'])}: "
        f"{entry['content'].get(request.language, entry['content']['en'])}"
        + (f"\nOfficial source: {entry['source_url']}" if entry.get("source_url") else "")
        for entry in references
    )

    history_messages: list[dict[str, str]] = []
    for turn in request.history[-6:]:
        history_messages.extend((
            {"role": "user", "content": _redact_secrets(turn.question)},
            {"role": "assistant", "content": _redact_secrets(turn.answer)},
        ))
    reference_context = context or (
        "No verified bank-specific reference matched this question. Give only stable, "
        "general banking education and clearly direct the user to the bank or official "
        "government source for current or institution-specific facts."
    )

    completion = client.chat.completions.create(
        model=settings.llm_model,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a careful financial information guide. Reply only in "
                    f"{language_name(request.language)} using simple, beginner-friendly language. "
                    "Answer the user's actual banking question directly. Give numbered steps "
                    "when they ask how to do something. Use the conversation history only to "
                    "resolve follow-up references. If the question is not about banking, "
                    "politely say this Guide only handles banking questions. Never ask for "
                    "or repeat an ATM PIN, UPI PIN, CVV, password, or OTP. Do not invent or "
                    "guess bank-specific rates, fees, eligibility, scheme rules, or policies. "
                    "Only state such details when they are explicitly supported by a relevant "
                    "official reference below; otherwise say you cannot verify them and tell "
                    "the user to check with the relevant bank or official government source. "
                    "For general banking explanations, answer accurately without pretending "
                    "they are a particular bank's policy. Do not add unrelated generic advice.\n\n"
                    f"Relevant reference material:\n{reference_context}"
                ),
            },
            *history_messages,
            {"role": "user", "content": _redact_secrets(request.question)},
        ],
        temperature=0.2,
    )
    answer = completion.choices[0].message.content
    if not answer or not answer.strip():
        raise RuntimeError("The configured language model returned an empty answer.")
    sources = [
        f"{entry['title'].get(request.language, entry['title']['en'])}|||{entry['source_url']}"
        if entry.get("source_url") else entry["title"].get(request.language, entry["title"]["en"])
        for entry in references
    ]
    return answer.strip(), sources

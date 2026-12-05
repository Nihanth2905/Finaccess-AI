import re
import unicodedata
from typing import NotRequired, TypedDict

from openai import OpenAI

from app.config import get_settings
from app.core.language import language_name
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
        "source_url": "https://sbi.bank.in/web/agri-rural/agriculture-banking/crop-loan/kisan-credit-card",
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
                "SBI agriculture/crop loan checklist (requirements depend on the facility):\n\n"
                "KCC / CROP LOAN — SBI lists these documents:\n"
                "• Application form.\n"
                "• Two passport-size photographs.\n"
                "• Proof of landholding certified by the revenue authorities.\n"
                "• Cropping pattern: crops grown and acreage.\n"
                "• Security documents if the loan limit is above the applicable SBI threshold (SBI currently states Rs. 2 lakh / Rs. 3 lakh, as applicable).\n"
                "• Any other document required by the sanction.\n\n"
                "AGRICULTURE TERM LOAN / IRRIGATION PROJECT — SBI additionally lists:\n"
                "• Proof of agricultural land or cultivation.\n"
                "• Any other document required for the specific project or stated in the sanction.\n\n"
                "For tenant farmers, oral lessees, sharecroppers, joint applicants, or SHGs/JLGs, ask the branch what cultivation/tenancy and group papers it needs. Bring originals for verification. SBI's forms page provides individual, non-individual, co-applicant/guarantor, and beneficiary forms in several languages. These lists are SBI-specific and the branch may require additional papers for the particular loan."
            ),
            "te": (
                "SBI agriculture/crop loan checklist (Telugu):\n\n"
                "KCC / CROP LOAN — SBI lists:\n"
                "• Completed application form.\n"
                "• Two passport-size photographs.\n"
                "• Revenue-authority-certified proof of landholding.\n"
                "• Cropping pattern (crops and acreage).\n"
                "• Security documents above the applicable loan limit and any other papers required in the sanction.\n\n"
                "Agriculture term loan/irrigation project may also require proof of agricultural land or cultivation, plus documents specified for the project or in the sanction. Ask the SBI branch what cultivation, tenancy, group, or co-applicant papers apply to your case. SBI may ask for additional documents."
            ),
            "kn": (
                "SBI agriculture/crop loan checklist (Kannada):\n\n"
                "KCC / CROP LOAN — SBI lists:\n"
                "• Completed application form.\n"
                "• Two passport-size photographs.\n"
                "• Revenue-authority-certified proof of landholding.\n"
                "• Cropping pattern (crops and acreage).\n"
                "• Security documents above the applicable loan limit and any other papers required in the sanction.\n\n"
                "Agriculture term loan/irrigation project may also require proof of agricultural land or cultivation, plus documents specified for the project or in the sanction. Ask the SBI branch what cultivation, tenancy, group, or co-applicant papers apply to your case. SBI may ask for additional documents."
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
        "source_url": "https://sbi.bank.in/webfiles/uploads/files/1327494947535_DOCUMENT_CHECK_LIST.pdf",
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
                "SBI car/auto loan checklist (submit the items that apply to your case):\n"
                "ALL APPLICANTS\n"
                "• Completed loan application; borrower and each co-borrower attach 2 photographs.\n"
                "• Identity proof: PAN, passport, driving licence, or voter ID.\n"
                "• Residence proof: recent telephone/electricity bill, property-tax receipt, passport, or voter ID.\n"
                "• Bank statements for the last 6 months.\n"
                "• Personal assets-and-liabilities statement in the bank's format.\n"
                "• Vehicle pro-forma invoice/price quotation and booking receipt.\n\n"
                "SALARIED APPLICANTS\n"
                "• Latest salary slip and employer identity card.\n"
                "• Form 16 or income-tax returns for the last 2 years.\n"
                "• SBI's salary-authority letters, where applicable.\n\n"
                "SELF-EMPLOYED / PROFESSIONAL APPLICANTS\n"
                "• Income-tax returns/assessment orders for the last 2 years.\n"
                "• Certified balance sheets and profit-and-loss accounts for the last 3 years.\n"
                "• Business-address proof and business registration/trade-licence proof.\n"
                "• Certificate of practice and Form 16A/TDS certificate, if applicable.\n\n"
                "USED-CAR TAKEOVER FROM ANOTHER LENDER\n"
                "• Existing sanction letter, loan account statement, RC and insurance copies, foreclosure letter, list of documents held by the current lender, and its NOC undertaking.\n\n"
                "This is SBI's published sample checklist; SBI says the applicable list can be customized. Other banks may require different documents."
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
        "source_url": "https://sbi.bank.in/documents/53471/263971/Home%2BLoan%2BApplication-English.pdf/f5d46151-9626-3aae-917e-499d1ce3d002?download=true&t=1767594853351&version=1.0",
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
                "SBI home-loan preparation checklist (the exact property list depends on the purchase/construction type):\n"
                "• Completed SBI home-loan application and the bank's personal, employment/income, property/loan, and declaration forms. Separate applicant details are required for co-applicants/guarantors where applicable.\n"
                "• Applicant and co-applicant photographs, PAN, and identity/address KYC documents (for example, Aadhaar, passport, voter ID, or driving licence).\n"
                "• Income and employment details for every applicant whose income is used: salary/income proof for salaried applicants; business/profession and financial-income proof for self-employed applicants.\n"
                "• Property papers relevant to the transaction: sale deed/agreement, approved plan/drawings, allotment or builder/society papers and NOC where applicable, cost estimate/valuation for construction, and land-conversion/tax papers if applicable.\n"
                "• Co-applicant/guarantor KYC and income papers when they are part of the application.\n\n"
                "SBI's current application form directs applicants to submit its accompanying Document Checklist. Treat the items above as a preparation list, not a universal final checklist: property type, applicant type, and branch/legal review can add documents."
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
        return NO_MATCH_ANSWER.get(request.language, NO_MATCH_ANSWER["en"]), []

    answer = "\n\n".join(
        entry["content"].get(request.language, entry["content"]["en"])
        for entry in matched
    )
    sources = [
        f"{entry['title'].get(request.language, entry['title']['en'])}|||{entry['source_url']}"
        if entry.get("source_url") else entry["title"].get(request.language, entry["title"]["en"])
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
    retrieval_question = " ".join(
        [turn.question for turn in request.history[-3:]] + [request.question]
    )
    references = retrieve_references(retrieval_question, request.language)
    settings = get_settings()
    if not _llm_is_configured():
        if references and not request.history and request.language == "en":
            return fallback_answer(request, references)
        raise GuideNotConfiguredError(
            "The Guide's AI service is not configured. Set LLM_API_KEY in backend/.env "
            "or configure an OpenAI-compatible LLM_BASE_URL, then restart the backend."
        )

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

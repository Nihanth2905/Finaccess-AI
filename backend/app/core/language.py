from typing import Literal

SUPPORTED_LANGUAGES = {
    "en": "English",
    "hi": "Hindi",
    "kn": "Kannada",
    "te": "Telugu",
}
RiskLevel = Literal["low", "caution", "high"]

PROTECTION_COPY = {
    "en": {
        "otp_pin": "request for OTP or PIN",
        "password_request": "request for a password or card security code",
        "account_threat": "urgent account threat",
        "reward": "unverified reward or prize",
        "remote_access": "request to install an app or share your screen",
        "payment_pressure": "pressure to make a payment",
        "suspicious_url": "unusual or malformed link",
        "insecure_url": "link does not use HTTPS",
        "shortened_url": "shortened link hides its destination",
        "url_credentials": "link contains sign-in information",
        "ip_address_url": "link uses a numeric network address",
        "suspicious_domain": "link uses a placeholder or suspicious domain",
        "brand_impersonation": "link appears to imitate a bank or payment brand",
        "verify": "Verify the request using the phone number or website printed on your bank card or official documents.",
        "secrets": "Do not share your OTP, PIN, password, or card security code.",
        "pause": "Do not click links, install apps, or send money until you have independently verified the request.",
        "safe": "No common warning signs were detected. This does not prove the message is safe.",
        "disclaimer": (
            "This automated check may miss scams or flag legitimate messages. "
            "Do not open links from this check; verify through official channels."
        ),
    },
    "hi": {
        "otp_pin": "OTP या PIN माँगना",
        "password_request": "पासवर्ड या कार्ड का सुरक्षा कोड माँगना",
        "account_threat": "खाता बंद करने की तुरंत धमकी",
        "reward": "बिना पुष्टि का इनाम या नकद लालच",
        "remote_access": "ऐप लगाने या स्क्रीन साझा करने के लिए कहना",
        "payment_pressure": "तुरंत पैसे देने का दबाव",
        "suspicious_url": "असामान्य या गलत लिंक",
        "insecure_url": "यह लिंक HTTPS का उपयोग नहीं करता",
        "shortened_url": "छोटा लिंक असली पते को छिपा सकता है",
        "url_credentials": "लिंक में साइन-इन की जानकारी है",
        "ip_address_url": "लिंक में अंकों वाला नेटवर्क पता है",
        "suspicious_domain": "लिंक में संदिग्ध या उदाहरण वाला डोमेन है",
        "brand_impersonation": "लिंक बैंक या भुगतान सेवा की नकल करता दिखता है",
        "verify": "अनुरोध की पुष्टि बैंक कार्ड या आधिकारिक कागज़ों पर दिए फोन नंबर या वेबसाइट से करें।",
        "secrets": "अपना OTP, PIN, पासवर्ड या कार्ड सुरक्षा कोड किसी को न बताएं।",
        "pause": "अनुरोध की अलग से पुष्टि करने तक लिंक न खोलें, ऐप न लगाएँ और पैसे न भेजें।",
        "safe": "आम खतरे के संकेत नहीं मिले। इसका मतलब यह नहीं कि संदेश सुरक्षित है।",
        "disclaimer": (
            "यह स्वचालित जाँच कुछ धोखों को पहचान नहीं सकती या सही संदेश को गलत बता सकती है। "
            "इस जाँच के लिंक न खोलें; आधिकारिक तरीके से पुष्टि करें।"
        ),
    },
    "te": {
        "otp_pin": "OTP లేదా PIN అడగడం",
        "password_request": "పాస్‌వర్డ్ లేదా కార్డు భద్రతా కోడ్ అడగడం",
        "account_threat": "ఖాతాను నిలిపివేస్తామని అత్యవసర హెచ్చరిక",
        "reward": "ధృవీకరించని బహుమతి లేదా నగదు ప్రలోభం",
        "remote_access": "యాప్ ఇన్‌స్టాల్ చేయమని లేదా స్క్రీన్ పంచుకోమని అడగడం",
        "payment_pressure": "వెంటనే చెల్లించమని ఒత్తిడి",
        "suspicious_url": "అసాధారణమైన లేదా తప్పుగా ఉన్న లింక్",
        "insecure_url": "ఈ లింక్ HTTPS ఉపయోగించడం లేదు",
        "shortened_url": "చిన్న లింక్ గమ్యస్థానాన్ని దాచవచ్చు",
        "url_credentials": "లింక్‌లో సైన్-ఇన్ సమాచారం ఉంది",
        "ip_address_url": "లింక్‌లో సంఖ్యా నెట్‌వర్క్ చిరునామా ఉంది",
        "suspicious_domain": "లింక్‌లో అనుమానాస్పద లేదా ఉదాహరణ డొమైన్ ఉంది",
        "brand_impersonation": "లింక్ బ్యాంక్ లేదా చెల్లింపు సేవలా నటిస్తున్నట్లు కనిపిస్తోంది",
        "verify": "బ్యాంక్ కార్డు లేదా అధికారిక పత్రాల్లో ఉన్న ఫోన్ నంబర్ లేదా వెబ్‌సైట్ ద్వారా అభ్యర్థనను ధృవీకరించండి.",
        "secrets": "మీ OTP, PIN, పాస్‌వర్డ్ లేదా కార్డు భద్రతా కోడ్‌ను ఎవరితోనూ పంచుకోవద్దు.",
        "pause": "అభ్యర్థనను స్వతంత్రంగా ధృవీకరించే వరకు లింక్‌లను తెరవకండి, యాప్‌లను ఇన్‌స్టాల్ చేయకండి లేదా డబ్బు పంపకండి.",
        "safe": "సాధారణ హెచ్చరిక సంకేతాలు కనిపించలేదు. అయినా ఈ సందేశం సురక్షితమని నిర్ధారణ కాదు.",
        "disclaimer": (
            "ఈ ఆటోమేటిక్ పరిశీలన కొన్ని మోసాలను గుర్తించకపోవచ్చు లేదా నిజమైన సందేశాలను "
            "తప్పుగా గుర్తించవచ్చు. ఈ పరిశీలనలోని లింక్‌లను తెరవకండి; అధికారిక మార్గాల ద్వారా "
            "ధృవీకరించండి."
        ),
    },
    "kn": {
        "otp_pin": "OTP ಅಥವಾ PIN ಕೇಳುವುದು",
        "password_request": "ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಕಾರ್ಡ್ ಭದ್ರತಾ ಕೋಡ್ ಕೇಳುವುದು",
        "account_threat": "ಖಾತೆಯನ್ನು ನಿಲ್ಲಿಸುವ ತುರ್ತು ಬೆದರಿಕೆ",
        "reward": "ಪರಿಶೀಲಿಸದ ಬಹುಮಾನ ಅಥವಾ ನಗದು ಆಮಿಷ",
        "remote_access": "ಆ್ಯಪ್ ಸ್ಥಾಪಿಸಲು ಅಥವಾ ಪರದೆ ಹಂಚಿಕೊಳ್ಳಲು ಕೇಳುವುದು",
        "payment_pressure": "ತಕ್ಷಣ ಹಣ ಪಾವತಿಸಲು ಒತ್ತಡ",
        "suspicious_url": "ಅಸಾಮಾನ್ಯ ಅಥವಾ ತಪ್ಪಾದ ಲಿಂಕ್",
        "insecure_url": "ಈ ಲಿಂಕ್ HTTPS ಬಳಸುವುದಿಲ್ಲ",
        "shortened_url": "ಚಿಕ್ಕ ಲಿಂಕ್ ಗಮ್ಯಸ್ಥಾನವನ್ನು ಮರೆಮಾಡಬಹುದು",
        "url_credentials": "ಲಿಂಕ್‌ನಲ್ಲಿ ಸೈನ್-ಇನ್ ಮಾಹಿತಿ ಇದೆ",
        "ip_address_url": "ಲಿಂಕ್‌ನಲ್ಲಿ ಸಂಖ್ಯಾತ್ಮಕ ನೆಟ್‌ವರ್ಕ್ ವಿಳಾಸ ಇದೆ",
        "suspicious_domain": "ಲಿಂಕ್‌ನಲ್ಲಿ ಅನುಮಾನಾಸ್ಪದ ಅಥವಾ ಮಾದರಿ ಡೊಮೇನ್ ಇದೆ",
        "brand_impersonation": "ಲಿಂಕ್ ಬ್ಯಾಂಕ್ ಅಥವಾ ಪಾವತಿ ಸೇವೆಯಂತೆ ನಟಿಸುತ್ತಿರುವಂತೆ ಕಾಣುತ್ತದೆ",
        "verify": "ನಿಮ್ಮ ಬ್ಯಾಂಕ್ ಕಾರ್ಡ್ ಅಥವಾ ಅಧಿಕೃತ ದಾಖಲೆಗಳಲ್ಲಿರುವ ಫೋನ್ ಸಂಖ್ಯೆ ಅಥವಾ ವೆಬ್‌ಸೈಟ್ ಮೂಲಕ ವಿನಂತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
        "secrets": "ನಿಮ್ಮ OTP, PIN, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಕಾರ್ಡ್ ಭದ್ರತಾ ಕೋಡ್ ಅನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
        "pause": "ವಿನಂತಿಯನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸುವವರೆಗೆ ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ, ಆ್ಯಪ್ ಸ್ಥಾಪಿಸಬೇಡಿ ಅಥವಾ ಹಣ ಕಳುಹಿಸಬೇಡಿ.",
        "safe": "ಸಾಮಾನ್ಯ ಎಚ್ಚರಿಕೆ ಸೂಚನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ಇದರಿಂದ ಸಂದೇಶ ಸುರಕ್ಷಿತವೆಂದು ಖಚಿತವಾಗುವುದಿಲ್ಲ.",
        "disclaimer": (
            "ಈ ಸ್ವಯಂಚಾಲಿತ ಪರಿಶೀಲನೆ ಕೆಲವು ಮೋಸಗಳನ್ನು ಗುರುತಿಸದೇ ಇರಬಹುದು ಅಥವಾ ನಿಜವಾದ ಸಂದೇಶಗಳನ್ನು "
            "ತಪ್ಪಾಗಿ ಗುರುತಿಸಬಹುದು. ಈ ಪರಿಶೀಲನೆಯಲ್ಲಿರುವ ಲಿಂಕ್‌ಗಳನ್ನು ತೆರೆಯಬೇಡಿ; ಅಧಿಕೃತ ಮಾರ್ಗಗಳ "
            "ಮೂಲಕ ಪರಿಶೀಲಿಸಿ."
        ),
    },
}


def language_name(code: str) -> str:
    return SUPPORTED_LANGUAGES.get(code, SUPPORTED_LANGUAGES["en"])


def protection_copy(
    language: str,
    signal_codes: list[str],
    risk_level: RiskLevel,
) -> tuple[list[str], list[str]]:
    copy = PROTECTION_COPY.get(language, PROTECTION_COPY["en"])
    signals = [copy.get(code, code.replace("_", " ")) for code in signal_codes]
    if risk_level == "high":
        next_steps = [copy["pause"], copy["secrets"], copy["verify"]]
    elif risk_level == "caution":
        next_steps = [copy["secrets"], copy["verify"]]
    else:
        next_steps = [copy["safe"], copy["verify"]]
    return signals, next_steps


def protection_disclaimer(language: str) -> str:
    return PROTECTION_COPY.get(language, PROTECTION_COPY["en"])["disclaimer"]

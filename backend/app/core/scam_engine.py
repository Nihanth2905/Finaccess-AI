import ipaddress
import logging
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Literal
from urllib.parse import urlsplit

logger = logging.getLogger(__name__)

MESSAGE_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    (
        "otp_pin",
        re.compile(
            r"\b(?:otp|one[- ]time password|upi pin|pin)\b|ಒಟಿಪಿ|ಪಿನ್",
            re.I,
        ),
    ),
    (
        "password_request",
        re.compile(
            r"\b(?:password|passcode|cvv|security code)\b|"
            r"పాస్.?వర్డ్|సీవీవీ|కార్డు భద్రతా కోడ్|"
            r"ಪಾಸ್.?ವರ್ಡ್|ಸಿವಿವಿ|ಕಾರ್ಡ್ ಭದ್ರತಾ ಕೋಡ್",
            re.I,
        ),
    ),
    (
        "account_threat",
        re.compile(
            r"\b(?:account|card).{0,40}"
            r"(?:block(?:ed)?|suspend(?:ed)?|clos(?:e|ed)|expir(?:e|ed))\b|"
            r"(?:ఖాతా|కార్డు).{0,40}(?:బ్లాక్|నిలిపి|మూసి|రద్దు)|"
            r"(?:ಖಾತೆ|ಕಾರ್ಡ್).{0,40}(?:ಬ್ಲಾಕ್|ನಿಲ್ಲಿ|ಮುಚ್ಚಿ|ರದ್ದು)",
            re.I,
        ),
    ),
    (
        "reward",
        re.compile(
            r"\b(?:won|winner|prize|cashback|reward)\b|"
            r"బహుమతి|నగదు బహుమతి|గెలిచారు|"
            r"ಬಹುಮಾನ|ನಗದು ಬಹುಮಾನ|ಗೆದ್ದಿರಿ",
            re.I,
        ),
    ),
    (
        "remote_access",
        re.compile(
            r"\b(?:install|download).{0,40}(?:app|apk|application|screen[- ]share)\b|"
            r"(?:యాప్|అప్లికేషన్).{0,40}(?:ఇన్‌స్టాల్|డౌన్‌లోడ్)|"
            r"(?:ఇన్‌స్టాల్|డౌన్‌లోడ్).{0,40}(?:యాప్|అప్లికేషన్)|"
            r"(?:ಆ್ಯಪ್|ಅಪ್ಲಿಕೇಶನ್).{0,40}(?:ಸ್ಥಾಪಿಸಿ|ಡೌನ್‌ಲೋಡ್)|"
            r"(?:ಸ್ಥಾಪಿಸಿ|ಡೌನ್‌ಲೋಡ್).{0,40}(?:ಆ್ಯಪ್|ಅಪ್ಲಿಕೇಶನ್)|"
            r"స్క్రీన్\s*షేర్|ಪರದೆ\s*ಹಂಚಿ",
            re.I,
        ),
    ),
    (
        "payment_pressure",
        re.compile(
            r"\b(?:pay|transfer|send).{0,30}(?:now|immediately|fee|deposit)\b|"
            r"(?:వెంటనే|తక్షణమే).{0,30}(?:చెల్లించ|పంప)|"
            r"(?:చెల్లించ|పంప).{0,30}(?:వెంటనే|తక్షణమే|ఫీజు)|"
            r"(?:ತಕ್ಷಣ|ಈಗಲೇ).{0,30}(?:ಪಾವತಿಸಿ|ಕಳುಹಿಸಿ)|"
            r"(?:ಪಾವತಿಸಿ|ಕಳುಹಿಸಿ).{0,30}(?:ತಕ್ಷಣ|ಈಗಲೇ|ಶುಲ್ಕ)",
            re.I,
        ),
    ),
]
URL_PATTERN = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")
SHORTENER_HOSTS = {
    "bit.ly",
    "cutt.ly",
    "is.gd",
    "tiny.cc",
    "tinyurl.com",
    "t.co",
}
BRAND_DOMAINS = {
    "sbi": {"sbi.co.in"},
    "hdfc": {"hdfcbank.com"},
    "icici": {"icicibank.com"},
    "axis": {"axisbank.com"},
    "paytm": {"paytm.com"},
    "phonepe": {"phonepe.com"},
    "googlepay": {"google.com", "pay.google.com"},
    "upi": {"npci.org.in", "upi.org.in"},
    "rbi": {"rbi.org.in"},
}
RESERVED_HOST_SUFFIXES = (".example", ".example.com", ".test", ".invalid", ".localhost")


@dataclass(frozen=True)
class ScamAssessment:
    risk_level: Literal["low", "caution", "high"]
    signal_codes: list[str]


def _url_signal_codes(raw_url: str) -> list[str]:
    candidate = raw_url.strip().rstrip(".,!?);]")
    if candidate.lower().startswith("www."):
        candidate = f"http://{candidate}"
    try:
        parsed = urlsplit(candidate)
        host = parsed.hostname
    except ValueError:
        return ["suspicious_url"]

    codes: list[str] = []
    if parsed.scheme not in {"http", "https"} or not host:
        return ["suspicious_url"]
    if parsed.username or parsed.password:
        codes.append("url_credentials")
    if parsed.scheme == "http":
        codes.append("insecure_url")
    if host.lower() in SHORTENER_HOSTS:
        codes.append("shortened_url")
    normalized_host = host.lower().rstrip(".")
    if normalized_host.endswith(RESERVED_HOST_SUFFIXES):
        codes.append("suspicious_domain")
    for brand, official_domains in BRAND_DOMAINS.items():
        if brand in normalized_host and not any(
            normalized_host == domain or normalized_host.endswith(f".{domain}")
            for domain in official_domains
        ):
            codes.append("brand_impersonation")
            break
    try:
        ipaddress.ip_address(host)
    except ValueError:
        pass
    else:
        codes.append("ip_address_url")
    return codes


def inspect_message(
    message: str,
    urls: list[str] | None = None,
    qr_contents: list[str] | None = None,
) -> ScamAssessment:
    """Inspect provided text and URLs locally; this function never opens links."""
    message = message or ""
    supplied_urls = urls or []
    decoded_qr = qr_contents or []
    combined_text = "\n".join([message, *decoded_qr])
    signals = {
        code
        for code, pattern in MESSAGE_PATTERNS
        if pattern.search(combined_text)
    }

    extracted_urls = URL_PATTERN.findall(combined_text)
    all_urls = dict.fromkeys([*supplied_urls, *extracted_urls])
    for url in all_urls:
        signals.update(_url_signal_codes(url))

    high_risk_indicators = {"otp_pin", "password_request"}
    if high_risk_indicators.intersection(signals) or len(signals) >= 2:
        risk_level = "high"
    elif signals:
        risk_level = "caution"
    else:
        risk_level = "low"
    return ScamAssessment(risk_level=risk_level, signal_codes=sorted(signals))


def extract_qr_contents(image_path: str | Path) -> list[str]:
    """Decode QR payloads from an image with OpenCV and pyzbar as fallback."""
    image_path = str(image_path)
    try:
        import cv2
    except ImportError:
        cv2 = None
        logger.info("OpenCV is unavailable for QR decoding.")

    opencv_available = cv2 is not None
    if cv2 is not None:
        try:
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError("The uploaded image could not be read.")
            detector = cv2.QRCodeDetector()
            _, decoded, _, _ = detector.detectAndDecodeMulti(image)
            results = [value.strip() for value in decoded if value and value.strip()]
            if results:
                return results
            single_result, _, _ = detector.detectAndDecode(image)
            if single_result and single_result.strip():
                return [single_result.strip()]
        except (cv2.error, OSError, RuntimeError, TypeError, ValueError) as exc:
            opencv_available = False
            logger.warning("OpenCV QR decoding failed (%s).", type(exc).__name__)

    if not opencv_available:
        logger.info("Trying pyzbar as the QR decoder.")

    try:
        from pyzbar.pyzbar import decode

        from PIL import Image

        with Image.open(image_path) as image:
            return [
                item.data.decode("utf-8", errors="replace").strip()
                for item in decode(image)
                if item.data.strip()
            ]
    except (ImportError, OSError, RuntimeError, ValueError) as exc:
        if opencv_available:
            # OpenCV loaded and found no code; pyzbar is an optional decoder.
            logger.info("Optional pyzbar decoder unavailable (%s).", type(exc).__name__)
            return []
        # QR decoding is optional. Let the image-analysis service continue to OCR
        # so an ordinary screenshot can still be checked without QR dependencies.
        logger.warning("QR decoding is unavailable (%s); continuing with OCR only.", type(exc).__name__)
        return []

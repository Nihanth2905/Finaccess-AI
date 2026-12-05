const messages = {
  en: {
    signals: { otp_pin: "request for OTP or PIN", password_request: "request for a password or card security code", account_threat: "urgent account threat", reward: "unverified reward or prize", remote_access: "request to install an app or share your screen", payment_pressure: "pressure to make a payment", suspicious_url: "unusual or malformed link", insecure_url: "link does not use HTTPS", shortened_url: "shortened link hides its destination", url_credentials: "link contains sign-in information", ip_address_url: "link uses a numeric network address", suspicious_domain: "link uses a placeholder or suspicious domain", brand_impersonation: "link appears to imitate a bank or payment brand" },
    verify: "Verify the request using the phone number or website printed on your bank card or official documents.",
    secrets: "Do not share your OTP, PIN, password, or card security code.",
    pause: "Do not click links, install apps, or send money until you have independently verified the request.",
    safe: "No common warning signs were detected. This does not prove the message is safe.",
    disclaimer: "This automated check may miss scams or flag legitimate messages. Do not open links from this check; verify through official channels."
  },
  hi: {
    signals: { otp_pin: "OTP या PIN माँगना", password_request: "पासवर्ड या कार्ड सुरक्षा कोड माँगना", account_threat: "खाता बंद करने की तुरंत धमकी", reward: "अपुष्ट इनाम या पुरस्कार", remote_access: "ऐप इंस्टॉल करने या स्क्रीन साझा करने का अनुरोध", payment_pressure: "तुरंत भुगतान करने का दबाव", suspicious_url: "असामान्य या गलत लिंक", insecure_url: "लिंक HTTPS का उपयोग नहीं करता", shortened_url: "छोटा लिंक असली पता छिपा सकता है", url_credentials: "लिंक में साइन-इन जानकारी है", ip_address_url: "लिंक में अंकों वाला नेटवर्क पता है", suspicious_domain: "लिंक में संदिग्ध या उदाहरण वाला डोमेन है", brand_impersonation: "लिंक बैंक या भुगतान सेवा की नकल करता दिखता है" },
    verify: "बैंक कार्ड या आधिकारिक दस्तावेज़ पर दिए फ़ोन नंबर या वेबसाइट से अनुरोध की पुष्टि करें।",
    secrets: "अपना OTP, PIN, पासवर्ड या कार्ड सुरक्षा कोड किसी से साझा न करें।",
    pause: "अनुरोध की स्वतंत्र रूप से पुष्टि होने तक लिंक न खोलें, ऐप इंस्टॉल न करें और पैसे न भेजें।",
    safe: "आम चेतावनी संकेत नहीं मिले। इससे यह साबित नहीं होता कि संदेश सुरक्षित है।",
    disclaimer: "यह स्वचालित जाँच कुछ धोखाधड़ी पहचानने में चूक सकती है या सही संदेश को गलत बता सकती है। लिंक न खोलें; आधिकारिक माध्यम से पुष्टि करें।"
  },
  kn: {
    signals: { otp_pin: "OTP ಅಥವಾ PIN ಕೇಳುವುದು", password_request: "ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಕಾರ್ಡ್ ಭದ್ರತಾ ಕೋಡ್ ಕೇಳುವುದು", account_threat: "ಖಾತೆ ಮುಚ್ಚುವ ತುರ್ತು ಬೆದರಿಕೆ", reward: "ಪರಿಶೀಲಿಸದ ಬಹುಮಾನ ಅಥವಾ ನಗದು ಆಮಿಷ", remote_access: "ಆ್ಯಪ್ ಸ್ಥಾಪಿಸಲು ಅಥವಾ ಪರದೆ ಹಂಚಿಕೊಳ್ಳಲು ಕೇಳುವುದು", payment_pressure: "ತಕ್ಷಣ ಹಣ ಪಾವತಿಸಲು ಒತ್ತಡ ಹೇರುವುದು", suspicious_url: "ಅಸಾಮಾನ್ಯ ಅಥವಾ ತಪ್ಪಾದ ಲಿಂಕ್", insecure_url: "ಈ ಲಿಂಕ್ HTTPS ಬಳಸುವುದಿಲ್ಲ", shortened_url: "ಚಿಕ್ಕ ಲಿಂಕ್ ನಿಜವಾದ ವಿಳಾಸವನ್ನು ಮರೆಮಾಡಬಹುದು", url_credentials: "ಲಿಂಕ್‌ನಲ್ಲಿ ಸೈನ್-ಇನ್ ಮಾಹಿತಿ ಇದೆ", ip_address_url: "ಲಿಂಕ್‌ನಲ್ಲಿ ಸಂಖ್ಯಾತ್ಮಕ ನೆಟ್‌ವರ್ಕ್ ವಿಳಾಸ ಇದೆ", suspicious_domain: "ಲಿಂಕ್‌ನಲ್ಲಿ ಅನುಮಾನಾಸ್ಪದ ಅಥವಾ ಮಾದರಿ ಡೊಮೇನ್ ಇದೆ", brand_impersonation: "ಲಿಂಕ್ ಬ್ಯಾಂಕ್ ಅಥವಾ ಪಾವತಿ ಸೇವೆಯಂತೆ ನಟಿಸುತ್ತಿರುವಂತೆ ಕಾಣುತ್ತದೆ" },
    verify: "ಬ್ಯಾಂಕ್ ಕಾರ್ಡ್ ಅಥವಾ ಅಧಿಕೃತ ದಾಖಲೆಗಳಲ್ಲಿರುವ ಫೋನ್ ಸಂಖ್ಯೆ ಅಥವಾ ವೆಬ್‌ಸೈಟ್ ಮೂಲಕ ವಿನಂತಿಯನ್ನು ಪರಿಶೀಲಿಸಿ.",
    secrets: "ನಿಮ್ಮ OTP, PIN, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ ಕಾರ್ಡ್ ಭದ್ರತಾ ಕೋಡ್ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
    pause: "ವಿನಂತಿಯನ್ನು ಸ್ವತಂತ್ರವಾಗಿ ಪರಿಶೀಲಿಸುವವರೆಗೆ ಲಿಂಕ್ ತೆರೆಯಬೇಡಿ, ಆ್ಯಪ್ ಸ್ಥಾಪಿಸಬೇಡಿ ಅಥವಾ ಹಣ ಕಳುಹಿಸಬೇಡಿ.",
    safe: "ಸಾಮಾನ್ಯ ಎಚ್ಚರಿಕೆ ಸೂಚನೆಗಳು ಕಂಡುಬಂದಿಲ್ಲ. ಇದರಿಂದ ಸಂದೇಶ ಸುರಕ್ಷಿತವೆಂದು ಖಚಿತವಾಗುವುದಿಲ್ಲ.",
    disclaimer: "ಈ ಸ್ವಯಂಚಾಲಿತ ಪರಿಶೀಲನೆ ಕೆಲವು ವಂಚನೆಗಳನ್ನು ಪತ್ತೆಹಚ್ಚದೆ ಇರಬಹುದು ಅಥವಾ ಸರಿಯಾದ ಸಂದೇಶವನ್ನು ತಪ್ಪಾಗಿ ಗುರುತಿಸಬಹುದು. ಲಿಂಕ್ ತೆರೆಯದೆ ಅಧಿಕೃತ ಮಾರ್ಗದಲ್ಲಿ ಪರಿಶೀಲಿಸಿ."
  },
  te: {
    signals: { otp_pin: "OTP లేదా PIN అడగడం", password_request: "పాస్‌వర్డ్ లేదా కార్డ్ భద్రతా కోడ్ అడగడం", account_threat: "ఖాతా మూసేస్తామని తక్షణ బెదిరింపు", reward: "ధృవీకరించని బహుమతి లేదా నగదు ఆశ చూపడం", remote_access: "యాప్ ఇన్‌స్టాల్ చేయమని లేదా స్క్రీన్ పంచుకోమని అడగడం", payment_pressure: "వెంటనే చెల్లించమని ఒత్తిడి చేయడం", suspicious_url: "అసాధారణమైన లేదా తప్పుగా ఉన్న లింక్", insecure_url: "ఈ లింక్ HTTPS ఉపయోగించదు", shortened_url: "చిన్న లింక్ అసలు చిరునామాను దాచవచ్చు", url_credentials: "లింక్‌లో సైన్-ఇన్ సమాచారం ఉంది", ip_address_url: "లింక్‌లో సంఖ్యా నెట్‌వర్క్ చిరునామా ఉంది", suspicious_domain: "లింక్‌లో అనుమానాస్పద లేదా ఉదాహరణ డొమైన్ ఉంది", brand_impersonation: "లింక్ బ్యాంక్ లేదా చెల్లింపు సేవలా నటిస్తున్నట్లు కనిపిస్తోంది" },
    verify: "మీ బ్యాంక్ కార్డ్ లేదా అధికారిక పత్రాల్లోని ఫోన్ నంబర్ లేదా వెబ్‌సైట్ ద్వారా అభ్యర్థనను నిర్ధారించండి.",
    secrets: "మీ OTP, PIN, పాస్‌వర్డ్ లేదా కార్డ్ భద్రతా కోడ్‌ను ఎవరితోనూ పంచుకోవద్దు.",
    pause: "అభ్యర్థనను స్వతంత్రంగా నిర్ధారించేవరకు లింక్ తెరవకండి, యాప్ ఇన్‌స్టాల్ చేయకండి లేదా డబ్బు పంపకండి.",
    safe: "సాధారణ హెచ్చరిక సూచనలు కనిపించలేదు. దీనివల్ల సందేశం సురక్షితమని నిర్ధారణ కాదు.",
    disclaimer: "ఈ ఆటోమేటిక్ తనిఖీ కొన్ని మోసాలను గుర్తించకపోవచ్చు లేదా నిజమైన సందేశాన్ని తప్పుగా గుర్తించవచ్చు. లింక్ తెరవకుండా అధికారిక మార్గాల్లో నిర్ధారించండి."
  }
};

export function localizeProtectResult(result, language) {
  if (!result || !Array.isArray(result.signal_codes)) return result;
  const copy = messages[language] || messages.en;
  const signals = result.signal_codes.map((code) => copy.signals[code] || code.replaceAll("_", " "));
  const next_steps = result.risk_level === "high"
    ? [copy.pause, copy.secrets, copy.verify]
    : result.risk_level === "caution"
      ? [copy.secrets, copy.verify]
      : [copy.safe, copy.verify];
  return { ...result, signals, next_steps, disclaimer: copy.disclaimer };
}

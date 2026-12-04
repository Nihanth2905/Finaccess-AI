const en = {
  language: "Language",
  brandTagline: "Simple financial help. Safer decisions.",
  welcome: "How can we help?",
  welcomeDescription: "Ask for banking guidance, get a bank form, or check suspicious messages.",
  guide: "Guide", guideShort: "Bank-related questions", guideIcon: "Ask",
  forms: "Bank forms", formsShort: "Deposit, withdrawal, account and loan", formsIcon: "Form",
  check: "Compare", checkShort: "Compare bank statements", checkIcon: "Bank",
  protect: "Protect", protectShort: "Check a suspicious message", protectIcon: "Safe",
  guideTitle: "Ask the Guide",
  guideDescription: "Ask about loans, banking terms, or government schemes.",
  questionLabel: "What would you like to know?",
  questionPlaceholder: "For example: What should I compare before taking a farm loan?",
  askButton: "Get an answer", asking: "Finding an answer…",
  answerTitle: "Your answer", references: "References", guideErrorTitle: "We could not get an answer",
  checkTitle: "Compare bank statements",
  checkDescription: "Upload at least two bank statements as PDFs or clear photos.",
  uploadDocuments: "Choose bank statements",
  uploadHint: "PDF or clear photos • 2–10 statements • 10 MB per file",
  noFiles: "No bank statements selected yet", selectedFiles: "Selected statements",
  removeFile: "Remove", checkButton: "Compare statements", checking: "Reading and comparing statements…",
  checkErrorTitle: "We could not compare the statements", comparisonTitle: "Statement comparison",
  bank: "Bank", statementPeriod: "Statement period", month: "Month",
  moneyIn: "Money in (credits)", moneyOut: "Money out (debits)",
  bankNotDetected: "Bank not identified", periodNotDetected: "Not detected",
  noTransactions: "No transactions could be totaled reliably.",
  noText: "No readable text. Try a clearer photo or PDF.",
  partialStatement: "Some transaction lines could not be totaled.",
  protectTitle: "Stay safe from scams",
  protectDescription: "Check a message, a web link, or a screenshot before you act.",
  messageTab: "Text message", urlTab: "Web link", imageTab: "Photo or QR",
  messageLabel: "Paste the suspicious message",
  messagePlaceholder: "Paste the SMS or message here. Never enter your PIN or password.",
  urlLabel: "Paste a web link", urlPlaceholder: "https://example.com",
  urlHint: "Only check the link here. We will not open it.",
  imageLabel: "Choose a screenshot or QR photo",
  imageHint: "JPEG, PNG, WEBP, or TIFF • Up to 10 MB.",
  protectButton: "Check for warning signs", imageProtectButton: "Check photo or QR",
  protecting: "Checking…", protectErrorTitle: "We could not check this",
  riskLow: "No common warning signs found", riskCaution: "Be careful",
  riskHigh: "High risk — do not continue", signals: "Warning signs", nextSteps: "What you can do",
  privacyNote: "Your files are processed temporarily and are not saved.",
  footer: "For general information only. Confirm important decisions with your bank or an official source.",
  invalidFileType: "Choose a bank statement as an image or PDF.",
  tooManyFiles: "Choose no more than 10 bank statements.",
  tooLarge: "Each file must be 10 MB or smaller.",
  urlRequired: "Enter a web link to check.",
  imageRequired: "Choose a screenshot or QR image first."
};

const te = {
  ...en,
  language: "భాష",
  brandTagline: "సులభమైన ఆర్థిక సహాయం. సురక్షిత నిర్ణయాలు.",
  welcome: "మేము ఎలా సహాయం చేయగలం?",
  welcomeDescription: "బ్యాంకింగ్ మార్గదర్శనం అడగండి, బ్యాంకు ఫారమ్ తీసుకోండి లేదా సందేశాన్ని పరీక్షించండి.",
  guide: "గైడ్", guideShort: "బ్యాంకుకు సంబంధించి ప్రశ్నలు", guideIcon: "అడగండి",
  forms: "బ్యాంకు ఫారమ్‌లు", formsShort: "డిపాజిట్, ఉపసంహరణ, ఖాతా, రుణం", formsIcon: "ఫారమ్",
  check: "పోల్చండి", checkShort: "బ్యాంకు స్టేట్‌మెంట్లను పోల్చండి", checkIcon: "బ్యాంకు",
  protect: "రక్షణ", protectShort: "అనుమానాస్పద సందేశాన్ని చూడండి", protectIcon: "భద్రం",
  guideTitle: "గైడ్‌ను అడగండి",
  guideDescription: "రుణాలు, బ్యాంకింగ్ లేదా ప్రభుత్వ పథకాల గురించి అడగండి.",
  questionLabel: "మీరు ఏమి తెలుసుకోవాలనుకుంటున్నారు?",
  questionPlaceholder: "ఉదాహరణ: వ్యవసాయ రుణం తీసుకునే ముందు ఏమి పోల్చాలి?",
  askButton: "సమాధానం పొందండి", asking: "సమాధానం వెతుకుతున్నాం…",
  answerTitle: "మీ సమాధానం", references: "ఆధారాలు", guideErrorTitle: "సమాధానం పొందలేకపోయాం",
  privacyNote: "మీ ఫైళ్లు తాత్కాలికంగా మాత్రమే ప్రాసెస్ అవుతాయి; నిల్వ చేయబడవు.",
  footer: "సాధారణ సమాచారం మాత్రమే. ముఖ్యమైన నిర్ణయాల కోసం బ్యాంకు లేదా అధికారిక వనరును సంప్రదించండి."
};

const kn = { ...te, language: "ಭಾಷೆ", welcome: "ನಾವು ಹೇಗೆ ಸಹಾಯ ಮಾಡಬಹುದು?" };
const hi = { ...en, language: "भाषा", welcome: "हम कैसे मदद कर सकते हैं?" };
const ta = { ...en, language: "மொழி", welcome: "நாங்கள் எப்படிச் உதவலாம்?" };

const copy = { en, te, kn, hi, ta };
export function getCopy(language) {
  return copy[language] || te;
}

import { useState } from "react";

const banks = [
  "State Bank of India",
  "Union Bank of India",
  "Canara Bank",
  "Karnataka Grameena Bank",
  "Andhra Pradesh Grameena Vikas Bank",
  "Other public sector / RRB"
];

const formTypes = ["Deposit", "Withdrawal", "Account Opening", "Loan", "KYC"];

const translations = {
  en: {
    title: "Blank bank form", bank: "Bank", form: "Form", generate: "Show blank form",
    guidance: "How to fill this form", account: "Account number", name: "Name of account holder",
    address: "Address", amount: "Amount", amountWords: "Amount in words", date: "Date",
    signature: "Signature / Thumb impression", mobile: "Mobile number", cash: "Cash",
    cheque: "Cheque", denomination: "Denomination details", purpose: "Purpose",
    nominee: "Nominee name", id: "ID proof", addressProof: "Address proof",
    occupation: "Occupation", income: "Annual income", branch: "Branch",
    languageOffer: "Would you like this form in Telugu, English, Hindi, Kannada or Tamil?",
    steps: ["Write your name exactly as in the bank account.", "Enter account number and branch carefully.", "Write amount in figures and words.", "Sign only at the bank counter or when required."],
    bankMissing: "Which bank form do you need? SBI, Canara, Union or Grameena Bank?",
    fatherName: "Father / Husband name",
    photo: "Paste photograph",
    maleFemale: "Male / Female / Other",
    addressShort: "Write complete address",
    encourage: "When you fill carefully, there should be no problem at the bank."
  },
  te: {
    title: "ఖాళీ బ్యాంకు ఫారమ్", bank: "బ్యాంకు", form: "ఫారమ్", generate: "ఖాళీ ఫారమ్ చూపించు",
    guidance: "ఈ ఫారమ్ ఎలా fill చేయాలి", account: "ఖాతా నెంబర్", name: "ఖాతాదారు పేరు",
    address: "చిరునామా", amount: "డబ్బు మొత్తం", amountWords: "మొత్తం అక్షరాల్లో",
    date: "తేదీ", signature: "సంతకం / బొట్టు", mobile: "మొబైల్ నెంబర్", cash: "క్యాష్",
    cheque: "చెక్", denomination: "నోట్ల వివరాలు", purpose: "కారణం",
    nominee: "నామినీ పేరు", id: "గుర్తింపు పత్రం", addressProof: "చిరునామా పత్రం",
    occupation: "ఉద్యోగం", income: "సంవత్సర ఆదాయం", branch: "శాఖ",
    languageOffer: "ఈ ఫారమ్‌ను తెలుగు, ఇంగ్లీష్, హిందీ, కన్నడ లేదా తమిళంలో కావాలా?",
    steps: ["మీ పేరు బ్యాంకు ఖాతాలో ఉన్నట్లు రాయండి.", "ఖాతా నెంబర్ మరియు శాఖను జాగ్రత్తగా రాయండి.", "మొత్తాన్ని అంకెల్లో మరియు అక్షరాల్లో రాయండి.", "అవసరమైన చోట మాత్రమే సంతకం లేదా బొట్టు పెట్టండి."],
    bankMissing: "ఏ బ్యాంకు ఫారమ్ కావాలి? SBI, Canara, Union లేదా Grameena Bank?",
    fatherName: "తండ్రి / భర్త పేరు",
    photo: "ఫోటో అతికించండి",
    maleFemale: "పురుషుడు / స్త్రీ / ఇతర",
    addressShort: "పూర్ణ చిరునామా రాయండి",
    encourage: "మీరు జాగ్రత్తగా fill చేస్తే బ్యాంకులో problem ఉండదు."
  },
  hi: {
    title: "खाली बैंक फॉर्म", bank: "बैंक", form: "फॉर्म", generate: "खाली फॉर्म दिखाएं",

    guidance: "यह फॉर्म कैसे भरें", account: "खाता संख्या", name: "खाता धारक का नाम",
    address: "पता", amount: "राशि", amountWords: "शब्दों में राशि", date: "तारीख",
    signature: "हस्ताक्षर / अंगूठा", mobile: "मोबाइल नंबर", cash: "नकद", cheque: "चेक",
    denomination: "नोटों का विवरण", purpose: "उद्देश्य", nominee: "नॉमिनी का नाम",
    id: "पहचान पत्र", addressProof: "पता प्रमाण", occupation: "व्यवसाय",
    income: "वार्षिक आय", branch: "शाखा",
    languageOffer: "क्या आपको यह फॉर्म तेलुगु, अंग्रेज़ी, हिन्दी, कन्नड़ या तमिल में चाहिए?",
    steps: ["बैंक खाते के अनुसार पूरा नाम लिखें।", "खाता संख्या और शाखा ध्यान से भरें।", "राशि अंक और शब्दों में लिखें।", "जहाँ कहा जाए, वहाँ हस्ताक्षर या अंगूठा लगाएँ।"],
    bankMissing: "किस बैंक का फॉर्म चाहिए? SBI, Canara, Union या Grameena Bank?",
    fatherName: "पिता / पति का नाम", photo: "फोटो लगाएँ",
    maleFemale: "पुरुष / महिला / अन्य", addressShort: "पूरा पता लिखें",
    encourage: "सावधानी से भरें—बैंक में कोई समस्या नहीं होगी।"
  },
  kn: {
    title: "ಖಾಲಿ ಬ್ಯಾಂಕ್ ಫಾರ್ಮ್", bank: "ಬ್ಯಾಂಕ್", form: "ಫಾರ್ಮ್", generate: "ಖಾಲಿ ಫಾರ್ಮ್ ತೋರಿಸಿ",

    guidance: "ಈ ಫಾರ್ಮ್ भरಿಸುವ ವಿಧಾನ", account: "ಖಾತೆ ಸಂಖ್ಯೆ", name: "ಖಾತೆದಾರರ ಹೆಸರು",
    address: "ವಿಳಾಸ", amount: "ಮೊತ್ತ", amountWords: "ಮೊತ್ತವನ್ನು ಅಕ್ಷರಗಳಲ್ಲಿ",
    date: "ದಿನಾಂಕ", signature: "ಸಹಿ / ಹೆಬ್ಬೆರಳು", mobile: "ಮೊಬೈಲ್ ಸಂಖ್ಯೆ", cash: "ನಗದು",
    cheque: "ಚೇಕ್", denomination: "ನೋಟಿನ ವಿವರ", purpose: "ಉದ್ದೇಶ",
    nominee: "ನಾಮಿನಿ ಹೆಸರು", id: "ಗುರುತಿನ ಪುರಾವೆ", addressProof: "ವಿಳಾಸ ಪುರಾವೆ",
    occupation: "ಉದ್ಯೋಗ", income: "ವಾರ್ಷಿಕ ಆದಾಯ", branch: "ಶಾಖೆ",
    languageOffer: "ಈ ಫಾರ್ಮ್ ತೆಲುಗು, ಇಂಗ್ಲಿಷ್, ಹಿಂದಿ, ಕನ್ನಡ ಅಥವಾ ತಮಿಳಿನಲ್ಲಿ ಬೇಕೇ?",
    steps: ["ಹೆಸರು ಬ್ಯಾಂಕ್ ಖಾತೆಯಂತೆ ಬರೆಯಿರಿ.", "ಖಾತೆ ಸಂಖ್ಯೆ ಮತ್ತು ಶಾಖೆಯನ್ನು careful ಆಗಿ ಬರೆಯಿರಿ.", "ಮೊತ್ತವನ್ನು ಅಂಕೆ ಮತ್ತು ಅಕ್ಷರಗಳಲ್ಲಿ ಬರೆಯಿರಿ.", "ಅಗತ್ಯವಿದ್ದಲ್ಲಿ ಮಾತ್ರ ಸಹಿ ಅಥವಾ ಹೆಬ್ಬೆರಳಿಡಿ."],
    bankMissing: "ಯಾವ ಬ್ಯಾಂಕ್ ಫಾರ್ಮ್ ಬೇಕು? SBI, Canara, Union ಅಥವಾ Grameena Bank?",
    fatherName: "ತಂದೆ / ಗಂಡನ ಹೆಸರು", photo: "ಫೋಟೋ ಅಂಟಿಸಿ",
    maleFemale: "ಪುರುಷ / ಮಹಿಳೆ / ಇತರೆ", addressShort: "ಪೂರ್ಣ ವಿಳಾಸ ಬರೆಯಿರಿ",
    encourage: "ಜಾಗರೂಕತೆಯಿಂದ ತುಂಬಿದರೆ ಬ್ಯಾಂಕ್‌ನಲ್ಲಿ ಸಮಸ್ಯೆ ಇರುವುದಿಲ್ಲ."
  },
  ta: {
    title: "வெற்று வங்கி படிவம்", bank: "வங்கி", form: "படிவம்", generate: "வெற்று படிவம் காட்டு",
    guidance: "இந்த படிவத்தை எப்படி நிரப்புவது",
    account: "கணக்கு எண்", name: "கணக்கு வைத்திருப்பவர் பெயர்", address: "முகவரி",
    amount: "தொகை", amountWords: "எழுத்தில் தொகை", date: "தேதி",
    signature: "கையெழுத்து / விரல் ரேகை", mobile: "மொபைல் எண்", cash: "ரொக்கம்",
    cheque: "காசோலை", denomination: "நோட்டு விவரம்", purpose: "காரணம்",
    nominee: "பெயரளிப்பாளர் பெயர்", id: "அடையாள சான்று", addressProof: "முகவரி சான்று",
    occupation: "தொழில்", income: "ஆண்டு வருமானம்", branch: "கிளை",
    languageOffer: "இந்த படிவம் தெலுங்கு, ஆங்கிலம், हिन्दी, ಕನ್ನಡ அல்லது தமிழில் வேண்டுமா?",
    steps: ["வங்கி கணக்கில் உள்ள பெயரையே எழுதவும்.", "கணக்கு எண் மற்றும் கிளையை கவனமாக எழுதவும்.", "தொகையை எண்ணிலும் எழுத்திலும் எழுதவும்.", "தேவைப்படும்போது மட்டுமே கையெழுத்து அல்லது விரல் ரேகை இடவும்."],
    bankMissing: "எந்த வங்கி படிவம் வேண்டும்? SBI, Canara, Union அல்லது Grameena Bank?",
    fatherName: "தந்தை / கணவர் பெயர்", photo: "புகைப்படம் ஒட்டவும்",
    maleFemale: "ஆண் / பெண் / மற்றவர்", addressShort: "முழு முகவரி எழுதவும்",
    encourage: "கவனமாக நிரப்பினால் வங்கியில் சிக்கல் இருக்காது."
  }
};

const guidanceCopy = {
  te: {
    fields: "ప్రతి field ఎలా fill చేయాలి",
    compulsory: "తప్పనిసరి",
    mistakes: "తరచూ చేసే పొరపాట్లు",
    example: "Fill చేసిన ఉదాహరణ",
    warning: "ఫారమ్ మార్పు ఉండవచ్చు. సమర్పించే ముందు బ్యాంకు staff వద్ద ప్రస్తుత ఫారమ్ ఉందో చూసుకోండి.",
    ask: "ఏ field కూడా మళ్లీ వివరంగా చెప్పమంటారా?",
    fill: "మీ వివరాలతో fill చేసి చూపమంటారా?"
  },
  en: {
    fields: "How to fill each field", compulsory: "Compulsory",
    mistakes: "Common mistakes", example: "Simple filled example",
    warning: "The bank may update this form. Please confirm the current form with bank staff before submission.",
    ask: "Would you like me to explain any field again?",
    fill: "Shall I show you how to fill this with your details?"
  },
  hi: {
    fields: "हर field कैसे भरें", compulsory: "अनिवार्य",
    mistakes: "आम गलतियाँ", example: "सरल भरा हुआ उदाहरण",
    warning: "बैंक फॉर्म बदल सकता है। जमा करने से पहले बैंक कर्मचारी से वर्तमान फॉर्म जाँचें।",
    ask: "क्या आप किसी field की फिर से जानकारी चाहते हैं?",
    fill: "क्या मैं आपके विवरण से भरकर दिखाऊँ?"
  },
  kn: {
    fields: "ಪ್ರತಿ field भरಿಸುವುದು", compulsory: "ಕಡ್ಡಾಯ",
    mistakes: "ಸಾಮಾನ್ಯ ತಪ್ಪುಗಳು", example: "ಸರಳವಾಗಿ ತುಂಬಿಸಿದ ಉದಾಹರಣೆ",
    warning: "ಬ್ಯಾಂಕ್ ಫಾರ್ಮ್ ಬದಲಾಗಬಹುದು. ಸಲ್ಲಿಸುವ ಮೊದಲು ಬ್ಯಾಂಕ್ ಸಿಬ್ಬಂದಿಯಿಂದ ಪ್ರಸ್ತುತ ಫಾರ್ಮ್ ಪರಿಶೀಲಿಸಿ.",
    ask: "ಯಾವುದೇ field ಮತ್ತೆ ವಿವರಿಸಬೇಕೇ?",
    fill: "ನಿಮ್ಮ ವಿವರಗಳೊಂದಿಗೆ ತುಂಬಿಸಿ ತೋರಿಸಬೇಕೇ?"
  },
  ta: {
    fields: "ஒவ்வொரு field நிரப்புவது", compulsory: "கட்டாயம்",
    mistakes: "பொதுவான தவறுகள்", example: "எளிய நிரப்பிய உதாரணம்",
    warning: "வங்கி படிவம் மாறலாம். சமர்ப்பிக்கும் முன் வங்கி ஊழியரிடம் தற்போதைய படிவத்தை சரிபார்க்கவும்.",
    ask: "எந்த field மீண்டும் விளக்கச் சொல்கிறீர்களா?",
    fill: "உங்கள் விவரங்களுடன் நிரப்பிக் காட்டலாமா?"
  }
};

export default function BankForms({ language }) {
  const t = translations[language] || translations.te;
  const g = guidanceCopy[language] || guidanceCopy.te;
  const [bank, setBank] = useState("State Bank of India");
  const [form, setForm] = useState("Deposit");

  return (
    <div className="space-y-6">
      <div>
        <span className="section-eyebrow">{t.bank}</span>
        <h2 className="section-title">{t.title}</h2>
      </div>

      <div className="grid gap-4 rounded-2xl bg-slate-50 p-4 sm:grid-cols-2">
        <label className="block">
          <span className="mb-2 block text-sm font-bold text-slate-700">{t.bank}</span>
          <select className="field-control" value={bank} onChange={(event) => setBank(event.target.value)}>
            {banks.map((item) => <option key={item}>{item}</option>)}
          </select>
        </label>
        <label className="block">
          <span className="mb-2 block text-sm font-bold text-slate-700">{t.form}</span>
          <select className="field-control" value={form} onChange={(event) => setForm(event.target.value)}>
            {formTypes.map((item) => <option key={item}>{item}</option>)}
          </select>
        </label>
      </div>

      <BankFormat bank={bank} form={form} t={t} />

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm font-semibold text-slate-600">{t.languageOffer}</p>
      </div>

      <section className="rounded-2xl border border-emerald-200 bg-emerald-50 p-5">
        <h3 className="text-lg font-black text-brand-900">{t.guidance}</h3>
        <ol className="mt-3 list-decimal space-y-2 pl-5 text-slate-700">
          {t.steps.map((step) => <li key={step}>{step}</li>)}
        </ol>
      </section>

      <section className="grid gap-4 lg:grid-cols-3">
        <div className="rounded-2xl border border-slate-200 p-5">
          <h3 className="font-black text-slate-900">{g.fields}</h3>
          <ul className="mt-3 space-y-2 text-sm text-slate-700">
            <li><strong>{t.branch} ({g.compulsory}):</strong> __________________</li>
            <li><strong>{t.account} ({g.compulsory}):</strong> 123456789012</li>
            <li><strong>{t.name} ({g.compulsory}):</strong> __________________</li>
            <li><strong>{t.amount}:</strong> 1,000.00</li>
            <li><strong>{t.amountWords}:</strong> One thousand only</li>
          </ul>
        </div>
        <div className="rounded-2xl border border-slate-200 p-5">
          <h3 className="font-black text-slate-900">{g.mistakes}</h3>
          <ul className="mt-3 list-disc space-y-2 pl-5 text-sm text-slate-700">
            <li>Do not use pencil.</li>
            <li>Do not leave account number or amount unclear.</li>
            <li>Do not sign before checking the final amount.</li>
            <li>Do not overwrite; strike once and initial if needed.</li>
          </ul>
        </div>
        <div className="rounded-2xl border border-slate-200 p-5">
          <h3 className="font-black text-slate-900">{g.example}</h3>
          <p className="mt-3 whitespace-pre-line text-sm leading-6 text-slate-700">
            {t.name}: Ramesh Kumar{"\n"}
            {t.account}: 123456789012{"\n"}
            {t.amount}: 1,000.00{"\n"}
            {t.amountWords}: One thousand only
          </p>
        </div>
      </section>

      <aside className="rounded-2xl border border-amber-300 bg-amber-50 p-4 text-sm leading-6 text-amber-950">
        <strong>{g.warning}</strong>
        <p className="mt-2">{g.ask}</p>
        <p>{g.fill}</p>
        <p className="mt-2 font-bold text-emerald-800">{t.encourage}</p>
      </aside>
    </div>
  );
}

function Boxes({ count = 12 }) {
  return (
    <span className="inline-flex">
      {Array.from({ length: count }).map((_, index) => (
        <span className="inline-block h-6 w-5 border border-slate-500 border-r-0 last:border-r" key={index} />
      ))}
    </span>
  );
}

function BankFormat({ bank, form, t }) {
  if (bank === "Union Bank of India") {
    return (
      <article className="bank-form mx-auto max-w-4xl border-2 border-[#7a1f2b] bg-white p-5 text-slate-950">
        <header className="flex items-center justify-between border-b-2 border-[#7a1f2b] pb-3">
          <div>
            <p className="text-xl font-black text-[#7a1f2b]">Union Bank of India</p>
            <p className="text-xs font-bold">a government of India undertaking</p>
          </div>
          <p className="border border-[#7a1f2b] px-3 py-2 text-sm font-black">{form.toUpperCase()}</p>
        </header>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <BlankField label={`${t.branch} *`} />
          <BlankField label={`${t.date} *`} />
          <BlankField label={`${t.account} *`} />
        </div>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <BlankField label={`${t.name} *`} wide />
          <BlankField label={`${t.mobile} *`} />
          <BlankField label={`${t.address} *`} wide />
          {(form === "Deposit" || form === "Withdrawal") && (
            <>
              <BlankField label={`${t.amount} *`} />
              <BlankField label={`${t.amountWords} *`} />
              <BlankField label={form === "Deposit" ? t.cash : "Withdrawal in cash / cheque"} wide />
            </>
          )}
          {form === "KYC" && (
            <>
              <BlankField label={`${t.id} *`} />
              <BlankField label={`${t.addressProof} *`} />
              <BlankField label="KYC mobile update" />
            </>
          )}
          {form === "Loan" && (
            <>
              <BlankField label={`${t.amount} *`} />
              <BlankField label={`${t.income} *`} />
              <BlankField label={`${t.purpose} *`} wide />
            </>
          )}
        </div>
        <div className="mt-6 grid grid-cols-2 gap-8 border-t border-slate-400 pt-4">
          <BlankField label={t.signature} />
          <BlankField label="Branch stamp / date" />
        </div>
      </article>
    );
  }

  if (bank === "Canara Bank") {
    if (form === "Deposit") {
      return (
        <article className="bank-form mx-auto max-w-4xl border-2 border-sky-950 bg-white p-4">
          <header className="border-b-2 border-sky-950 pb-3 text-center">
            <p className="text-xs font-bold">Canara Bank</p>
            <h3 className="text-xl font-black">CASH / CHEQUE DEPOSIT / PAY-IN SLIP</h3>
            <p className="mt-1 text-sm">పే-ఇన్ స్లిప్ / {t.date}: ____________</p>
          </header>
          <div className="mt-4 grid gap-4 lg:grid-cols-[1fr_260px]">
            <div className="space-y-4">
              <div>{t.branch}: ______________________________</div>
              <div>{t.account}: <Boxes count={16} /></div>
              <BlankField label={`${t.name} / పేరు`} wide />
              <BlankField label={`${t.mobile} / Tel. No.`} />
              <div className="grid grid-cols-2 gap-3">
                <BlankField label={`${t.amount} / మొత్తం`} />
                <BlankField label={`${t.amountWords} / అక్షరాల్లో`} />
              </div>
            </div>
            <table className="h-fit border-collapse text-sm">
              <thead><tr><th className="border border-slate-700 p-2">₹ Note</th><th className="border border-slate-700 p-2">Count</th><th className="border border-slate-700 p-2">₹</th></tr></thead>
              <tbody>{[500,200,100,50,20,10,5].map(note => <tr key={note}><td className="border border-slate-700 p-2">₹ {note}</td><td className="border border-slate-700 p-2">&nbsp;</td><td className="border border-slate-700 p-2">&nbsp;</td></tr>)}</tbody>
            </table>
          </div>
          <div className="mt-5 border-t border-slate-400 pt-4"><p>{t.signature}: __________________</p></div>
        </article>
      );
    }
    return (
      <article className="bank-form mx-auto max-w-4xl border-2 border-sky-950 bg-white p-5">
        <header className="border-b-2 border-sky-950 pb-3">
          <p className="text-lg font-black text-sky-950">CANARA BANK</p>
          <h3 className="mt-1 text-xl font-black">{form.toUpperCase()} APPLICATION</h3>
        </header>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <BlankField label={`${t.branch} *`} />
          <BlankField label={`${t.date} *`} />
          <BlankField label={`${t.name} *`} wide />
          <BlankField label={`${t.account} *`} />
          <BlankField label={`${t.mobile} *`} />
          <BlankField label={`${t.address} *`} wide />
          {form === "KYC" && <><BlankField label={`${t.id} *`} /><BlankField label={`${t.addressProof} *`} /></>}
          {form === "Account Opening" && <><BlankField label={t.occupation} /><BlankField label={t.nominee} /><BlankField label={t.income} /></>}
          {form === "Loan" && <><BlankField label={`${t.amount} *`} /><BlankField label={`${t.purpose} *`} wide /></>}
          {form === "Withdrawal" && <><BlankField label={`${t.amount} *`} /><BlankField label={`${t.amountWords} *`} wide /></>}
        </div>
        <div className="mt-6"><BlankField label={`${t.signature} / Thumb impression`} /></div>
      </article>
    );
  }

  if (bank === "State Bank of India") {
    if (form === "Deposit") {
      return (
        <article className="bank-form mx-auto max-w-4xl border-2 border-sky-800 bg-white p-5">
          <header className="border-b-2 border-sky-700 pb-3 text-center">
            <p className="text-xl font-black text-sky-800">STATE BANK OF INDIA</p>
            <h3 className="mt-1 text-xl font-black">CASH / CHEQUE DEPOSIT SLIP</h3>
            <p className="text-xs">SB / Current / Other Account</p>
          </header>
          <div className="mt-4 grid gap-3 sm:grid-cols-2">
            <BlankField label={`${t.branch} *`} />
            <BlankField label={`${t.date} *`} />
            <BlankField label={`${t.account} *`} />
            <BlankField label={`${t.name} *`} />
          </div>
          <div className="mt-4 grid grid-cols-[1fr_220px] gap-4">
            <div className="space-y-3">
              <BlankField label={`${t.amount} *`} />
              <BlankField label={`${t.amountWords} *`} wide />
              <BlankField label="Cheque number / date / bank" wide />
            </div>
            <table className="border-collapse text-xs">
              <thead><tr><th className="border border-slate-700 p-2">Denomination</th><th className="border border-slate-700 p-2">Pieces</th><th className="border border-slate-700 p-2">Amount</th></tr></thead>
              <tbody>{[2000,500,200,100,50,20,10].map(n=><tr key={n}><td className="border border-slate-700 p-1">₹{n}</td><td className="border border-slate-700 p-1">&nbsp;</td><td className="border border-slate-700 p-1">&nbsp;</td></tr>)}</tbody>
            </table>
          </div>
          <div className="mt-5 border-t border-slate-400 pt-4"><BlankField label={`${t.signature} / teller initials`} /></div>
        </article>
      );
    }
  }

  if (bank === "Andhra Pradesh Grameena Vikas Bank") {
    return (
      <article className="bank-form mx-auto max-w-4xl border-2 border-green-700 bg-[#fffdf7] p-5">
        <header className="border-b-2 border-green-700 pb-3 text-center">
          <p className="text-xl font-black text-green-800">ANDHRA PRAGATHI GRAMEENA BANK</p>
          <h3 className="text-lg font-black">{form.toUpperCase()} APPLICATION / SLIP</h3>
        </header>
        <div className="mt-4 grid gap-3 sm:grid-cols-2">
          <BlankField label={`${t.branch} *`} />
          <BlankField label={`${t.date} *`} />
          <BlankField label={`${t.account} *`} />
          <BlankField label={`${t.name} *`} />
          <BlankField label={`${t.mobile} *`} />
          <BlankField label={`${t.address} *`} wide />
          {form !== "Account Opening" && <BlankField label={`${t.amount} *`} />}
          {form === "Account Opening" && <><BlankField label={t.occupation} /><BlankField label={`${t.id} *`} /><BlankField label={t.nominee} /></>}
        </div>
        <div className="mt-6 grid grid-cols-2 gap-8">
          <BlankField label={t.signature} />
          <BlankField label="Bank official" />
        </div>
      </article>
    );
  }

  if (bank === "Canara Bank" && form === "Deposit") {
    return (
      <article className="bank-form mx-auto max-w-4xl border-2 border-sky-950 bg-white p-4 text-slate-950">
        <header className="border-b-2 border-sky-950 pb-3 text-center">
          <p className="text-xs font-bold">Canara Bank</p>
          <h3 className="text-xl font-black">CASH / CHEQUE DEPOSIT / PAY-IN SLIP</h3>
          <p className="mt-1 text-sm">పే-ఇన్ స్లిప్ / {t.date}: ____________</p>
        </header>
        <div className="mt-4 grid gap-4 lg:grid-cols-[1fr_260px]">
          <div className="space-y-4">
            <div>{t.branch}: ______________________________</div>
            <div>{t.account}: <Boxes count={16} /></div>
            <BlankField label={`${t.name} / పేరు`} wide />
            <BlankField label={`${t.mobile} / Tel. No.`} />
            <div className="grid grid-cols-2 gap-3">
              <BlankField label={`${t.amount} / మొత్తం`} />
              <BlankField label={`${t.amountWords} / అక్షరాల్లో`} />
            </div>
          </div>
          <table className="h-fit border-collapse text-sm">
            <thead><tr><th className="border border-slate-700 p-2">₹ Note</th><th className="border border-slate-700 p-2">Count</th><th className="border border-slate-700 p-2">₹</th></tr></thead>
            <tbody>{[500,200,100,50,20,10,5].map((note)=><tr key={note}><td className="border border-slate-700 p-2">₹ {note}</td><td className="border border-slate-700 p-2">&nbsp;</td><td className="border border-slate-700 p-2">&nbsp;</td></tr>)}</tbody>
          </table>
        </div>
        <div className="mt-5 border-t border-slate-400 pt-4"><p>{t.signature}: __________________</p></div>
      </article>
    );
  }

  if (bank === "State Bank of India" && form === "Account Opening") {
    return (
      <article className="bank-form mx-auto max-w-4xl border-2 border-slate-800 bg-white p-5 text-slate-950">
        <header className="flex items-center justify-between border-b-2 border-sky-700 pb-3">
          <div><p className="text-xl font-black text-sky-800">STATE BANK OF INDIA</p><p className="text-xs">ACCOUNT OPENING FORM — FOR INDIVIDUALS</p></div>
          <div className="text-right text-xs">CIDC: ____________<br />CIF: ____________</div>
        </header>
        <div className="mt-4 grid gap-3 sm:grid-cols-3">
          <BlankField label={`${t.branch} / శాఖ`} />
          <BlankField label="Account / Account type" />
          <BlankField label={t.date} />
        </div>
        <h4 className="mt-5 border-y border-slate-500 bg-slate-100 px-2 py-1 font-bold">(A) Personal Details</h4>
        <div className="mt-3 grid gap-3 sm:grid-cols-3">
          <BlankField label="Title / పేరు ముందు" />
          <BlankField label="First Name" />
          <BlankField label="Middle / Last Name" />
          <BlankField label={t.fatherName} />
          <BlankField label="Date of Birth" />
          <BlankField label={t.maleFemale} />
        </div>
        <h4 className="mt-5 border-y border-slate-500 bg-slate-100 px-2 py-1 font-bold">(B) Residential Address</h4>
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <BlankField label="Address Line 1" wide />
          <BlankField label="Address Line 2" wide />
          <BlankField label="Village / City" />
          <BlankField label="PIN / Taluka / District" />
          <BlankField label={t.mobile} />
          <BlankField label="e-mail" />
        </div>
        <h4 className="mt-5 border-y border-slate-500 bg-slate-100 px-2 py-1 font-bold">(C) Documents and Nomination</h4>
        <div className="mt-3 grid gap-3 sm:grid-cols-2">
          <BlankField label={`${t.id} — Aadhaar / PAN / Voter ID`} />
          <BlankField label={t.addressProof} />
          <BlankField label={t.nominee} />
          <BlankField label={`${t.nominee} Aadhaar / Relation`} />
        </div>
        <div className="mt-6 flex justify-end"><BlankField label={t.signature} /></div>
      </article>
    );
  }

  if ((bank.includes("Grameena") || bank.includes("RRB")) && form === "Deposit") {
    return (
      <article className="bank-form mx-auto max-w-3xl border-2 border-amber-800 bg-white p-5 text-slate-950">
        <header className="border-b-2 border-amber-700 pb-3 text-center">
          <p className="text-lg font-black">{bank}</p>
          <h3 className="text-xl font-black">DEPOSIT SLIP / డిపాజిట్ స్లిప్</h3>
        </header>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <BlankField label={`${t.branch} / शाखా`} />
          <BlankField label={t.date} />
          <BlankField label={`${t.account} / ఖాతా నెంబర్`} wide />
          <BlankField label={`${t.name} / ఖాతాదారు పేరు`} wide />
        </div>
        <table className="mt-5 w-full border-collapse text-sm">
          <thead><tr><th className="border border-slate-700 p-2">Denomination</th><th className="border border-slate-700 p-2">No. of Notes</th><th className="border border-slate-700 p-2">Amount ₹</th></tr></thead>
          <tbody>{[500,200,100,50,20,10].map((n)=><tr key={n}><td className="border border-slate-700 p-2">₹ {n}</td><td className="border border-slate-700 p-2">&nbsp;</td><td className="border border-slate-700 p-2">&nbsp;</td></tr>)}</tbody>
        </table>
        <div className="mt-4 grid gap-4 sm:grid-cols-2">
          <BlankField label={`${t.amountWords} / A/C మొత్తం`} />
          <BlankField label={t.signature} />
        </div>
      </article>
    );
  }

  return (
    <article className="bank-form mx-auto max-w-4xl border-2 border-slate-700 bg-white p-5 text-slate-950">
      <header className="border-b-2 border-slate-700 pb-3 text-center">
        <p className="text-sm font-bold tracking-wide">{bank}</p>
        <h3 className="mt-1 text-2xl font-black">{form.toUpperCase()} FORM</h3>
        <p className="mt-1 text-sm">{t.branch}: ______________________ &nbsp; {t.date}: __________</p>
      </header>
      <div className="mt-5 grid gap-4 sm:grid-cols-2">
        <BlankField label={`${t.account} *`} />
        <BlankField label={`${t.name} *`} wide />
        <BlankField label={`${t.mobile} *`} />
        <BlankField label={t.address} wide />
        {form === "Withdrawal" && <><BlankField label={`${t.amount} *`} /><BlankField label={t.amountWords} wide /></>}
        {form === "KYC" && <><BlankField label={`${t.id} *`} /><BlankField label={t.addressProof} wide /></>}
        {form === "Loan" && <><BlankField label={`${t.amount} *`} /><BlankField label={t.income} /><BlankField label={t.purpose} wide /></>}
      </div>
      <div className="mt-6 border-t border-slate-300 pt-4"><BlankField label={t.signature} /></div>
    </article>
  );
}

function BlankField({ label, wide = false }) {
  return (
    <div className={wide ? "sm:col-span-2" : ""}>
      <p className="mb-2 text-sm font-bold">{label}</p>
      <div className="min-h-12 border-b-2 border-slate-400" />
    </div>
  );
}

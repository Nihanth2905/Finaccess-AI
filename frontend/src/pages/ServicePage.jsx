import { useState } from "react";
import { Link } from "react-router-dom";

import LanguageSwitcher from "../components/LanguageSwitcher";
import { getCopy } from "../services/copy";

export default function ServicePage({ titleKey, descriptionKey, children }) {
  const [language, setLanguage] = useState("en");
  const text = getCopy(language);

  return (
    <main className="min-h-screen bg-[#f5f8f6]" lang={language}>
      <header className="bg-brand-900 px-4 py-4 text-white sm:px-6 lg:px-8">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4">
          <Link className="text-lg font-extrabold" to="/">FinAccess AI</Link>
          <div className="flex flex-wrap items-center gap-3">
            <LanguageSwitcher label={text.language} value={language} onChange={setLanguage} />
            <Link className="rounded-lg px-3 py-2 text-sm font-bold text-emerald-100 hover:bg-white/10" to="/">
              {text.serviceBack}
            </Link>
          </div>
        </div>
      </header>
      <div className="mx-auto max-w-6xl px-4 py-8 sm:px-6 lg:px-8">
        <p className="section-eyebrow">FinAccess AI</p>
        <h1 className="section-title">{text[titleKey]}</h1>
        <p className="mt-3 max-w-2xl leading-7 text-slate-600">{text[descriptionKey]}</p>
        <section className="mt-7 rounded-3xl border border-slate-200/80 bg-white p-5 shadow-sm sm:p-8">
          {children(language)}
        </section>
      </div>
    </main>
  );
}

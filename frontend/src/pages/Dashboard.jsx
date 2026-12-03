import { useState } from "react";

import Check from "../components/Check";
import Guide from "../components/Guide";
import LanguageSwitcher from "../components/LanguageSwitcher";
import Protect from "../components/Protect";
import { getCopy } from "../services/copy";

const moduleIds = ["guide", "check", "protect"];

function BrandMark() {
  return (
    <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-white shadow-sm">
      <img alt="FinAccess AI logo" className="h-8 w-8" src="/finaccess-logo.svg" />
    </span>
  );
}

function ModuleIcon({ id, text }) {
  return (
    <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-emerald-50 text-xs font-extrabold text-brand-800">
      {text[`${id}Icon`]}
    </span>
  );
}

export default function Dashboard() {
  const [activeModule, setActiveModule] = useState("guide");
  const [language, setLanguage] = useState("en");
  const text = getCopy(language);

  const labels = {
    guide: { title: text.guide, description: text.guideShort },
    check: { title: text.check, description: text.checkShort },
    protect: { title: text.protect, description: text.protectShort }
  };

  return (
    <main className="min-h-screen bg-[#f5f8f6]">
      <header className="border-b border-white/10 bg-brand-900 text-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-4 px-4 py-4 sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <BrandMark />
            <div>
              <p className="text-lg font-extrabold tracking-tight sm:text-xl">FinAccess AI</p>
              <p className="text-xs text-emerald-100 sm:text-sm">{text.brandTagline}</p>
            </div>
          </div>
          <LanguageSwitcher label={text.language} value={language} onChange={setLanguage} />
        </div>
      </header>

      <div className="mx-auto max-w-6xl px-4 pb-10 pt-8 sm:px-6 sm:pt-12 lg:px-8">
        <section className="mb-7 max-w-3xl">
          <p className="section-eyebrow">{text.brandTagline}</p>
          <h1 className="mt-2 text-3xl font-black tracking-tight text-slate-950 sm:text-4xl">{text.welcome}</h1>
          <p className="mt-3 text-base leading-7 text-slate-600 sm:text-lg">{text.welcomeDescription}</p>
        </section>

        <nav aria-label="FinAccess services" className="mb-5 grid grid-cols-1 gap-3 sm:grid-cols-3" role="tablist">
          {moduleIds.map((id) => {
            const active = activeModule === id;
            return (
              <button
                aria-controls="active-service-panel"
                aria-selected={active}
                className={`flex min-h-20 items-center gap-3 rounded-2xl border px-4 py-3 text-left transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand-700 sm:min-h-24 sm:px-5 ${
                  active
                    ? "border-brand-700 bg-brand-700 text-white shadow-lg shadow-emerald-950/10"
                    : "border-slate-200 bg-white text-slate-800 shadow-sm hover:border-brand-200 hover:bg-emerald-50/50"
                }`}
                key={id}
                id={`service-tab-${id}`}
                onClick={() => setActiveModule(id)}
                role="tab"
                type="button"
              >
                {active ? (
                  <span className="flex h-10 w-10 shrink-0 items-center justify-center rounded-xl bg-white/15 text-xs font-extrabold">
                    {text[`${id}Icon`]}
                  </span>
                ) : <ModuleIcon id={id} text={text} />}
                <span className="min-w-0">
                  <span className="block text-base font-extrabold sm:text-lg">{labels[id].title}</span>
                  <span className={`mt-0.5 block text-sm ${active ? "text-emerald-100" : "text-slate-500"}`}>
                    {labels[id].description}
                  </span>
                </span>
                <span aria-hidden="true" className={`ml-auto text-xl ${active ? "text-emerald-100" : "text-slate-300"}`}>›</span>
              </button>
            );
          })}
        </nav>

        <section
          aria-label={labels[activeModule].title}
          aria-labelledby={`service-tab-${activeModule}`}
          className="min-h-[460px] rounded-3xl border border-slate-200/80 bg-white p-5 shadow-sm sm:p-8 lg:p-10"
          id="active-service-panel"
          role="tabpanel"
        >
          {activeModule === "guide" && <Guide language={language} />}
          {activeModule === "check" && <Check language={language} />}
          {activeModule === "protect" && <Protect language={language} />}
        </section>

        <footer className="mt-6 flex flex-col gap-3 border-t border-slate-200 pt-5 text-xs leading-5 text-slate-500 sm:flex-row sm:items-center sm:justify-between">
          <p>{text.footer}</p>
          <p className="shrink-0">{text.privacyNote}</p>
        </footer>
      </div>
    </main>
  );
}

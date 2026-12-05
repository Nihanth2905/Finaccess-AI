import { useCallback, useEffect, useRef, useState } from "react";

import AlertCard from "./AlertCard";
import { analyzeMessage, analyzeProtectionImage } from "../services/api";
import { getCopy } from "../services/copy";
import { localizeProtectResult } from "../services/protectCopy";

const modes = ["message", "url", "image"];
const MAX_IMAGE_BYTES = 10 * 1024 * 1024;
const ACCEPTED_IMAGE_TYPES = new Set(["image/jpeg", "image/png", "image/webp", "image/tiff"]);
const ACCEPTED_IMAGE_EXTENSIONS = /\.(jpe?g|png|webp|tiff?)$/i;

function riskPresentation(riskLevel, text) {
  if (riskLevel === "high") return { tone: "danger", title: text.riskHigh };
  if (riskLevel === "caution") return { tone: "warning", title: text.riskCaution };
  return { tone: "success", title: text.riskLow };
}

export default function Protect({ language }) {
  const text = getCopy(language);
  const [mode, setMode] = useState("message");
  const [message, setMessage] = useState("");
  const [urlText, setUrlText] = useState("");
  const [image, setImage] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [errorKey, setErrorKey] = useState("");
  const [loading, setLoading] = useState(false);
  const requestId = useRef(0);
  const currentLanguage = useRef(language);

  const runAnalysis = useCallback(async (submission, responseLanguage) => {
    const currentRequestId = ++requestId.current;
    setError("");
    setErrorKey("");
    setResult(null);
    setLoading(true);
    try {
      const nextResult = submission.mode === "image"
        ? await analyzeProtectionImage(submission.image, responseLanguage)
        : await analyzeMessage(
          submission.mode === "message" ? submission.message.trim() : "",
          submission.mode === "url"
            ? submission.urlText.split(/\s+/).map((value) => value.trim()).filter(Boolean)
            : [],
          responseLanguage
        );
      if (requestId.current === currentRequestId) {
        setResult(localizeProtectResult(nextResult, currentLanguage.current));
      }
    } catch (requestError) {
      if (requestId.current === currentRequestId) {
        setErrorKey(requestError.copyKey || "");
        setError(requestError.copyKey ? "" : requestError.message);
      }
    } finally {
      if (requestId.current === currentRequestId) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    currentLanguage.current = language;
    setError("");
    setResult((current) => localizeProtectResult(current, language));
  }, [language]);

  function resetResult() {
    requestId.current += 1;
    setResult(null);
    setError("");
    setErrorKey("");
    setLoading(false);
  }

  function submit(event) {
    event.preventDefault();
    resetResult();

    if (mode === "url" && !urlText.trim()) {
      setErrorKey("urlRequired");
      return;
    }
    if (mode === "image" && !image) {
      setErrorKey("imageRequired");
      return;
    }

    const submission = { mode, message, urlText, image, language };
    void runAnalysis(submission, language);
  }

  const presentation = result ? riskPresentation(result.risk_level, text) : null;

  return (
    <div className="space-y-6">
      <div className="max-w-2xl">
        <span className="section-eyebrow">{text.protect}</span>
        <h2 className="section-title">{text.protectTitle}</h2>
        <p className="mt-2 text-base leading-7 text-slate-600">{text.protectDescription}</p>
      </div>

      <div className="grid grid-cols-3 gap-2 rounded-2xl bg-slate-100 p-1.5" role="tablist" aria-label={text.protectTitle}>
        {modes.map((item) => {
          const label = item === "message" ? text.messageTab : item === "url" ? text.urlTab : text.imageTab;
          return (
            <button
              aria-selected={mode === item}
              className={`min-h-11 rounded-xl px-2 py-2 text-sm font-bold transition focus-visible:outline focus-visible:outline-2 focus-visible:outline-brand-700 ${
                mode === item ? "bg-white text-brand-800 shadow-sm" : "text-slate-600 hover:text-slate-900"
              }`}
              key={item}
              onClick={() => {
                setMode(item);
                resetResult();
              }}
              role="tab"
              type="button"
            >
              {label}
            </button>
          );
        })}
      </div>

      <form className="space-y-4" onSubmit={submit}>
        {mode === "message" && (
          <div className="space-y-2">
            <label className="block text-base font-semibold text-slate-800" htmlFor="protect-message">{text.messageLabel}</label>
            <textarea
              id="protect-message"
              className="field-control min-h-36 resize-y"
              maxLength={10000}
              onChange={(event) => {
                setMessage(event.target.value);
                resetResult();
              }}
              placeholder={text.messagePlaceholder}
              value={message}
            />
          </div>
        )}
        {mode === "url" && (
          <div className="space-y-2">
            <label className="block text-base font-semibold text-slate-800" htmlFor="protect-url">{text.urlLabel}</label>
            <textarea
              id="protect-url"
              className="field-control min-h-28 resize-y"
              maxLength={4096}
              onChange={(event) => {
                setUrlText(event.target.value);
                resetResult();
              }}
              placeholder={text.urlPlaceholder}
              value={urlText}
            />
            <p className="text-sm text-slate-500">{text.urlHint}</p>
          </div>
        )}
        {mode === "image" && (
          <label className="upload-zone block cursor-pointer rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 p-6 text-center hover:border-brand-600 hover:bg-emerald-50/60">
            <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white text-brand-700 shadow-sm" aria-hidden="true">
              <svg viewBox="0 0 24 24" fill="none" className="h-6 w-6" stroke="currentColor" strokeWidth="1.8">
                <rect x="3.5" y="4.5" width="17" height="15" rx="2" />
                <circle cx="9" cy="10" r="1.5" />
                <path strokeLinecap="round" strokeLinejoin="round" d="m5 17 4.5-4 3 2 2.5-2 4 4" />
              </svg>
            </span>
            <span className="mt-4 block font-bold text-slate-900">{text.imageLabel}</span>
            <span className="mt-1 block text-sm text-slate-500">{text.imageHint}</span>
            {image && <span className="mt-3 block truncate text-sm font-semibold text-brand-800">{image.name}</span>}
            <input
              accept=".jpg,.jpeg,.png,.webp,.tif,.tiff,image/jpeg,image/png,image/webp,image/tiff"
              className="sr-only"
              onChange={(event) => {
                const nextImage = event.target.files?.[0] || null;
                resetResult();
                if (nextImage && !ACCEPTED_IMAGE_TYPES.has(nextImage.type) && !ACCEPTED_IMAGE_EXTENSIONS.test(nextImage.name)) {
                  setErrorKey("unsupportedImageType");
                  setImage(null);
                } else if (nextImage && nextImage.size > MAX_IMAGE_BYTES) {
                  setErrorKey("tooLarge");
                  setImage(null);
                } else {
                  setImage(nextImage);
                }
                event.target.value = "";
              }}
              type="file"
            />
          </label>
        )}
        <button
          className="primary-button min-h-12 w-full sm:w-auto"
          disabled={loading || (mode === "message" && !message.trim())}
          type="submit"
        >
          {loading ? text.protecting : mode === "image" ? text.imageProtectButton : text.protectButton}
        </button>
      </form>

      {(error || errorKey) && (
        <AlertCard title={text.protectErrorTitle} tone="danger">
          {errorKey ? text[errorKey] : error}
        </AlertCard>
      )}
      {result && (
        <AlertCard title={presentation.title} tone={presentation.tone}>
          {result.signals?.length > 0 && (
            <div className="mt-3">
              <h3 className="font-bold">{text.signals}</h3>
              <ul className="mt-1 list-disc space-y-1 pl-5">
                {result.signals.map((signal, index) => <li key={`${signal}-${index}`}>{signal}</li>)}
              </ul>
            </div>
          )}
          <div className="mt-4">
            <h3 className="font-bold">{text.nextSteps}</h3>
            <ul className="mt-1 list-disc space-y-1 pl-5">
              {result.next_steps?.map((step, index) => <li key={`${step}-${index}`}>{step}</li>)}
            </ul>
          </div>
          <p className="mt-4 border-t border-current/10 pt-3 text-xs leading-5">{result.disclaimer}</p>
        </AlertCard>
      )}
    </div>
  );
}

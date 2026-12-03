import { useCallback, useEffect, useRef, useState } from "react";

import AlertCard from "./AlertCard";
import { compareStatements } from "../services/api";
import { getCopy } from "../services/copy";

const MAX_FILE_BYTES = 10 * 1024 * 1024;
const MAX_FILES = 10;
const MIN_FILES = 2;
const ACCEPTED_TYPES = new Set(["image/jpeg", "image/png", "image/webp", "image/tiff", "application/pdf"]);
const ACCEPTED_EXTENSIONS = /\.(jpe?g|png|webp|tiff?|pdf)$/i;

const LOCALES = { en: "en-IN", te: "te-IN", kn: "kn-IN" };

function formatMonth(month, language) {
  const date = new Date(`${month}-01T00:00:00`);
  return new Intl.DateTimeFormat(LOCALES[language] || LOCALES.en, {
    month: "short",
    year: "numeric"
  }).format(date);
}

function formatDate(value, language) {
  const date = new Date(`${value}T00:00:00`);
  if (Number.isNaN(date.getTime())) return value;
  return new Intl.DateTimeFormat(LOCALES[language] || LOCALES.en, {
    day: "numeric",
    month: "short",
    year: "numeric"
  }).format(date);
}

function formatAmount(amount, language) {
  return new Intl.NumberFormat(LOCALES[language] || LOCALES.en, {
    style: "currency",
    currency: "INR"
  }).format(amount);
}

export default function Check({ language = "en" }) {
  const text = getCopy(language);
  const [files, setFiles] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const requestId = useRef(0);
  const lastSubmission = useRef(null);

  const runComparison = useCallback(async (selectedFiles, responseLanguage) => {
    const currentRequestId = ++requestId.current;
    setError("");
    setResult(null);
    setLoading(true);
    try {
      const nextResult = await compareStatements(selectedFiles, responseLanguage);
      if (requestId.current === currentRequestId) {
        setResult(nextResult);
      }
    } catch (requestError) {
      if (requestId.current === currentRequestId) {
        setError(requestError.message);
      }
    } finally {
      if (requestId.current === currentRequestId) {
        setLoading(false);
      }
    }
  }, []);

  useEffect(() => {
    const submission = lastSubmission.current;
    if (!submission || submission.language === language) return;
    submission.language = language;
    void runComparison(submission.files, language);
  }, [language, runComparison]);

  function resetComparison() {
    requestId.current += 1;
    lastSubmission.current = null;
    setResult(null);
    setError("");
    setLoading(false);
  }

  function addFiles(fileList) {
    const incoming = Array.from(fileList || []);
    resetComparison();

    if (files.length + incoming.length > MAX_FILES) {
      setError(text.tooManyFiles);
      return;
    }
    const invalidType = incoming.find((file) => !ACCEPTED_TYPES.has(file.type) && !ACCEPTED_EXTENSIONS.test(file.name));
    if (invalidType) {
      setError(text.invalidFileType);
      return;
    }
    const tooLarge = incoming.find((file) => file.size > MAX_FILE_BYTES);
    if (tooLarge) {
      setError(text.tooLarge);
      return;
    }
    setFiles((current) => [...current, ...incoming]);
  }

  function removeFile(indexToRemove) {
    setFiles((current) => current.filter((_, index) => index !== indexToRemove));
    resetComparison();
  }

  function submit(event) {
    event.preventDefault();
    if (files.length < MIN_FILES) return;
    const selectedFiles = [...files];
    lastSubmission.current = { files: selectedFiles, language };
    void runComparison(selectedFiles, language);
  }

  const rows = result?.statements?.flatMap((statement) => (
    statement.monthly_summary.length
      ? statement.monthly_summary.map((summary) => ({ statement, summary }))
      : [{ statement, summary: null }]
  )) ?? [];

  return (
    <div className="space-y-6">
      <div className="max-w-2xl">
        <span className="section-eyebrow">{text.check}</span>
        <h2 className="section-title">{text.checkTitle}</h2>
        <p className="mt-2 text-base leading-7 text-slate-600">{text.checkDescription}</p>
      </div>

      <form className="space-y-5" onSubmit={submit}>
        <label className="upload-zone group block cursor-pointer rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 px-5 py-8 text-center transition hover:border-brand-600 hover:bg-emerald-50/60">
          <span className="mx-auto flex h-12 w-12 items-center justify-center rounded-2xl bg-white text-brand-700 shadow-sm" aria-hidden="true">
            <svg viewBox="0 0 24 24" fill="none" className="h-6 w-6" stroke="currentColor" strokeWidth="1.8">
              <path strokeLinecap="round" strokeLinejoin="round" d="M12 16V4m0 0L7.5 8.5M12 4l4.5 4.5M4 15.5v3A1.5 1.5 0 005.5 20h13a1.5 1.5 0 001.5-1.5v-3" />
            </svg>
          </span>
          <span className="mt-4 block text-lg font-bold text-slate-900">{text.uploadDocuments}</span>
          <span className="mt-1 block text-sm text-slate-500">{text.uploadHint}</span>
          <input
            accept=".jpg,.jpeg,.png,.webp,.tif,.tiff,.pdf,image/jpeg,image/png,image/webp,image/tiff,application/pdf"
            className="sr-only"
            multiple
            onChange={(event) => {
              addFiles(event.target.files);
              event.target.value = "";
            }}
            type="file"
          />
        </label>

        <div aria-live="polite">
          <h3 className="mb-2 text-sm font-bold text-slate-700">
            {files.length ? `${text.selectedFiles} (${files.length})` : text.noFiles}
          </h3>
          {files.length > 0 && (
            <ul className="space-y-2">
              {files.map((file, index) => (
                <li className="flex items-center justify-between gap-3 rounded-xl border border-slate-200 bg-white px-3 py-2.5" key={`${file.name}-${file.size}-${index}`}>
                  <span className="min-w-0 truncate text-sm font-medium text-slate-700">{file.name}</span>
                  <button
                    className="shrink-0 rounded-lg px-3 py-2 text-sm font-semibold text-rose-700 hover:bg-rose-50 focus-visible:outline focus-visible:outline-2 focus-visible:outline-rose-600"
                    onClick={() => removeFile(index)}
                    type="button"
                  >
                    {text.removeFile}
                  </button>
                </li>
              ))}
            </ul>
          )}
        </div>

        <button className="primary-button min-h-12 w-full sm:w-auto" disabled={loading || files.length < MIN_FILES} type="submit">
          {loading ? text.checking : text.checkButton}
        </button>
      </form>

      {error && <AlertCard title={text.checkErrorTitle} tone="danger">{error}</AlertCard>}
      {result && (
        <AlertCard title={text.comparisonTitle} tone="info">
          <div className="overflow-x-auto">
            <table className="w-full min-w-[700px] border-collapse text-left text-sm">
              <thead>
                <tr className="border-b border-slate-300 text-slate-700">
                  <th className="px-3 py-2 font-semibold">{text.bank}</th>
                  <th className="px-3 py-2 font-semibold">{text.statementPeriod}</th>
                  <th className="px-3 py-2 font-semibold">{text.month}</th>
                  <th className="px-3 py-2 text-right font-semibold">{text.moneyIn}</th>
                  <th className="px-3 py-2 text-right font-semibold">{text.moneyOut}</th>
                </tr>
              </thead>
              <tbody>
                {rows.map(({ statement, summary }, index) => (
                  <tr className="border-b border-slate-200 last:border-0" key={`${statement.document}-${summary?.month ?? "empty"}-${index}`}>
                    <td className="px-3 py-3 align-top">
                      <span className="block font-semibold text-slate-900">{statement.bank_name || text.bankNotDetected}</span>
                      <span className="block max-w-48 truncate text-xs text-slate-500" title={statement.document}>{statement.document}</span>
                      {statement.transactions_parsed < statement.transactions_found && (
                        <span className="mt-1 block text-xs text-amber-800">{text.partialStatement}</span>
                      )}
                    </td>
                    <td className="px-3 py-3 align-top text-slate-700">
                      {statement.period_start && statement.period_end
                        ? `${formatDate(statement.period_start, language)} – ${formatDate(statement.period_end, language)}`
                        : statement.period_start
                          ? formatDate(statement.period_start, language)
                          : statement.period_end
                            ? formatDate(statement.period_end, language)
                            : text.periodNotDetected}
                    </td>
                    <td className="px-3 py-3 align-top text-slate-700">
                      {summary ? formatMonth(summary.month, language) : statement.text_detected ? text.noTransactions : text.noText}
                    </td>
                    <td className="px-3 py-3 text-right align-top tabular-nums">
                      {summary ? formatAmount(summary.money_in, language) : "—"}
                    </td>
                    <td className="px-3 py-3 text-right align-top tabular-nums">
                      {summary ? formatAmount(summary.money_out, language) : "—"}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
          <p className="mt-4 text-xs leading-5">{result.disclaimer}</p>
        </AlertCard>
      )}
    </div>
  );
}

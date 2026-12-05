import { useEffect, useRef, useState } from "react";

import AlertCard from "./AlertCard";
import { askGuide } from "../services/api";
import { getCopy } from "../services/copy";

function ReferenceList({ answer, label }) {
  if (!answer.sources?.length) return null;

  return (
    <div className="mt-3 text-sm">
      <strong>{label}:</strong>
      <ul className="mt-1 list-disc space-y-1 pl-5">
        {answer.sources.map((source) => {
          const [title, url] = source.split("|||");
          return (
            <li key={source}>
              {url?.startsWith("https://")
                ? <a className="text-brand-800 underline" href={url} rel="noreferrer" target="_blank">{title}</a>
                : title}
            </li>
          );
        })}
      </ul>
    </div>
  );
}

export default function Guide({ language }) {
  const text = getCopy(language);
  const responseLanguage = ["en", "hi", "kn", "te"].includes(language) ? language : "en";
  const [question, setQuestion] = useState("");
  const [conversation, setConversation] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const requestId = useRef(0);
  const currentLanguage = useRef(language);
  const conversationRef = useRef(conversation);
  conversationRef.current = conversation;

  useEffect(() => {
    if (currentLanguage.current === language) return;
    currentLanguage.current = language;
    setError("");

    const previousConversation = conversationRef.current;
    if (!previousConversation.length) return;

    const currentRequestId = ++requestId.current;
    setConversation([]);
    setLoading(true);

    async function refreshAnswers() {
      const refreshedConversation = [];
      try {
        for (const turn of previousConversation) {
          const answer = await askGuide(turn.question, responseLanguage);
          if (requestId.current !== currentRequestId) return;
          refreshedConversation.push({ question: turn.question, answer });
          setConversation([...refreshedConversation]);
        }
      } catch (requestError) {
        if (requestId.current === currentRequestId) {
          setConversation(refreshedConversation);
          setError(requestError.message);
        }
      } finally {
        if (requestId.current === currentRequestId) setLoading(false);
      }
    }

    void refreshAnswers();
  }, [language, responseLanguage]);

  async function submit(event) {
    event.preventDefault();
    const questionText = question.trim();
    if (questionText.length < 3 || loading) return;

    setError("");
    setLoading(true);
    const currentRequestId = ++requestId.current;
    try {
      const history = conversation.slice(-6).map(({ question: previousQuestion, answer }) => ({
        question: previousQuestion,
        answer: answer.answer,
      }));
      const answer = await askGuide(questionText, responseLanguage, history);
      if (requestId.current === currentRequestId) {
        setConversation((previous) => [...previous, { question: questionText, answer }].slice(-8));
      }
    } catch (requestError) {
      if (requestId.current === currentRequestId) setError(requestError.message);
    } finally {
      if (requestId.current === currentRequestId) setLoading(false);
    }
  }

  function clearConversation() {
    requestId.current += 1;
    setConversation([]);
    setError("");
    setQuestion("");
    setLoading(false);
  }

  return (
    <div className="space-y-6">
      <div className="max-w-2xl">
        <span className="section-eyebrow">{text.guide}</span>
        <h2 className="section-title">{text.guideTitle}</h2>
        <p className="mt-2 text-base leading-7 text-slate-600">{text.guideDescription}</p>
      </div>

      <form className="space-y-4" onSubmit={submit}>
        <label className="block text-base font-semibold text-slate-800" htmlFor="guide-question">
          {text.questionLabel}
        </label>
        <textarea
          id="guide-question"
          className="field-control min-h-36 resize-y"
          maxLength={4000}
          minLength={3}
          onChange={(event) => setQuestion(event.target.value)}
          placeholder={text.questionPlaceholder}
          required
          value={question}
        />
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <button className="primary-button min-h-12" disabled={loading || question.trim().length < 3} type="submit">
            {loading ? text.asking : text.askButton}
          </button>
          <div className="space-y-1 text-sm text-slate-500">
            <p>{text.privacyNote}</p>
            <p>{text.privacyGuidance}</p>
            <p>{text.aiPrivacyNotice}</p>
          </div>
        </div>
        {loading && (
          <p className="text-sm font-medium text-brand-800" role="status" aria-live="polite">
            {text.asking}
          </p>
        )}
      </form>

      {conversation.length > 0 && (
        <div className="flex justify-end">
          <button className="text-sm font-semibold text-brand-800 underline disabled:opacity-50" disabled={loading} onClick={clearConversation} type="button">
            {text.clearConversation}
          </button>
        </div>
      )}

      {error && <AlertCard title={text.guideErrorTitle} tone="danger">{error}</AlertCard>}
      <div className="space-y-4" aria-live="polite">
        {conversation.slice(-1).map((turn, index) => (
          <AlertCard key={`${index}-${turn.question}`} title={text.answerTitle} tone="info">
            <p className="mb-2 text-sm font-semibold text-slate-700">{turn.question}</p>
            <p className="whitespace-pre-line text-base">{turn.answer.answer}</p>
            <ReferenceList answer={turn.answer} label={text.references} />
            {turn.answer.disclaimer && (
              <p className="mt-3 border-t border-slate-200 pt-3 text-xs">{turn.answer.disclaimer}</p>
            )}
          </AlertCard>
        ))}
      </div>
    </div>
  );
}

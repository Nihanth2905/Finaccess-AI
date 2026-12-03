import { useCallback, useEffect, useRef, useState } from "react";

import AlertCard from "./AlertCard";
import { askGuide } from "../services/api";
import { getCopy } from "../services/copy";

export default function Guide({ language }) {
  const text = getCopy(language);
  const [question, setQuestion] = useState("");
  const [answer, setAnswer] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);
  const requestId = useRef(0);
  const lastSubmittedQuestion = useRef("");
  const currentQuestion = useRef("");

  const sendQuestion = useCallback(async (questionText, responseLanguage) => {
    const currentRequestId = ++requestId.current;
    setError("");
    setAnswer(null);
    setLoading(true);
    try {
      const nextAnswer = await askGuide(questionText, responseLanguage);
      if (requestId.current === currentRequestId) {
        setAnswer(nextAnswer);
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
    const submittedQuestion = lastSubmittedQuestion.current;
    if (!submittedQuestion) return;
    if (currentQuestion.current.trim() !== submittedQuestion) {
      setAnswer(null);
      setError("");
      return;
    }
    void sendQuestion(submittedQuestion, language);
  }, [language, sendQuestion]);

  function updateQuestion(value) {
    currentQuestion.current = value;
    setQuestion(value);
    if (lastSubmittedQuestion.current && value.trim() !== lastSubmittedQuestion.current) {
      requestId.current += 1;
      setAnswer(null);
      setError("");
      setLoading(false);
    }
  }

  function submit(event) {
    event.preventDefault();
    const submittedQuestion = question.trim();
    lastSubmittedQuestion.current = submittedQuestion;
    void sendQuestion(submittedQuestion, language);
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
          onChange={(event) => updateQuestion(event.target.value)}
          placeholder={text.questionPlaceholder}
          required
          value={question}
        />
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center">
          <button className="primary-button min-h-12" disabled={loading || question.trim().length < 3} type="submit">
            {loading ? text.asking : text.askButton}
          </button>
          <p className="text-sm text-slate-500">{text.privacyNote}</p>
        </div>
      </form>

      {error && <AlertCard title={text.guideErrorTitle} tone="danger">{error}</AlertCard>}
      {answer && (
        <AlertCard title={text.answerTitle} tone="info">
          <p className="whitespace-pre-line text-base">{answer.answer}</p>
          {answer.sources?.length > 0 && (
            <p className="mt-3 text-sm"><strong>{text.references}:</strong> {answer.sources.join(", ")}</p>
          )}
          {answer.disclaimer && <p className="mt-3 border-t border-slate-200 pt-3 text-xs">{answer.disclaimer}</p>}
        </AlertCard>
      )}
    </div>
  );
}

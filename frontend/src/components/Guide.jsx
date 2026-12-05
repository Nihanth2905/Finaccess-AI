import { useState } from "react";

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
  const privacyGuidance = {
    en: "Never enter your PIN, UPI PIN, CVV, password, or OTP. Avoid sharing account numbers.",
    hi: "अपना PIN, UPI PIN, CVV, पासवर्ड या OTP कभी न लिखें। खाता संख्या साझा करने से बचें।",
    kn: "ನಿಮ್ಮ PIN, UPI PIN, CVV, ಪಾಸ್‌ವರ್ಡ್ ಅಥವಾ OTP ನಮೂದಿಸಬೇಡಿ. ಖಾತೆ ಸಂಖ್ಯೆಯನ್ನು ಹಂಚಿಕೊಳ್ಳಬೇಡಿ.",
    te: "మీ PIN, UPI PIN, CVV, పాస్‌వర్డ్ లేదా OTP ఎప్పుడూ నమోదు చేయవద్దు. ఖాతా సంఖ్యను పంచుకోవద్దు.",
  }[responseLanguage];
  const aiPrivacyNotice = {
    en: "Your question and recent conversation are sent to the AI provider configured by the site owner.",
    hi: "आपका प्रश्न और हाल की बातचीत साइट के AI प्रदाता को भेजी जाती है।",
    kn: "ನಿಮ್ಮ ಪ್ರಶ್ನೆ ಮತ್ತು ಇತ್ತೀಚಿನ ಸಂಭಾಷಣೆಯನ್ನು ಸೈಟ್ ಕಾನ್ಫಿಗರ್ ಮಾಡಿದ AI ಸೇವೆಗೆ ಕಳುಹಿಸಲಾಗುತ್ತದೆ.",
    te: "మీ ప్రశ్న మరియు ఇటీవలి సంభాషణను సైట్ కాన్ఫిగర్ చేసిన AI సేవకు పంపుతాము.",
  }[responseLanguage];
  const [question, setQuestion] = useState("");
  const [conversation, setConversation] = useState([]);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function submit(event) {
    event.preventDefault();
    const questionText = question.trim();
    if (questionText.length < 3 || loading) return;

    setError("");
    setLoading(true);
    try {
      const history = conversation.slice(-6).map(({ question: previousQuestion, answer }) => ({
        question: previousQuestion,
        answer: answer.answer,
      }));
      const answer = await askGuide(questionText, responseLanguage, history);
      setConversation((previous) => [...previous, { question: questionText, answer }].slice(-8));
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  function clearConversation() {
    setConversation([]);
    setError("");
    setQuestion("");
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
            <p>{privacyGuidance}</p>
            <p>{aiPrivacyNotice}</p>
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
            Clear conversation
          </button>
        </div>
      )}

      {error && <AlertCard title={text.guideErrorTitle} tone="danger">{error}</AlertCard>}
      <div className="space-y-4" aria-live="polite">
        {conversation.map((turn, index) => (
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

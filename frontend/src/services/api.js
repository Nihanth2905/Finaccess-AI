import { getCopy } from "./copy";

const API_BASE_URL = (
  import.meta.env.VITE_API_BASE_URL ||
  (import.meta.env.DEV ? "http://localhost:8000" : window.location.origin)
).replace(/\/$/, "");

function copyError(key, message) {
  const error = new Error(message);
  error.copyKey = key;
  return error;
}

async function request(path, options, language = "en") {
  const text = getCopy(language);
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options);
  } catch {
    throw copyError("apiUnavailable", text.apiUnavailable);
  }
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload.detail;
    const detailText = typeof detail === "string" ? detail : "";
    if (response.status === 503) {
      if (path === "/api/guide/ask") {
        const key = /not configured/i.test(detailText) ? "guideNotConfigured" : "guideProviderUnavailable";
        throw copyError(key, text[key]);
      }
      const key = path.startsWith("/api/protect") ? "protectServiceError" : "serviceError";
      throw copyError(key, text[key]);
    }
    if (response.status >= 500) {
      const key = path.startsWith("/api/protect") ? "protectServiceError" : "serviceError";
      throw copyError(key, text[key]);
    }
    if (response.status === 413) throw copyError("tooLarge", text.tooLarge);
    if (path === "/api/protect/analyze-image" && response.status === 415) {
      throw copyError("unsupportedImageType", text.unsupportedImageType);
    }
    if (path === "/api/protect/analyze-image" && response.status === 422) {
      throw copyError("unreadableImage", text.unreadableImage);
    }
    const message = typeof detail === "string"
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).filter(Boolean).join(" ")
        : text.serviceError;
    throw copyError("serviceError", message || text.serviceError);
  }
  return payload;
}

export function askGuide(question, language, history = []) {
  return request("/api/guide/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, language, history })
  }, language);
}

export function checkDocuments(files, language = "en") {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("language", language);
  return request("/api/check/documents", { method: "POST", body: formData }, language);
}

export function compareStatements(files, language = "en") {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("language", language);
  return request("/api/check/statements", { method: "POST", body: formData }, language);
}

export function analyzeMessage(message, urls, language) {
  return request("/api/protect/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, urls, language })
  }, language);
}

export function analyzeProtectionImage(file, language) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("language", language);
  return request("/api/protect/analyze-image", {
    method: "POST",
    body: formData
  }, language);
}

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || "http://localhost:8000").replace(/\/$/, "");

async function request(path, options) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, options);
  } catch {
    throw new Error("Cannot reach the FinAccess API. Check that the backend is running at http://localhost:8000.");
  }
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = payload.detail;
    const message = typeof detail === "string"
      ? detail
      : Array.isArray(detail)
        ? detail.map((item) => item.msg).filter(Boolean).join(" ")
        : "The service could not complete your request.";
    throw new Error(message);
  }
  return payload;
}

export function askGuide(question, language) {
  return request("/api/guide/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question, language })
  });
}

export function checkDocuments(files, language = "en") {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("language", language);
  return request("/api/check/documents", { method: "POST", body: formData });
}

export function compareStatements(files, language = "en") {
  const formData = new FormData();
  files.forEach((file) => formData.append("files", file));
  formData.append("language", language);
  return request("/api/check/statements", { method: "POST", body: formData });
}

export function analyzeMessage(message, urls, language) {
  return request("/api/protect/analyze", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, urls, language })
  });
}

export function analyzeProtectionImage(file, language) {
  const formData = new FormData();
  formData.append("file", file);
  formData.append("language", language);
  return request("/api/protect/analyze-image", {
    method: "POST",
    body: formData
  });
}

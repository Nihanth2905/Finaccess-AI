# FinAccess AI

FinAccess AI is a multilingual starter application with a Guide for common banking questions, bank-statement comparison, and local checks for suspicious messages, links, and QR codes. It contains a React/Vite frontend and a FastAPI backend.

## Project layout

- `backend/` — FastAPI API, OCR/RAG/scam engines, and SQLAlchemy PostgreSQL configuration.
- `frontend/` — React application styled with Tailwind CSS.

## Requirements

- Python 3.10–3.12 for the declared PaddleOCR/PaddlePaddle versions
- Node.js 18+
- PostgreSQL for future database-backed features (uploads and OCR output are not stored)
- English OCR is bundled through Tesseract; PaddleOCR or system Tesseract language data can be configured for other image languages

The declared PaddleOCR/PaddlePaddle versions do not provide wheels for every Python version or platform; use Python 3.10-3.12 and install the matching CPU/GPU build. Searchable PDFs can be read without OCR. JPEG/PNG screenshots use the bundled Tesseract engine and English data; other OCR languages require matching trained data or PaddleOCR models. OpenCV provides QR decoding. The optional pyzbar fallback may need the ZBar system library. Set TESSERACT_CMD in backend/.env to use a system Tesseract executable.

## Start the backend

In PowerShell:

```powershell
cd finaccess-ai\backend
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
uvicorn app.main:app --reload
```

The API is available at `http://localhost:8000`; interactive API documentation is at `http://localhost:8000/docs`. `FRONTEND_ORIGINS` accepts a comma-separated allowlist and defaults to Vite's `http://localhost:5173` and `http://127.0.0.1:5173`.

Configure `LLM_PROVIDER` as `openai`, `groq`, or `local`; put the provider key in `backend/.env` as `LLM_API_KEY` and, for local/OpenAI-compatible servers, configure `LLM_BASE_URL`. Never commit `.env`. The Guide uses the configured LLM for contextual answers in English, Hindi, Kannada, and Telugu, with matching reviewed local references included when available. A model configuration is required for dynamic answers and Hindi/Kannada/Telugu responses; without one, only matching English local reference answers are available. Check current bank-specific rates, fees, eligibility, and policies with official sources.

## Start the frontend

```powershell
cd finaccess-ai\frontend
npm install
npm run dev
```

The frontend calls `http://localhost:8000` directly by default. To use another backend URL, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_BASE_URL`; restart Vite after changing it. Add the frontend origin to `FRONTEND_ORIGINS` in `backend/.env` if it differs from the two Vite development origins.

## API endpoints

- `GET /health` — API readiness.
- `POST /api/guide/ask` — JSON `{ "question": "...", "language": "en|hi|kn|te", "history": [{"question": "...", "answer": "..."}] }`; uses up to six recent conversation turns and relevant local references.
- `POST /api/check/statements` — multipart `files` (2–10 JPEG, PNG, WEBP, TIFF, or PDF files) and optional `language`; compares detected banks, statement periods, and monthly credits/debits. Searchable PDF text is extracted directly; pages without readable text use OCR. PDFs are limited to 10 pages.
- `POST /api/check/documents` — legacy multipart document-name comparison endpoint.
- `POST /api/protect/analyze` — JSON containing one or more of `message`, `urls`, or `qr_contents`; checks locally without opening links.
- `POST /api/protect/analyze-image` — multipart `file` screenshot/QR image and optional `language`; OCRs text and decodes QR payloads locally.

## Privacy and limitations

Uploads are size-limited, validated, written to temporary files only while being processed, and deleted in cleanup paths. The API does not save uploaded files, extracted text, detected names, or scam-check results to PostgreSQL. Statement processing does not send documents or extracted text to the optional LLM. When enabled, the Guide sends the question, up to six recent conversation turns, and relevant references to the configured LLM provider. Obvious PIN/OTP/CVV values labeled in text are redacted, but users should not enter credentials, account numbers, or other sensitive information.

Statement parsing and scam detection are heuristic and can make mistakes. The comparison totals are statement credits/debits, not verified income/spending, and ambiguous transaction rows are excluded. Results do not prove a statement is valid or a message is safe. Confirm financial decisions and suspicious requests through official bank or government channels.

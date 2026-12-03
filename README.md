# FinAccess AI

FinAccess AI is a multilingual starter application with a Guide for common banking questions, bank-statement comparison, and local checks for suspicious messages, links, and QR codes. It contains a React/Vite frontend and a FastAPI backend.

## Project layout

- `backend/` — FastAPI API, OCR/RAG/scam engines, and SQLAlchemy PostgreSQL configuration.
- `frontend/` — React application styled with Tailwind CSS.

## Requirements

- Python 3.10–3.12 for the declared PaddleOCR/PaddlePaddle versions
- Node.js 18+
- PostgreSQL for future database-backed features (uploads and OCR output are not stored)
- PaddleOCR or Tesseract installed/configured for scanned PDFs and image text OCR

The declared PaddleOCR/PaddlePaddle versions do not provide wheels for every Python version or platform; use Python 3.10–3.12 and install the matching CPU/GPU build. Searchable PDFs can be read without OCR; scanned PDF pages and photos need an OCR engine. OpenCV provides the primary QR decoder. The optional `pyzbar` fallback may need the ZBar native library installed separately. Telugu and Kannada Tesseract OCR also requires the `tel` and `kan` trained data. Set `TESSERACT_CMD` in `backend/.env` if the Tesseract executable is not on `PATH`.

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

Configure `LLM_PROVIDER` as `openai`, `groq`, or `local`; put the provider key in `LLM_API_KEY` and, for local/OpenAI-compatible servers, configure `LLM_BASE_URL`. Never commit `.env`. The starter RAG corpus is a small example and must be replaced with current, reviewed source material before relying on answers.

## Start the frontend

```powershell
cd finaccess-ai\frontend
npm install
npm run dev
```

The frontend calls `http://localhost:8000` directly by default. To use another backend URL, copy `frontend/.env.example` to `frontend/.env` and set `VITE_API_BASE_URL`; restart Vite after changing it. Add the frontend origin to `FRONTEND_ORIGINS` in `backend/.env` if it differs from the two Vite development origins.

## API endpoints

- `GET /health` — API readiness.
- `POST /api/guide/ask` — JSON `{ "question": "...", "language": "en|te|kn" }`; retrieves multilingual starter references. Loan-document checklists use reviewed local copy.
- `POST /api/check/statements` — multipart `files` (2–10 JPEG, PNG, WEBP, TIFF, or PDF files) and optional `language`; compares detected banks, statement periods, and monthly credits/debits. Searchable PDF text is extracted directly; pages without readable text use OCR. PDFs are limited to 10 pages.
- `POST /api/check/documents` — legacy multipart document-name comparison endpoint.
- `POST /api/protect/analyze` — JSON containing one or more of `message`, `urls`, or `qr_contents`; checks locally without opening links.
- `POST /api/protect/analyze-image` — multipart `file` screenshot/QR image and optional `language`; OCRs text and decodes QR payloads locally.

## Privacy and limitations

Uploads are size-limited, validated, written to temporary files only while being processed, and deleted in cleanup paths. The API does not save uploaded files, extracted text, detected names, or scam-check results to PostgreSQL. Statement processing does not send documents or extracted text to the optional LLM; the Guide sends only the question and selected reference text.

Statement parsing and scam detection are heuristic and can make mistakes. The comparison totals are statement credits/debits, not verified income/spending, and ambiguous transaction rows are excluded. Results do not prove a statement is valid or a message is safe. Confirm financial decisions and suspicious requests through official bank or government channels.

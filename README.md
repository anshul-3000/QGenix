# GrowGuide AI — Question Bank Generator

Upload PDF or DOCX course material, auto-analyze it, and generate a validated
question bank (MCQ, descriptive, true/false, numerical, coding, and more) with
answers, explanations, and JSON/PDF export.

- `backend/` — FastAPI + Python 3.12 API service
- `frontend/` — Next.js 16 + React 19 UI (TypeScript, Tailwind)

## Quick start

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate        # Windows (use `source .venv/bin/activate` on Unix)
pip install -r requirements.txt
copy .env.example .env        # then edit values
uvicorn app.main:app --reload --port 8000
```

API docs: <http://localhost:8000/docs>

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open <http://localhost:3000>. The API base URL defaults to
`http://localhost:8000/api/v1` and can be overridden with
`NEXT_PUBLIC_API_BASE`.

## Configuration (`backend/.env`)

| Variable | Purpose | Default |
| --- | --- | --- |
| `GEMINI_API_KEY` | Google Gemini API key for AI generation/review | empty |
| `GEMINI_MODEL` | Model name | `gemini-3.8-flash` |
| `GEMINI_TIMEOUT_SECONDS` | Per-request LLM timeout | `30` |
| `ENABLE_AI_GENERATION` | Use Gemini drafts for questions; falls back to deterministic templates with a warning on failure | `true` |
| `ENABLE_AI_QUALITY_REVIEW` | Post-generation AI review pass | `false` |
| `MAX_UPLOAD_FILES` / `MAX_FILE_SIZE_MB` | Upload caps | `5` / `10` |
| `MAX_QUESTIONS_PER_REQUEST` | Hard cap per generate call | `200` |
| `MIN_QUESTION_QUALITY_SCORE` | Validation score threshold (0–10) | `7` |
| `QUESTION_SIMILARITY_THRESHOLD` | Duplicate-detection threshold | `0.85` |
| `ENABLE_SEMANTIC_DUPLICATE_CHECK` | Content-similarity gate for near duplicates | `true` |

Sessions expire after 6 hours of inactivity (expired sessions and their
uploaded files are swept automatically).

## API surface (all under `/api/v1`)

- `POST /documents/upload` — create a session and upload files (also
  `POST /sessions/{id}/documents/upload` for an existing session)
- `POST /sessions/{id}/analyze` — analyze uploaded documents
- `POST /sessions/{id}/generate` — generate questions (typed config, max 200)
- `GET /sessions/{id}/questions` — list questions
- `GET|PATCH|DELETE /sessions/{id}/questions/{question_id}` — read/edit/remove
- `POST /sessions/{id}/questions/{question_id}/regenerate` — distinct replacement
- `POST /sessions/{id}/export` — JSON download
- `POST /sessions/{id}/export-pdf` — PDF download
- `GET /health` — liveness check

Question IDs are unique per question (`q_001_<random>`), and every question
route is scoped to its owning session (cross-session access returns 404).

## Tests & checks

```bash
# Backend (44 tests; LLM calls disabled by tests/conftest.py)
cd backend
python -m pytest tests -q

# Frontend
cd frontend
npm run lint
npx tsc --noEmit
npm run build
```

CI runs the same checks on push/PR via `.github/workflows/backend.yml` and
`.github/workflows/frontend.yml`.

## Notes

- Uploaded files are written to `backend/tmp/<session_id>/` and removed when
  the session expires.
- Uploads are read in 1 MB chunks and aborted at the size cap.
- `backend/.env` is git-ignored; rotate the Gemini key before committing.

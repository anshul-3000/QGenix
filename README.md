# QGenix — AI-Powered Document-Based Question Generation System

[![Backend CI](https://github.com/anshul-3000/QGenix/actions/workflows/backend.yml/badge.svg)](https://github.com/anshul-3000/QGenix/actions/workflows/backend.yml)
[![Frontend CI](https://github.com/anshul-3000/QGenix/actions/workflows/frontend.yml/badge.svg)](https://github.com/anshul-3000/QGenix/actions/workflows/frontend.yml)
![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB.svg?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg?logo=fastapi&logoColor=white)
![Next.js 16](https://img.shields.io/badge/Next.js-16-000000.svg?logo=next.js&logoColor=white)
![React 19](https://img.shields.io/badge/React-19-61DAFB.svg?logo=react&logoColor=black)
![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)

**QGenix** is an end-to-end AI platform that converts uploaded academic documents (syllabi, lecture notes, textbook chapters) into structured, syllabus-grounded question papers and question banks. It automates cognitive blueprinting aligned with **Bloom's Taxonomy**, enforces rigorous quality and distractor sanity guardrails, and synthesizes official institutional examination papers (**Major 50-mark** and **Minor 30-mark** formats) ready for print.

---

## Academic & Institutional Affiliation

- **Project Title:** *QGenix: AI Powered Document-Based Question Generation System*
- **Program:** M.Tech. in Computer Science & Engineering (Final Year, 2025–2027)
- **Candidate:** Anshul Chaudhary (Roll No: `2025023106`)
- **Supervisors:** Dr. Abhishek Verma & Dr. Ritesh Maurya
- **Department:** Department of Computer Science & Engineering
- **Institution:** Madan Mohan Malaviya University of Technology (MMMUT), Gorakhpur, UP, India

---

## Key Highlights & Features

### 1. Document Ingestion & High-Fidelity Extraction
- Multi-format ingestion supporting up to **5 concurrent files** (`.pdf` and `.docx`) up to 10 MB each.
- **PyMuPDF** engine for precise multi-page PDF text and layout parsing.
- **python-docx** engine for paragraph, table, row, and cell extraction.
- Automatic noise removal, page-level metadata tracking, and session-isolated storage.

### 2. Cognitive Blueprinting & Bloom's Taxonomy Alignment
- Automated topical keyword extraction and concept candidate identification.
- Maps questions to **Bloom's Cognitive Levels** (BL1: Remember to BL6: Create).
- Calibrated 5-tier difficulty rating (Level 1: Very Easy to Level 5: Very Hard).
- Course Outcome (CO) mapping for institutional Outcome-Based Education (OBE) compliance.

### 3. Dual-Tier Fault-Tolerant Generation Engine
- **Primary AI Engine:** Google Gemini 3.8-Flash (`v1beta`) with structured JSON response schema enforcement and low-latency streaming.
- **Secondary Offline Fallback:** Heuristic deterministic generation engine that guarantees **100% service availability** during network disruptions or API quota constraints. Zero empty-batch failures.

### 4. Diverse Assessment Typologies
- **Multiple Choice Questions (MCQ):** 4 distinct options with distractor validation and conceptual explanations.
- **Multiple Select Questions (MSQ):** Multi-correct option validation for advanced testing.
- **Descriptive Questions:** Formulated as coherent academic paragraphs adhering strictly to textbook definitions (eliminating unstructured bullet points).
- **Strict Explanation Policy:** Explanations are strictly reserved for objective formats (MCQ/MSQ); explanations are cleanly suppressed for descriptive questions to maintain formal examination standards.
- Additional support for Coding, True/False, Numerical, and Scenario-based items.

### 5. Institutional Examination Paper Synthesis
- **Major Examination Paper (50 Marks / 3 Hours):**
  - Synthesizes the official 7-column Outcome-Based Education (OBE) matrix.
  - **Section A:** 10 compulsory short-answer questions (10 × 1 Mark = 10 Marks).
  - **Section B:** Analytical questions with internal choice (3 to attempt from 5, 3 × 6 Marks = 18 Marks).
  - **Section C:** Comprehensive design/evaluation problems with internal choices (2 to attempt, 2 × 11 Marks = 22 Marks).
- **Minor Continuous Assessment Test (30 Marks / 2 Hours):**
  - Section-wise compulsory and optional problem distributions matching MMMUT continuous evaluation templates.
- **Course & Branch Customization:**
  - Dynamic support for B.Tech, M.Tech, MCA, MBA, BBA, etc.
  - Intelligent branch suppression in the UI for non-branch programs (e.g., MBA, BBA).
  - Official roll-number grid, course code, and semester credit headers compiled via ReportLab into camera-ready PDFs.

### 6. Modern Web Interface
- Built with **Next.js 16**, **React 19**, and **TailwindCSS**.
- Bottom-docked execution controls, live status banners, dynamic branch selection, and instant PDF download.
- Completely offline-compatible system font stack for maximum reliability across CI/CD environments.

---

## System Architecture

```text
┌─────────────────────────────────────────────────────────────┐
│                       User Interface                        │
│         Next.js 16 • React 19 • TailwindCSS Web App         │
│  (Document Upload • Exam Config • Dynamic Branch Filtering) │
└──────────────────────────────┬──────────────────────────────┘
                               │ HTTP / REST API
┌──────────────────────────────▼──────────────────────────────┐
│                  FastAPI Backend Service                    │
│                                                             │
│  ┌───────────────────────┐       ┌───────────────────────┐  │
│  │    Document Layer     │       │    Analysis Layer     │  │
│  │ PyMuPDF + python-docx │ ────► │  Topic & Concept NLP  │  │
│  │ Ingestion & Chunking  │       │ Keyword Frequency Map │  │
│  └───────────────────────┘       └───────────┬───────────┘  │
│                                              │              │
│  ┌───────────────────────┐       ┌───────────▼───────────┐  │
│  │ Dual Generation Engine│       │    Planning Layer     │  │
│  │  • Gemini 3.8-Flash   │ ◄──── │  Cognitive Blueprint  │  │
│  │  • Fallback Engine    │       │ Bloom's Taxonomy BL1-6│  │
│  └───────────┬───────────┘       └───────────────────────┘  │
│              │                                              │
│  ┌───────────▼───────────┐       ┌───────────────────────┐  │
│  │     Quality Guard     │       │    Output & Export    │  │
│  │  • Distractor Sanity  │ ────► │  • JSON Export        │  │
│  │  • Explanation Policy │       │  • ReportLab Major PDF│  │
│  │  • Anti-Duplication   │       │  • ReportLab Minor PDF│  │
│  └───────────────────────┘       └───────────────────────┘  │
└─────────────────────────────────────────────────────────────┘
```

---

## Project Structure

```text
question-generator/
├── .github/
│   └── workflows/
│       ├── backend.yml                 # CI: Pytest automated test runner
│       └── frontend.yml                # CI: Next.js lint, type-check & build
├── backend/
│   ├── app/
│   │   ├── api/v1/                     # REST API endpoints
│   │   │   ├── documents.py            # Upload & parsing endpoints
│   │   │   ├── analysis.py             # Syllabus analysis endpoints
│   │   │   ├── generation.py           # Question generation trigger
│   │   │   ├── questions.py            # Question CRUD & regeneration
│   │   │   ├── exports.py              # JSON & ReportLab PDF exports
│   │   │   └── health.py               # Liveness probe
│   │   ├── core/                       # Config & logging
│   │   ├── schemas/                    # Pydantic v2 schemas
│   │   ├── services/                   # Core business logic
│   │   │   ├── document_extractor.py   # PDF & DOCX extraction
│   │   │   ├── document_analyzer.py    # Topical analysis
│   │   │   ├── question_blueprint.py   # Bloom blueprint engine
│   │   │   ├── gemini_provider.py      # Google Gemini 3.8-Flash client
│   │   │   ├── question_generator.py   # Dual-tier generation orchestrator
│   │   │   ├── question_validator.py   # Quality & distractor auditing
│   │   │   ├── duplicate_detector.py   # Jaccard/TF-IDF similarity check
│   │   │   ├── domain_knowledge.py     # Deterministic offline knowledge base
│   │   │   └── exam_paper_generator.py # Official Major & Minor PDF typesetter
│   │   ├── storage/                    # In-memory session store
│   │   └── main.py                     # FastAPI application entrypoint
│   ├── tests/                          # Automated Pytest suite (20 tests)
│   ├── requirements.txt                # Python dependencies
│   ├── .env.example                    # Environment template
│   └── pytest.ini                      # Test runner configuration
├── frontend/
│   ├── app/                            # Next.js App Router (page.tsx, layout.tsx)
│   ├── lib/                            # API client & interface bindings
│   ├── public/                         # Static assets
│   ├── package.json                    # Node dependencies & scripts
│   └── tsconfig.json                   # TypeScript configuration
├── docs/                               # Architecture blueprints & plans
├── QGenix.pptx                         # Final 14-slide Major Exam Presentation
├── QGenix_Major_Exam_Presentation.docx # Detailed Project Handout / Report
├── QGenix_Major_Exam_Presentation.html # Interactive Widescreen Slide Deck
├── .gitignore                          # Git exclusions (secrets, venv, caches)
└── README.md                           # Documentation
```

---

## Technology Stack

| Domain | Technology / Library | Purpose |
|:---|:---|:---|
| **Frontend UI** | Next.js 16 (App Router), React 19, TailwindCSS | Reactive single-page examination dashboard |
| **Backend Framework** | Python 3.12, FastAPI, Uvicorn | Asynchronous RESTful service |
| **Data Validation** | Pydantic v2, Pydantic-Settings | Strict request/response schema validation |
| **Document Ingestion** | PyMuPDF (fitz), python-docx | High-fidelity extraction from PDF and Word files |
| **Primary AI Engine** | Google Gemini 3.8-Flash (`v1beta`) | Context-grounded LLM question synthesis |
| **Fallback Engine** | Custom Heuristic Heuristics | 100% offline availability fallback generator |
| **Document Typesetting** | ReportLab 4.x | Pixel-perfect institutional PDF generation |
| **CI / CD Pipeline** | GitHub Actions | Automated matrix testing and production build checks |

---

## Quick Start Guide

### Prerequisites
- **Python:** 3.12 or newer
- **Node.js:** 20.x or newer
- **npm:** 10.x or newer
- **Git**

### 1. Clone the Repository
```bash
git clone https://github.com/anshul-3000/QGenix.git
cd QGenix
```

### 2. Backend Setup
```bash
cd backend

# Create and activate virtual environment
python -m venv .venv

# Windows:
.venv\Scripts\activate
# Linux / macOS:
# source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment variables
copy .env.example .env    # On Linux/macOS: cp .env.example .env

# Start the FastAPI server
uvicorn app.main:app --reload --port 8000
```
- **Interactive Swagger Docs:** `http://localhost:8000/docs`
- **ReDoc API Reference:** `http://localhost:8000/redoc`

### 3. Frontend Setup
```bash
cd ../frontend

# Install dependencies
npm install

# Start development server
npm run dev
```
- **Web Application:** `http://localhost:3000`

---

## Configuration Reference (`backend/.env`)

| Variable | Description | Default |
|:---|:---|:---:|
| `GEMINI_API_KEY` | Google AI Studio API Key for Gemini 3.8-Flash | *Required for AI* |
| `GEMINI_MODEL` | Gemini model endpoint name | `gemini-3.8-flash` |
| `GEMINI_TIMEOUT_SECONDS` | Timeout before switching to Fallback Engine | `30` |
| `ENABLE_AI_GENERATION` | Toggle AI generation (falls back to deterministic engine) | `true` |
| `ENABLE_AI_QUALITY_REVIEW` | Secondary AI review pass for generated items | `false` |
| `MAX_UPLOAD_FILES` | Maximum uploaded files per session | `5` |
| `MAX_FILE_SIZE_MB` | Maximum file size allowed per uploaded document | `10` |
| `MAX_QUESTIONS_PER_REQUEST`| Maximum questions generated in a single batch | `200` |
| `QUESTION_SIMILARITY_THRESHOLD` | Threshold for near-duplicate rejection gate | `0.85` |
| `MIN_QUESTION_QUALITY_SCORE` | Minimum acceptable question quality threshold (0–10) | `7` |
| `ENABLE_PDF_EXPORT` | Enable compilation of question papers to PDF | `true` |
| `PDF_EXPORT_MAX_QUESTIONS` | Maximum question count allowed in PDF export | `200` |

---

## REST API Reference (under `/api/v1`)

| Method | Endpoint | Description |
|:---:|:---|:---|
| `POST` | `/documents/upload` | Upload initial curriculum files (`.pdf`, `.docx`) and create session |
| `POST` | `/sessions/{id}/documents/upload` | Upload additional files to an active session |
| `POST` | `/sessions/{id}/analyze` | Perform semantic topic extraction and concept discovery |
| `POST` | `/sessions/{id}/generate` | Generate questions based on user blueprint, difficulty, and count |
| `GET` | `/sessions/{id}/questions` | Retrieve all validated questions in the session |
| `GET` | `/sessions/{id}/questions/{q_id}` | Retrieve a specific question by ID |
| `PATCH` | `/sessions/{id}/questions/{q_id}` | Edit question stem, options, or answer |
| `DELETE` | `/sessions/{id}/questions/{q_id}` | Delete a question from the question bank |
| `POST` | `/sessions/{id}/questions/{q_id}/regenerate` | Regenerate a single distinct question replacement |
| `POST` | `/sessions/{id}/export` | Export question bank as structured JSON |
| `POST` | `/sessions/{id}/export-pdf` | Export as Standard, **Major Exam**, or **Minor Test** PDF |
| `GET` | `/health` | Service health status and version probe |

---

## Automated Verification & Testing

Every commit and pull request is automatically validated by GitHub Actions:

```bash
# Backend Test Suite (Pytest)
cd backend
python -m pytest tests -v

# Frontend Validation
cd ../frontend
npm run lint         # ESLint check
npx tsc --noEmit     # TypeScript type-check
npm run build        # Production bundle build
```

---

## Presentation & Deliverables

Included directly in the repository root for examination and defense:
- **[QGenix.pptx](QGenix.pptx):** Official 14-slide Major Exam presentation matching MMMUT layout, university emblem, and department formatting.
- **[QGenix_Major_Exam_Presentation.docx](QGenix_Major_Exam_Presentation.docx):** Comprehensive project report and defense handout.
- **[QGenix_Major_Exam_Presentation.html](QGenix_Major_Exam_Presentation.html):** Interactive slide deck viewable in any browser with keyboard shortcuts (`F` for fullscreen).

---

## License

This project is licensed under the [MIT License](LICENSE).

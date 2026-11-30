# Question Generation Quality Upgrade Implementation Plan

> **For agentic workers:** Execute this plan task-by-task with focused tests after each task.

**Goal:** Upgrade the existing question-generation pipeline so generated question sets are source-grounded, varied, validated, duplicate-aware, and safely regenerated without breaking upload or frontend APIs.

**Architecture:** Keep the existing FastAPI routes and session store. Add focused services for source analysis, blueprints, duplicate detection, validation, and optional Gemini generation/review. The deterministic generator remains the fallback when Gemini is disabled or unavailable.

**Tech Stack:** Python 3.11, FastAPI, Pydantic v2, PyMuPDF, python-docx, Gemini SDK, pytest.

**Spec:** User-provided GrowGuide AI Question Generation Quality Upgrade requirements.

## Global Constraints

- Preserve existing upload, analysis, generation, question, export, frontend, and API contracts.
- Do not expose Gemini credentials or internal review configuration to the frontend.
- Use the existing Python 3.11 environment and test suite.
- Make feature behavior configurable through backend environment variables.
- Do not return duplicate or invalid questions solely to satisfy the requested count.

### Task 1: Ground Uploaded Documents

**Files:**
- Modify: `backend/app/api/v1/documents.py`
- Modify: `backend/app/services/document_extractor.py`
- Modify: `backend/app/storage/session_store.py`
- Test: `backend/tests/test_documents.py`

- [ ] Extract PDF and DOCX text after upload and store it with document metadata.
- [ ] Preserve upload status behavior and reject unsupported files as before.
- [ ] Add tests proving uploaded PDF/DOCX records contain extracted text.
- [ ] Run the document tests.

### Task 2: Build Topic Maps and Blueprints

**Files:**
- Modify: `backend/app/services/document_analyzer.py`
- Create: `backend/app/services/question_blueprint.py`
- Modify: `backend/app/schemas/generation.py`
- Test: `backend/tests/test_analysis.py`
- Test: `backend/tests/test_blueprint.py`

- [ ] Extend analysis with topics, subtopics, concepts, definitions, formulas, applications, examples, existing questions, and learning objectives.
- [ ] Use all analyzed topics rather than only the first topic.
- [ ] Add blueprint fields for topic, subtopic, learning objective, difficulty, type, cognitive level, and answer format.
- [ ] Distribute blueprint items across available topics and requested types.
- [ ] Add tests for balanced topic coverage and mixed difficulty distribution.

### Task 3: Add Duplicate Detection and Question Validation

**Files:**
- Create: `backend/app/services/duplicate_detector.py`
- Create: `backend/app/services/question_validator.py`
- Modify: `backend/app/schemas/generation.py`
- Modify: `backend/app/core/config.py`
- Test: `backend/tests/test_quality_pipeline.py`

- [ ] Normalize exact duplicates using lowercase, whitespace, and punctuation normalization.
- [ ] Detect near duplicates using token similarity and shared topic/objective/reasoning signals.
- [ ] Provide a configurable semantic threshold and optional semantic-check flag.
- [ ] Add quality score, validity, validation issues, revision flag, cognitive level, grounding, and source metadata fields.
- [ ] Validate question shape, answer presence, MCQ options, relevance, and duplicate status.
- [ ] Add tests for exact, near, and semantic-like duplicate cases plus invalid MCQs.

### Task 4: Integrate Gemini Provider and Review

**Files:**
- Create: `backend/app/services/gemini_provider.py`
- Modify: `backend/app/services/question_generator.py`
- Modify: `backend/app/api/v1/generation.py`
- Modify: `backend/app/core/config.py`
- Test: `backend/tests/test_gemini_pipeline.py`

- [ ] Add a provider abstraction that requests structured JSON for topic analysis, blueprint generation, questions, and review.
- [ ] Keep deterministic generation as fallback on disabled provider, missing key, malformed output, timeout, or provider error.
- [ ] Add duplicate-avoidance and source-grounding instructions to generation prompts.
- [ ] Add separate structured review output for duplicates, answer issues, ambiguity, coverage, and unsupported claims.
- [ ] Ensure API keys remain backend-only.
- [ ] Test provider parsing and fallback without making network calls.

### Task 5: Add Regeneration and Configurable Quality Controls

**Files:**
- Modify: `backend/app/api/v1/generation.py`
- Modify: `backend/app/services/question_generator.py`
- Modify: `backend/app/storage/session_store.py`
- Modify: `backend/.env.example`
- Test: `backend/tests/test_regeneration.py`

- [ ] Validate generated questions, remove/reject duplicates, and regenerate missing items.
- [ ] Track prior questions and avoid repeating them across generation attempts in the session.
- [ ] Stop after the configured maximum attempts and return warnings when source material is insufficient.
- [ ] Add the requested similarity, quality, regeneration, semantic-check, and AI-review environment settings.
- [ ] Test count handling, regeneration limits, insufficient content, and generation modes.

### Task 6: Verify Existing APIs and Frontend Compatibility

**Files:**
- Modify: `backend/tests/test_generation.py`
- Modify: `backend/tests/test_documents.py`
- Test: `backend/tests/test_health.py`

- [ ] Preserve existing request fields and response fields.
- [ ] Verify upload, analysis, generation, and frontend-facing CORS behavior.
- [ ] Run the complete backend suite.
- [ ] Run the frontend production build.
- [ ] Report remaining limitations, including behavior when Gemini is unavailable.

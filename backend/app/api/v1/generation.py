from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.schemas.generation import QuestionGenerationConfig, GenerationResponse
from app.core.config import get_settings
from app.services.document_analyzer import DocumentAnalyzer
from app.services.gemini_provider import GeminiProvider, GeminiUnavailable
from app.services.question_generator import QuestionGenerator
from app.storage.session_store import session_store

router = APIRouter()


@router.post('/sessions/{session_id}/generate', response_model=GenerationResponse)
async def generate_questions(session_id: str, config: QuestionGenerationConfig) -> GenerationResponse:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')

    settings = get_settings()
    if config.question_count > settings.max_questions_per_request:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f'You can generate up to {settings.max_questions_per_request} questions per request.',
        )

    # Manual subject/specialization from the payload wins; the stored analysis
    # keeps topic maps and auto-detected labels for everything else.
    analysis = session.analysis
    if analysis is None:
        analysis = DocumentAnalyzer().analyze(
            [{'filename': doc.get('filename'), 'extracted_text': doc.get('text', '')} for doc in session.documents],
            subject=config.subject,
            academic_level=config.academic_level,
            specialization=config.specialization,
        )
        session_store.set_analysis(session_id, analysis)
    elif not analysis.get('text') and not analysis.get('extracted_text'):
        full_text = '\n\n'.join(str(doc.get('text', '')) for doc in session.documents if doc.get('text'))
        if full_text:
            analysis['text'] = full_text
            analysis['extracted_text'] = full_text

    prior_questions = [
        question
        for generation in session.generations.values()
        for question in generation.get('questions', [])
    ]
    generation = QuestionGenerator().generate(session_id, config, analysis, prior_questions)
    if settings.enable_ai_quality_review and settings.gemini_api_key and generation.questions:
        try:
            review = GeminiProvider(
                settings.gemini_api_key, settings.gemini_model, settings.gemini_timeout_seconds
            ).review_questions(
                [question.model_dump() for question in generation.questions],
                analysis,
            )
            for key in ('coverage_warnings', 'issues'):
                value = review.get(key)
                if isinstance(value, list):
                    generation.warnings.extend(str(item) for item in value)
                elif isinstance(value, str) and value:
                    generation.warnings.append(value)
        except GeminiUnavailable as exc:
            generation.warnings.append(f'AI quality review unavailable: {exc}')
    session_store.add_generation(session_id, generation.generation_id, generation.model_dump())
    session_store.set_question_list(session_id, [question.model_dump() for question in generation.questions])
    return generation

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, HTTPException, status
from pydantic import BaseModel, ConfigDict, Field

from app.schemas.generation import QuestionGenerationConfig
from app.services.document_analyzer import DocumentAnalyzer
from app.services.question_generator import QuestionGenerator
from app.storage.session_store import session_store

router = APIRouter()

VALID_GENERATION_MODES = {'similar', 'conceptual', 'both'}


class QuestionUpdate(BaseModel):
    model_config = ConfigDict(extra='forbid')

    question: Optional[str] = Field(default=None, min_length=5)
    options: Optional[list[str]] = Field(default=None, min_length=2)
    correct_option: Optional[str] = None
    correct_options: Optional[list[str]] = None
    answer: Optional[str] = None
    explanation: Optional[str] = None
    difficulty: Optional[int] = Field(default=None, ge=1, le=5)
    model_answer: Optional[str] = None
    final_answer: Optional[str] = None


@router.get('/sessions/{session_id}/questions')
async def get_questions(session_id: str) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    return {'questions': session.questions}


@router.get('/sessions/{session_id}/questions/{question_id}')
async def get_question(session_id: str, question_id: str) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    question = next((item for item in session.questions if item.get('id') == question_id), None)
    if question is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')
    return {'question': question}


@router.patch('/sessions/{session_id}/questions/{question_id}')
async def update_question(session_id: str, question_id: str, payload: QuestionUpdate) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    if not any(q.get('id') == question_id for q in session.questions):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')
    updates = payload.model_dump(exclude_unset=True)
    if not updates:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail='No fields to update.')
    updated = session_store.replace_question(session_id, question_id, updates)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')
    return {'question': updated}


@router.post('/sessions/{session_id}/questions/{question_id}/regenerate')
async def regenerate_question(session_id: str, question_id: str) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    original = next((q for q in session.questions if q.get('id') == question_id), None)
    if original is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')

    analysis = session.analysis
    if analysis is None:
        analysis = DocumentAnalyzer().analyze(
            [
                {'filename': doc.get('filename'), 'extracted_text': doc.get('text', '')}
                for doc in session.documents
            ]
        )

    topic = str(original.get('topic') or 'General')
    subtopic = str(original.get('subtopic') or 'Core concepts')
    regen_analysis = {
        **analysis,
        'topics': [
            {
                'name': topic,
                'subtopics': [subtopic],
                'source_excerpt': original.get('source_reference'),
            }
        ],
        'learning_objectives': [
            original.get('learning_objective') or f'Explain {subtopic} within {topic}.'
        ],
    }
    generation_mode = original.get('generation_mode')
    if generation_mode not in VALID_GENERATION_MODES:
        generation_mode = 'both'
    config = QuestionGenerationConfig(
        academic_level=str(original.get('academic_level') or 'mixed'),
        subject=analysis.get('subject'),
        specialization=analysis.get('specialization'),
        question_types=[str(original.get('question_type') or 'descriptive')],
        difficulty_levels=[int(original.get('difficulty') or 3)],
        generation_mode=generation_mode,
        question_count=1,
    )

    known_questions = list(session.questions)
    generation = QuestionGenerator().generate(session_id, config, regen_analysis, known_questions)
    if not generation.questions:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Could not produce a distinct replacement question for this slot.',
        )

    replacement = generation.questions[0].model_dump()
    replacement['id'] = question_id
    updated = session_store.replace_question(session_id, question_id, replacement)
    if updated is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')
    return {'question': updated}


@router.delete('/sessions/{session_id}/questions/{question_id}')
async def delete_question(session_id: str, question_id: str) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    deleted = session_store.delete_question(session_id, question_id)
    if not deleted:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Question not found.')
    return {'status': 'deleted', 'question_id': question_id}

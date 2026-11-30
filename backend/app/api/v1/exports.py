from __future__ import annotations

from io import BytesIO

from fastapi import APIRouter, HTTPException, status
from fastapi.responses import JSONResponse, StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer
from reportlab.lib.enums import TA_CENTER

from app.core.config import get_settings
from app.schemas.generation import ExportOptions
from app.storage.session_store import session_store

router = APIRouter()


def _paragraph(text: str, style) -> Paragraph:
    safe_text = str(text).replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
    return Paragraph(safe_text.replace('\n', '<br/>'), style)


@router.post('/sessions/{session_id}/export')
async def export_questions(session_id: str, payload: ExportOptions | None = None) -> JSONResponse:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')

    options = payload or ExportOptions()
    content = {
        'session_id': session_id,
        'export_format': options.format,
        'question_count': len(session.questions),
        'questions': session.questions,
    }
    return JSONResponse(
        content=content,
        headers={'Content-Disposition': f'attachment; filename="growguide-{session_id}.json"'},
    )


@router.post('/sessions/{session_id}/export-pdf')
async def export_questions_pdf(session_id: str, payload: ExportOptions | None = None) -> StreamingResponse:
    settings = get_settings()
    if not settings.enable_pdf_export:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='PDF export is disabled.')

    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')
    if not session.questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Generate and validate questions before exporting.')
    if len(session.questions) > settings.pdf_export_max_questions:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='Question bank exceeds the PDF export limit.')

    options = payload or ExportOptions()

    if options.exam_type == 'major':
        from app.services.exam_paper_generator import generate_major_exam_pdf
        output = generate_major_exam_pdf(session, options)
        clean_cw = "".join(c for c in (options.course_work or "Course") if c.isalnum() or c in "-_")
        clean_type = "solutions" if options.include_answers else "paper"
        filename = f"{clean_cw}-Major-Exam-{clean_type}-{session_id[:8]}.pdf"
        return StreamingResponse(
            output,
            media_type='application/pdf',
            headers={'Content-Disposition': f'attachment; filename="{filename}"'},
        )
    elif options.exam_type == 'minor':
        from app.services.exam_paper_generator import generate_minor_exam_pdf
        output = generate_minor_exam_pdf(session, options)
        clean_cw = "".join(c for c in (options.course_work or "Course") if c.isalnum() or c in "-_")
        clean_type = "solutions" if options.include_answers else "paper"
        filename = f"{clean_cw}-Minor-Exam-{clean_type}-{session_id[:8]}.pdf"
        return StreamingResponse(
            output,
            media_type='application/pdf',
            headers={'Content-Disposition': f'attachment; filename="{filename}"'},
        )

    include_answers = options.include_answers
    include_explanations = options.include_explanations
    show_difficulty = options.show_difficulty
    group_by_topic = options.group_by_topic
    group_by_question_type = options.group_by_question_type

    styles = getSampleStyleSheet()
    title_style = styles['Title']
    title_style.alignment = TA_CENTER
    body_style = styles['BodyText']
    heading_style = styles['Heading2']
    story = [_paragraph('GrowGuide AI Question Bank', title_style), Spacer(1, 0.15 * inch)]
    latest_generation = next(reversed(session.generations.values()), {}) if session.generations else {}
    story.extend([
        _paragraph(f"Subject: {latest_generation.get('subject', 'General')}", body_style),
        _paragraph(f"Academic level: {latest_generation.get('academic_level', 'mixed')}", body_style),
        _paragraph(f"Total questions: {len(session.questions)}", body_style),
        _paragraph('Difficulty scale: 1 (Very Easy) to 5 (Very Hard)', body_style),
        Spacer(1, 0.15 * inch),
    ])

    questions = session.questions
    if group_by_topic:
        grouped: dict[str, list[dict]] = {}
        for question in questions:
            grouped.setdefault(question.get('topic', 'General'), []).append(question)
        sections = grouped.items()
    elif group_by_question_type:
        grouped = {}
        for question in questions:
            grouped.setdefault(question.get('question_type', 'General'), []).append(question)
        sections = grouped.items()
    else:
        sections = [('Questions', questions)]

    number = 1
    for section, section_questions in sections:
        story.append(_paragraph(str(section), heading_style))
        for question in section_questions:
            label = f"{number}. {question.get('question', '')}"
            if show_difficulty:
                label += f" (Difficulty {question.get('difficulty', '')}/5)"
            story.append(_paragraph(label, body_style))
            for index, option in enumerate(question.get('options') or []):
                prefix = '' if str(option).lstrip()[:2].rstrip('.').isalpha() else f"{'ABCD'[index] if index < 4 else index + 1}. "
                story.append(_paragraph(f'{prefix}{option}', body_style))
            if include_answers:
                answer = question.get('correct_answer') or question.get('correct_option') or question.get('answer') or question.get('final_answer') or question.get('model_answer')
                if answer:
                    story.append(_paragraph(f'Answer: {answer}', body_style))
            if include_explanations and question.get('explanation') and question.get('question_type') in {'mcq', 'multiple_select'}:
                story.append(_paragraph(f"Explanation: {question['explanation']}", body_style))
            story.append(Spacer(1, 0.12 * inch))
            number += 1

    output = BytesIO()
    SimpleDocTemplate(output, pagesize=letter, rightMargin=0.65 * inch, leftMargin=0.65 * inch, topMargin=0.6 * inch, bottomMargin=0.6 * inch).build(story)
    output.seek(0)
    return StreamingResponse(
        output,
        media_type='application/pdf',
        headers={'Content-Disposition': f'attachment; filename="growguide-{session_id}.pdf"'},
    )

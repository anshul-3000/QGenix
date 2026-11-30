from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.schemas.documents import DocumentAnalysisRequest
from app.services.document_analyzer import DocumentAnalyzer
from app.storage.session_store import session_store

router = APIRouter()


def _clean(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


@router.post('/sessions/{session_id}/analyze')
async def analyze_session(session_id: str, payload: DocumentAnalysisRequest | None = None) -> dict:
    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')

    request = payload or DocumentAnalysisRequest()

    documents = []
    for item in session.documents:
        documents.append({
            'id': item.get('id'),
            'filename': item.get('filename'),
            'extracted_text': item.get('text', ''),
        })

    analysis = DocumentAnalyzer().analyze(
        documents,
        subject=_clean(request.subject),
        academic_level=_clean(request.academic_level),
        specialization=_clean(request.specialization),
    )
    session_store.set_analysis(session_id, analysis)
    return analysis

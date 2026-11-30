from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel


class UploadStatus(BaseModel):
    id: str
    filename: str
    content_type: str
    size_bytes: int
    status: Literal['uploaded', 'failed', 'processing']
    message: Optional[str] = None


class DocumentUploadResponse(BaseModel):
    session_id: str
    documents: list[UploadStatus]


class DocumentAnalysisRequest(BaseModel):
    subject: Optional[str] = None
    specialization: Optional[str] = None
    academic_level: Optional[str] = None

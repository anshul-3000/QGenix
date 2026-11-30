from __future__ import annotations

from pathlib import Path
from typing import Annotated, Optional
from uuid import UUID, uuid4

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from app.core.config import get_settings
from app.schemas.documents import DocumentUploadResponse, UploadStatus
from app.services.document_extractor import DocumentExtractor
from app.storage.session_store import session_store

router = APIRouter()
settings = get_settings()

SUPPORTED_TYPES = {'.pdf', '.docx'}
READ_CHUNK_BYTES = 1024 * 1024


def _valid_session_id(session_id: str) -> bool:
    try:
        UUID(session_id)
        return True
    except ValueError:
        return False


def _validate_upload(file: UploadFile) -> Optional[str]:
    if not file.filename:
        return 'Uploaded file is missing a name.'

    file_ext = Path(file.filename).suffix.lower()
    if file_ext not in SUPPORTED_TYPES:
        return 'Unsupported file type. Upload a PDF or DOCX file.'

    if file.size and file.size > settings.max_file_size_mb * 1024 * 1024:
        return f'File exceeds the {settings.max_file_size_mb} MB limit.'

    return None


def _failed_status(file: UploadFile, message: str, size_bytes: int = 0) -> UploadStatus:
    return UploadStatus(
        id=str(uuid4()),
        filename=file.filename or 'unknown',
        content_type=file.content_type or 'application/octet-stream',
        size_bytes=size_bytes,
        status='failed',
        message=message,
    )


@router.post('/sessions/{session_id}/documents/upload', response_model=DocumentUploadResponse)
async def upload_documents(session_id: str, files: Annotated[list[UploadFile], File(...)]) -> DocumentUploadResponse:
    if not files:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail='At least one document is required.')

    if len(files) > settings.max_upload_files:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=f'You can upload up to {settings.max_upload_files} files.')

    if not _valid_session_id(session_id):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')

    session = session_store.get_session(session_id)
    if session is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Session not found.')

    max_bytes = settings.max_file_size_mb * 1024 * 1024
    results: list[UploadStatus] = []
    for file in files:
        message = _validate_upload(file)
        if message:
            results.append(_failed_status(file, message, size_bytes=file.size or 0))
            continue

        # Stream the upload in chunks and abort as soon as the cap is exceeded
        # so an oversized body is never buffered in memory.
        content = bytearray()
        read_failed = False
        oversized = False
        try:
            while True:
                chunk = await file.read(READ_CHUNK_BYTES)
                if not chunk:
                    break
                content.extend(chunk)
                if len(content) > max_bytes:
                    oversized = True
                    break
        except Exception:
            read_failed = True
        if read_failed:
            results.append(_failed_status(file, 'Could not read the uploaded file.'))
            continue
        if oversized:
            results.append(
                _failed_status(file, f'File exceeds the {settings.max_file_size_mb} MB limit.', size_bytes=len(content))
            )
            continue

        payload = bytes(content)
        if not payload:
            results.append(_failed_status(file, 'File is empty. Upload a non-empty PDF or DOCX file.'))
            continue

        target_dir = settings.temp_storage_dir / session_id
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            safe_name = Path(file.filename or 'upload').name or 'upload'
            target_path = target_dir / safe_name
            target_path.write_bytes(payload)
        except Exception:
            results.append(_failed_status(file, 'Could not save the uploaded file on the server.', size_bytes=len(payload)))
            continue

        try:
            extracted = DocumentExtractor().extract(str(target_path), file.filename or safe_name)
        except ValueError as exc:
            try:
                target_path.unlink(missing_ok=True)
            except Exception:
                pass
            results.append(_failed_status(file, str(exc) or 'Unsupported or corrupt file.', size_bytes=len(payload)))
            continue
        except Exception:
            try:
                target_path.unlink(missing_ok=True)
            except Exception:
                pass
            results.append(
                _failed_status(file, 'Could not parse this file. It may be corrupt, password-protected, or scanned without text.', size_bytes=len(payload))
            )
            continue

        extracted_text = (extracted.get('text') or '').strip()

        document_record = {
            'id': str(uuid4()),
            'filename': file.filename,
            'content_type': file.content_type or 'application/octet-stream',
            'size_bytes': len(payload),
            'status': 'uploaded',
            'path': str(target_path),
            'text': extracted.get('text', ''),
            'pages': extracted.get('pages', 1),
        }
        session_store.upsert_document(session_id, document_record)
        success_message = 'Document uploaded successfully.'
        if not extracted_text:
            success_message = 'Document uploaded, but no readable text was found. Scanned PDFs need OCR text to generate questions.'
        results.append(
            UploadStatus(
                id=document_record['id'],
                filename=document_record['filename'],
                content_type=document_record['content_type'],
                size_bytes=document_record['size_bytes'],
                status='uploaded',
                message=success_message,
            )
        )

    return DocumentUploadResponse(session_id=session_id, documents=results)


@router.post('/documents/upload', response_model=DocumentUploadResponse)
async def create_session_and_upload(files: Annotated[list[UploadFile], File(...)]) -> DocumentUploadResponse:
    session_id = session_store.create_session()
    response = await upload_documents(session_id, files)
    return response

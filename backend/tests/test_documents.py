from __future__ import annotations

import io
import fitz
from fastapi.testclient import TestClient

from app.main import app
from app.storage.session_store import session_store

client = TestClient(app)


def test_upload_documents_creates_session_and_accepts_pdf():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    response = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert response.status_code == 200
    payload = response.json()
    assert "session_id" in payload
    assert len(payload["documents"]) == 1
    assert payload["documents"][0]["status"] == "uploaded"
    assert payload["documents"][0]["filename"] == "sample.pdf"


def test_upload_extracts_text_for_analysis():
    doc = fitz.open()
    page = doc.new_page()
    page.insert_text((72, 72), "Classification uses labeled examples to predict categories.")
    pdf_bytes = doc.tobytes()
    doc.close()

    response = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("source.pdf", io.BytesIO(pdf_bytes), "application/pdf"))],
    )
    assert response.status_code == 200
    session_id = response.json()["session_id"]
    session = session_store.get_session(session_id)
    assert session is not None
    assert "Classification uses labeled examples" in session.documents[0]["text"]

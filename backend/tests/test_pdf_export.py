from __future__ import annotations

import io
import fitz
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_pdf_export_returns_question_bank_without_answers():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    session_id = upload_resp.json()["session_id"]

    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Computer Science",
            "difficulty_levels": [3],
            "question_types": ["mcq"],
            "generation_mode": "both",
            "question_count": 1,
        },
    )
    assert gen_resp.status_code == 200

    export_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={"include_answers": False, "show_difficulty": True},
    )
    assert export_resp.status_code == 200
    assert export_resp.headers["content-type"] == "application/pdf"

    pdf = fitz.open(stream=export_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    assert "Computer Science" in text
    assert "Answer:" not in text


def test_pdf_export_can_include_answers_and_explanations():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    session_id = upload_resp.json()["session_id"]

    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Computer Science",
            "difficulty_levels": [3],
            "question_types": ["mcq"],
            "generation_mode": "both",
            "question_count": 1,
        },
    )
    assert gen_resp.status_code == 200

    export_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={"include_answers": True, "include_explanations": True},
    )
    assert export_resp.status_code == 200

    pdf = fitz.open(stream=export_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    assert "Answer:" in text
    assert "Explanation:" in text

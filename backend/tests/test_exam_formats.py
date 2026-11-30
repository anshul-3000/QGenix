from __future__ import annotations

import io
import fitz
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_major_exam_paper_pdf_export():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    # Generate sample questions
    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Cloud Computing",
            "question_types": ["descriptive"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 5,
        },
    )
    assert gen_resp.status_code == 200

    # Export Major Exam PDF
    export_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={
            "exam_type": "major",
            "course_work": "B. Tech.",
            "branch": "Computer Science and Engineering",
            "subject_name": "Cloud Computing",
            "subject_code": "BCS 401",
            "year": "II",
            "semester": "IV",
            "academic_session": "Even Semester 2026-2027",
            "include_answers": False,
        },
    )
    assert export_resp.status_code == 200
    assert export_resp.headers["content-type"] == "application/pdf"

    pdf = fitz.open(stream=export_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    assert "Sub Code: BCS 401" in text
    assert "Roll No." in text
    assert "B. Tech." in text
    assert "Computer Science and Engineering" in text
    assert "Max Marks: 50" in text
    assert "Time: 3 Hr." in text
    assert "Attempt any five parts" in text
    assert "CO" in text
    assert "BL" in text
    assert "PO" in text
    assert "PI Code" in text
    assert "Attempt any two parts" in text


def test_minor_exam_paper_pdf_export():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    # Generate sample questions
    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Cloud Computing",
            "question_types": ["descriptive"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 5,
        },
    )
    assert gen_resp.status_code == 200

    # Export Minor Exam PDF
    export_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={
            "exam_type": "minor",
            "course_work": "M.Tech.",
            "branch": "Computer Science and Engineering",
            "subject_name": "Cloud Computing",
            "subject_code": "MCS 160A",
            "semester": "SEM II",
            "academic_session": "2026-27",
            "include_answers": True,
        },
    )
    assert export_resp.status_code == 200
    assert export_resp.headers["content-type"] == "application/pdf"

    pdf = fitz.open(stream=export_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    assert "Subject code: MCS 160A" in text
    assert "Roll No." in text
    assert "M.Tech." in text
    assert "Minor test" in text
    assert "Time: 2Hrs" in text
    assert "Max Marks: 30" in text
    assert "CLOUD COMPUTING" in text
    assert "Q1. Attempt any three parts of the following. Q1. (A) is compulsory." in text
    assert "Q2. Attempt any three parts of the following. Q2. (A) is compulsory." in text
    assert "Q3. Attempt any three parts of the following. Q3. (A) is compulsory." in text
    assert "MODEL ANSWERS & MARKING SCHEME" in text


def test_bba_course_omits_branch_and_invalid_credits():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Principles of Management",
            "question_types": ["descriptive"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 5,
        },
    )

    # Test BBA export (should NOT have Branch or invalid credits, no raw &nbsp; or <b>)
    export_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={
            "exam_type": "major",
            "course_work": "BBA",
            "branch": "Computer Science and Engineering",
            "subject_name": "Principles of Management",
            "subject_code": "BBA 101",
            "year": "I",
            "semester": "Semester I",
            "credits": "3/4/5 Credits",
            "include_answers": True,
        },
    )
    assert export_resp.status_code == 200
    pdf = fitz.open(stream=export_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    assert "Branch:" not in text
    assert "3/4/5 Credits" not in text
    assert "&nbsp;" not in text
    assert "<b>" not in text
    assert "Principles of Management" in text

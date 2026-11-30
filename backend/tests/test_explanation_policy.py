from __future__ import annotations

import io
import fitz
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_explanations_only_for_mcq_and_msq():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    types_to_test = [
        "mcq",
        "multiple_select",
        "descriptive",
        "short_answer",
        "coding",
        "numerical",
        "scenario_based",
        "true_false",
    ]

    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Python Programming",
            "question_types": types_to_test,
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": len(types_to_test),
        },
    )
    assert gen_resp.status_code == 200
    data = gen_resp.json()
    questions = data["questions"]
    assert len(questions) == len(types_to_test)

    for q in questions:
        q_type = q["question_type"]
        if q_type in ("mcq", "multiple_select"):
            assert q.get("explanation"), f"Expected explanation for {q_type}, got None"
            assert len(q["explanation"]) >= 20, f"Explanation too short for {q_type}"
        else:
            assert q.get("explanation") is None, f"Expected no explanation for {q_type}, got: {q.get('explanation')}"

    # Verify PDF export behavior
    pdf_resp = client.post(
        f"/api/v1/sessions/{session_id}/export-pdf",
        json={"include_answers": True, "include_explanations": True},
    )
    assert pdf_resp.status_code == 200
    pdf = fitz.open(stream=pdf_resp.content, filetype="pdf")
    text = "\n".join(page.get_text() for page in pdf)
    
    # "Explanation:" should appear for mcq / multiple_select
    assert "Explanation:" in text


def test_descriptive_generation_has_no_points_and_completes_full_count():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Python Programming",
            "question_types": ["descriptive"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 10,
        },
    )
    assert gen_resp.status_code == 200
    data = gen_resp.json()
    assert data["generated_count"] == 10
    assert data["generation_status"] == "completed"
    assert len(data["warnings"]) == 0

    for q in data["questions"]:
        assert q["question_type"] == "descriptive"
        assert q.get("explanation") is None
        assert q.get("key_evaluation_points") is None
        answer = q.get("answer", "")
        # Ensure answer is in cohesive paragraphs and does not use numbered bullet points like "1. ", "2. "
        for i in range(1, 10):
            assert f"\n{i}. " not in answer, f"Found numbered bullet {i}. in descriptive answer"
            assert not answer.startswith(f"{i}. "), f"Answer starts with numbered bullet {i}."


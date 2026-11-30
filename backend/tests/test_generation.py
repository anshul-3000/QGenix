from __future__ import annotations

import io
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_generate_questions_returns_valid_payload():
    # 1. Upload a sample file
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    assert upload_resp.status_code == 200
    session_id = upload_resp.json()["session_id"]

    # 2. Analyze
    analyze_resp = client.post(
        f"/api/v1/sessions/{session_id}/analyze",
        json={"subject": "Computer Science"},
    )
    assert analyze_resp.status_code == 200

    # 3. Generate
    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Computer Science",
            "question_types": ["mcq", "descriptive"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 2,
        },
    )
    assert gen_resp.status_code == 200
    data = gen_resp.json()
    assert data["generated_count"] == 2
    assert len(data["questions"]) == 2
    assert all(q["question_type"] in ["mcq", "descriptive"] for q in data["questions"])
    assert data["generation_status"] == "completed"
    assert sum(data["difficulty_distribution"].values()) == 2


def test_generate_questions_are_unique():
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
            "question_types": ["mcq"],
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": 4,
        },
    )
    assert gen_resp.status_code == 200
    data = gen_resp.json()
    questions = data["questions"]
    assert len(questions) == 4
    texts = [q["question"] for q in questions]
    assert len(set(texts)) == len(texts)


def test_repeated_generation_avoids_previous_questions():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    session_id = upload_resp.json()["session_id"]

    body = {
        "academic_level": "undergraduate",
        "subject": "Computer Science",
        "question_types": ["mcq"],
        "difficulty_mode": "mixed",
        "generation_mode": "both",
        "question_count": 2,
    }
    first_resp = client.post(f"/api/v1/sessions/{session_id}/generate", json=body)
    assert first_resp.status_code == 200
    first_texts = {q["question"] for q in first_resp.json()["questions"]}

    second_resp = client.post(f"/api/v1/sessions/{session_id}/generate", json=body)
    assert second_resp.status_code == 200
    second_texts = {q["question"] for q in second_resp.json()["questions"]}

    assert first_texts.isdisjoint(second_texts)


def test_supported_question_types_have_valid_shapes():
    dummy_pdf = b"%PDF-1.4\n1 0 obj\n<<>>\nendobj\ntrailer\n<<>>\n%%EOF"
    upload_resp = client.post(
        "/api/v1/documents/upload",
        files=[("files", ("sample.pdf", io.BytesIO(dummy_pdf), "application/pdf"))],
    )
    session_id = upload_resp.json()["session_id"]

    types = [
        "mcq", "multiple_select", "true_false", "short_answer",
        "descriptive", "numerical", "scenario_based", "coding"
    ]
    gen_resp = client.post(
        f"/api/v1/sessions/{session_id}/generate",
        json={
            "academic_level": "undergraduate",
            "subject": "Computer Science",
            "question_types": types,
            "difficulty_mode": "mixed",
            "generation_mode": "both",
            "question_count": len(types),
        },
    )
    assert gen_resp.status_code == 200
    data = gen_resp.json()
    assert len(data["questions"]) == len(types)
    assert {q["question_type"] for q in data["questions"]} == set(types)
    for q in data["questions"]:
        assert q["is_valid"]
        assert q["quality_score"] >= 7

from __future__ import annotations

from app.services.duplicate_detector import DuplicateDetector
from app.services.question_validator import QuestionValidator


def test_duplicate_detector_handles_exact_and_near_duplicates():
    detector = DuplicateDetector(threshold=0.8)
    existing = [
        {
            "question": "Explain precision and recall in classification.",
            "topic": "Machine Learning",
            "source_topic": "Machine Learning",
        }
    ]

    exact = detector.find_duplicate("Explain precision and recall in classification.", existing)
    assert exact is not None
    assert exact["reason"] == "exact_duplicate"

    near = detector.find_duplicate("Explain the precision and recall used in classification.", existing)
    assert near is not None
    assert near["reason"] == "near_duplicate"


def test_validator_rejects_invalid_mcq():
    validator = QuestionValidator(minimum_quality_score=7)
    invalid_question = {
        "question": "Which metric is useful?",
        "question_type": "mcq",
        "topic": "Evaluation",
        "options": ["Precision", "Recall"],
    }
    result = validator.validate(invalid_question)
    assert result["is_valid"] is False
    assert result["needs_revision"] is True
    assert any("MCQs require one correct option" in issue or "exactly four options" in issue for issue in result["validation_issues"])

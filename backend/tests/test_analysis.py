from __future__ import annotations

from app.services.document_analyzer import DocumentAnalyzer


def test_analysis_builds_source_topic_map():
    text = (
        "Machine learning algorithms classify examples. "
        "Database normalization reduces duplicate records. "
        "Definition: precision is the fraction of relevant retrieved items. "
        "Formula: precision = true positives / predicted positives. "
        "Application: evaluate a classifier on customer data. "
        "Question 1: Compare precision and recall?"
    )
    docs = [{"filename": "source.pdf", "extracted_text": text}]
    analysis = DocumentAnalyzer().analyze(
        docs,
        subject="Computer Science",
        academic_level="undergraduate",
    )
    assert len(analysis["topics"]) >= 2
    assert analysis["concepts"]
    assert analysis["definitions"]
    assert analysis["formulas"]
    assert analysis["applications"]
    assert analysis["existing_questions"]
    assert analysis["learning_objectives"]
    assert analysis["topic_map"]

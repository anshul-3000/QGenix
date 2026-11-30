from __future__ import annotations

from app.schemas.generation import QuestionGenerationConfig
from app.services.question_blueprint import QuestionBlueprintBuilder


def test_blueprint_balances_topics_and_mixed_difficulty():
    config = QuestionGenerationConfig(
        academic_level="undergraduate",
        subject="Computer Science",
        difficulty_mode="mixed",
        question_types=["mcq", "scenario_based"],
        generation_mode="both",
        question_count=10,
    )
    analysis = {
        "topics": [
            {"name": "Machine Learning", "subtopics": ["Training", "Metrics"]},
            {"name": "Database", "subtopics": ["Normalization", "Indexing"]},
        ],
        "learning_objectives": ["Explain models.", "Apply evaluation metrics."],
    }
    blueprints = QuestionBlueprintBuilder().build(config, analysis)
    assert len(blueprints) == 10
    topics = {b.topic for b in blueprints}
    assert topics == {"Machine Learning", "Database"}
    difficulties = {b.difficulty for b in blueprints}
    assert len(difficulties) > 1
    assert all(b.difficulty in {1, 2, 3, 4, 5} for b in blueprints)

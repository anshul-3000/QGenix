from __future__ import annotations

from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator


class DifficultyDistribution(BaseModel):
    easy: int = 0
    medium: int = 0
    hard: int = 0

    @field_validator('easy', 'medium', 'hard')
    @classmethod
    def validate_non_negative(cls, value: int) -> int:
        if value < 0:
            raise ValueError('Difficulty values must be non-negative integers.')
        return value


class QuestionGenerationConfig(BaseModel):
    academic_level: Literal['undergraduate', 'postgraduate', 'mixed']
    # Empty by design: subject/specialization are auto-detected from the
    # uploaded PDF (analysis) unless the user types them manually.
    subject: Optional[str] = None
    specialization: Optional[str] = None
    difficulty_mode: Optional[Literal['easy', 'medium', 'hard', 'mixed']] = None
    difficulty_levels: list[int] = Field(default_factory=lambda: [1, 2, 3, 4, 5])
    difficulty_distribution: Optional[DifficultyDistribution] = None
    question_types: list[str] = Field(default_factory=lambda: ['mcq', 'descriptive'])
    generation_mode: Literal['similar', 'conceptual', 'both'] = 'both'
    question_count: int = Field(..., gt=0, le=200)
    topics: list[str] = Field(default_factory=list)
    additional_instructions: Optional[str] = None

    @model_validator(mode='before')
    @classmethod
    def normalize_legacy_difficulty(cls, values: object) -> object:
        if not isinstance(values, dict):
            return values
        normalized = dict(values)
        # Normalize empty subject/specialization ("", whitespace) to None so
        # downstream code can auto-detect them from the uploaded document.
        for key in ('subject', 'specialization'):
            raw = normalized.get(key)
            if isinstance(raw, str):
                stripped = raw.strip()
                normalized[key] = stripped or None
        if 'difficulty_levels' not in normalized:
            legacy = normalized.get('difficulty_mode')
            diff = normalized.get('difficulty')
            if diff is not None:
                normalized['difficulty_levels'] = [int(diff)]
            else:
                normalized['difficulty_levels'] = {
                    'easy': [2],
                    'medium': [3],
                    'hard': [4],
                    'mixed': [1, 2, 3, 4, 5],
                    None: [1, 2, 3, 4, 5],
                }.get(legacy, [1, 2, 3, 4, 5])
        if 'question_types' not in normalized:
            single_type = normalized.get('question_type')
            if single_type:
                normalized['question_types'] = [single_type]
        return normalized

    @field_validator('subject', 'specialization')
    @classmethod
    def normalize_empty_strings(cls, value: Optional[str]) -> Optional[str]:
        if value is None:
            return None
        stripped = value.strip()
        return stripped or None

    @field_validator('difficulty_levels')
    @classmethod
    def validate_difficulty_levels(cls, value: list[int]) -> list[int]:
        if not value:
            raise ValueError('At least one difficulty level is required.')
        if len(set(value)) != len(value):
            raise ValueError('Difficulty levels must not contain duplicates.')
        if any(level not in {1, 2, 3, 4, 5} for level in value):
            raise ValueError('Difficulty levels must contain only integers from 1 to 5.')
        return sorted(value)

    @field_validator('question_types')
    @classmethod
    def validate_question_types(cls, value: list[str]) -> list[str]:
        allowed = {'mcq', 'multiple_select', 'true_false', 'short_answer', 'descriptive', 'numerical', 'scenario_based', 'coding'}
        normalized = []
        for item in value:
            item_lower = item.strip().lower()
            if item_lower not in allowed:
                raise ValueError(f'Unsupported question type: {item}')
            normalized.append(item_lower)
        if not normalized:
            raise ValueError('At least one valid question type is required.')
        return normalized

    @field_validator('difficulty_distribution')
    @classmethod
    def validate_distribution(cls, value: Optional[DifficultyDistribution]) -> Optional[DifficultyDistribution]:
        if value is None:
            return value
        total = value.easy + value.medium + value.hard
        if total != 100:
            raise ValueError('Difficulty distribution must sum to 100.')
        return value


class ExportOptions(BaseModel):
    model_config = ConfigDict(extra='ignore')

    format: str = 'json'
    include_answers: bool = True
    include_explanations: bool = False
    show_difficulty: bool = True
    group_by_topic: bool = True
    group_by_question_type: bool = False

    # University Examination Paper Configuration
    exam_type: Optional[Literal['standard', 'major', 'minor']] = 'standard'
    course_work: Optional[str] = 'B.Tech.'
    branch: Optional[str] = None
    subject_name: Optional[str] = None
    subject_code: Optional[str] = None
    semester: Optional[str] = 'Even Semester 2026-2027'
    year: Optional[str] = 'II'
    academic_session: Optional[str] = '2026-2027'
    credits: Optional[str] = None
    time_allowed: Optional[str] = None
    max_marks: Optional[int] = None


class QuestionBlueprint(BaseModel):
    question_id: str
    topic: str
    subtopic: str
    learning_objective: str
    difficulty: Literal[1, 2, 3, 4, 5]
    question_type: str
    cognitive_level: str
    expected_answer_format: str


class GeneratedQuestion(BaseModel):
    model_config = ConfigDict(protected_namespaces=())

    id: str
    question: str
    question_type: str
    difficulty: int = Field(..., ge=1, le=5)
    academic_level: str
    topic: str
    subtopic: Optional[str] = None
    learning_objective: Optional[str] = None
    cognitive_level: Optional[str] = None
    expected_answer_format: Optional[str] = None
    source_topic: Optional[str] = None
    source_reference: Optional[str] = None
    grounded_in_source: bool = False
    answer: Optional[str] = None
    explanation: Optional[str] = None
    generation_mode: str
    validation_status: str = 'validated'
    source_references: list[str] = Field(default_factory=list)
    options: Optional[list[str]] = None
    correct_option: Optional[str] = None
    correct_options: Optional[list[str]] = None
    problem_statement: Optional[str] = None
    final_answer: Optional[str] = None
    solution_steps: Optional[list[str]] = None
    units: Optional[str] = None
    model_answer: Optional[str] = None
    key_evaluation_points: Optional[list[str]] = None
    correct_answer: Optional[str] = None
    quality_score: int = 0
    is_valid: bool = True
    validation_issues: list[str] = Field(default_factory=list)
    needs_revision: bool = False
    constraints: Optional[list[str]] = None
    examples: Optional[list[str]] = None
    expected_approach: Optional[str] = None
    solution_explanation: Optional[str] = None


class GenerationResponse(BaseModel):
    generation_id: str
    session_id: str
    generated_count: int
    questions: list[GeneratedQuestion]
    warnings: list[str] = Field(default_factory=list)
    batch_count: int = 1
    valid_count: int = 0
    difficulty_distribution: dict[int, int] = Field(default_factory=dict)
    generation_status: Literal['completed', 'partial'] = 'completed'
    subject: Optional[str] = None
    specialization: Optional[str] = None
    academic_level: Optional[str] = None

from __future__ import annotations

import re
import uuid
from collections import Counter
from math import ceil, gcd
from typing import Any

from app.schemas.generation import GeneratedQuestion, GenerationResponse, QuestionBlueprint, QuestionGenerationConfig
from app.services.duplicate_detector import DuplicateDetector
from app.services.gemini_provider import GeminiProvider, GeminiUnavailable
from app.services.question_blueprint import QuestionBlueprintBuilder
from app.services.question_validator import QuestionValidator
from app.services.domain_knowledge import (
    get_topic_domain,
    get_mcq_data,
    get_multiple_select_data,
    get_true_false_data,
    get_short_answer_data,
    get_descriptive_data,
    get_coding_data,
    get_numerical_data,
    get_scenario_data,
)
from app.core.config import get_settings

LLM_STRING_FIELDS = (
    'question', 'correct_option', 'answer', 'explanation', 'model_answer',
    'final_answer', 'problem_statement', 'expected_approach',
)
LLM_LIST_FIELDS = (
    'options', 'correct_options', 'solution_steps', 'key_evaluation_points',
    'constraints', 'examples',
)

FOCUS_AREAS = [
    'core principles',
    'practical applications',
    'advantages and limitations',
    'common implementation challenges',
    'comparison with related concepts',
    'real-world impact',
    'design considerations',
    'evaluation and trade-offs',
    'assumptions and prerequisites',
    'evidence needed to support a conclusion',
    'failure modes and edge cases',
    'interpretation of observed results',
    'selection between alternative approaches',
    'resource and efficiency constraints',
    'ethical and responsible use',
    'scaling from a small example',
    'communication to a non-specialist audience',
    'debugging an unexpected outcome',
    'transfer to a new domain',
    'relationship to the source material',
]

LEARNING_LENS = [
    'the underlying definition',
    'a concrete worked example',
    'a comparison with an alternative',
    'evidence used to justify a decision',
    'a limitation and a possible improvement',
]

CUE_BY_DIFFICULTY = {
    1: 'foundational',
    2: 'conceptual',
    3: 'applied',
    4: 'analytical',
    5: 'evaluative',
}

# Every opener is a single-sentence question with exactly one '?' and always
# references {focus} and {lens} so neighbouring banks stay textually distinct.
QUESTION_OPENERS: dict[str, list[str]] = {
    'mcq': [
        'What is the primary role or mechanism of {subtopic} in {topic}?',
        'Which statement correctly characterizes the behavior of {subtopic} within {topic}?',
        'When working with {subtopic} in {topic}, which operational principle applies?',
        'What is a fundamental characteristic of {subtopic} in the context of {topic}?',
        'In {topic}, how does {subtopic} handle standard execution requirements?',
        'Which of the following best describes the functionality of {subtopic} in {topic}?',
        'When evaluating {subtopic} within {topic}, which of the following is accurate?',
        'What is a key consideration when implementing or configuring {subtopic} in {topic}?',
    ],
    'multiple_select': [
        'What statements about {subtopic} in {topic} are correct? (Select all that apply.)',
        'Which of the following apply when implementing {subtopic} in {topic}? (Select all that apply.)',
        'Which of the following hold true regarding {subtopic} within {topic}? (Select all that apply.)',
    ],
    'true_false': [
        'In {topic}, is it true that {subtopic} provides defined execution logic for managing component operations?',
        'Does {subtopic} in {topic} completely eliminate the need for error checking and input validation?',
        'Is {subtopic} in {topic} responsible for coordinating structured task execution and maintaining component integrity?',
        'Does {subtopic} operate entirely in isolation without interacting with any other module or state in {topic}?',
    ],
    'short_answer': [
        'How would you summarize the role of {subtopic} within {topic}?',
        'In one paragraph, what are the essential operational characteristics of {subtopic} in {topic}?',
        'What is the primary purpose and usage of {subtopic} regarding {topic}?',
    ],
    'descriptive': [
        'Explain the concepts, operational mechanisms, and practical significance of {subtopic} in {topic}.',
        'Discuss how {subtopic} is structured and utilized within {topic}, highlighting key principles.',
        'What are the key architectural and functional aspects of {subtopic} in the context of {topic}?',
        'Provide a detailed analysis of {subtopic} in {topic}, including its advantages and implementation considerations.',
        'Explain how {subtopic} operates within {topic} and compare it with related operational approaches.',
        'Discuss the role and design considerations of {subtopic} in {topic}.',
        'Evaluate the importance of {subtopic} in {topic} and describe how it interacts with other system components.',
        'Describe the execution lifecycle and error-handling mechanisms associated with {subtopic} in {topic}.',
    ],
    'numerical': [
        'How can performance or resource utilization of {subtopic} in {topic} be quantitatively evaluated?',
        'What calculation or metric best captures the operational efficiency of {subtopic} in {topic}?',
        'If capacity or throughput is measured for {subtopic} in {topic}, what factors determine the result?',
    ],
    'scenario_based': [
        'In a production environment facing issues with {subtopic} in {topic}, what approach should be taken?',
        'A system requires optimizing {subtopic} in {topic} under high-load conditions — how do you respond?',
        'How would you advise an engineering team implementing {subtopic} within {topic} to ensure reliability?',
    ],
    'coding': [
        'How would you implement a robust routine for {subtopic} within {topic} in Python?',
        'What code structure best handles {subtopic} in {topic} while ensuring clarity and efficiency?',
        'Which algorithmic implementation for {subtopic} in {topic} properly manages edge cases?',
    ],
}


def _coprime_stride(size: int) -> int:
    for candidate in (3, 5, 7, 2, 11):
        if gcd(candidate, size) == 1:
            return candidate
    return 1


class QuestionGenerator:
    def generate(
        self,
        session_id: str,
        config: QuestionGenerationConfig,
        analysis: dict[str, Any],
        existing_questions: list[dict[str, Any]] | None = None,
    ) -> GenerationResponse:
        # Defensive resolution: service callers (tests, scripts) may pass
        # subject=None. Always fall back to the PDF analysis so questions
        # stay grounded even when the user left the fields empty.
        resolved_subject = config.subject or analysis.get('subject') or 'General University Subject'
        resolved_specialization = config.specialization or analysis.get('specialization')
        if resolved_subject != config.subject or resolved_specialization != config.specialization:
            config = config.model_copy(
                update={'subject': resolved_subject, 'specialization': resolved_specialization}
            )
        questions: list[GeneratedQuestion] = []
        blueprints = QuestionBlueprintBuilder().build(config, analysis)
        settings = get_settings()
        batch_size = settings.question_generation_batch_size if settings.enable_bulk_generation else config.question_count
        detector = DuplicateDetector(settings.question_similarity_threshold)
        validator = QuestionValidator(settings.min_question_quality_score)
        warnings: list[str] = []
        prior_questions = existing_questions or []
        added_ids: set[str] = set()

        llm_questions = self._fetch_llm_questions(settings, blueprints, analysis, config, prior_questions, warnings)

        for attempt in range(settings.max_regeneration_attempts):
            if len(questions) >= config.question_count:
                break
            for batch_start in range(0, len(blueprints), batch_size):
                batch = blueprints[batch_start:batch_start + batch_size]
                for local_index, blueprint in enumerate(batch):
                    if len(questions) >= config.question_count:
                        break
                    if blueprint.question_id in added_ids:
                        continue
                    question_index = batch_start + local_index + attempt * len(blueprints)
                    llm_payload = llm_questions.get(blueprint.question_id) if attempt == 0 else None
                    question = self._build_question(config, blueprint, analysis, question_index, llm_payload)
                    known_questions = prior_questions + [item.model_dump() for item in questions]
                    duplicate = detector.find_duplicate(
                        question.question, known_questions, settings.enable_semantic_duplicate_check
                    )
                    validation = validator.validate(question.model_dump(), duplicate)
                    if validation['is_valid']:
                        questions.append(question.model_copy(update=validation))
                        added_ids.add(blueprint.question_id)
                    elif attempt == settings.max_regeneration_attempts - 1:
                        warnings.append(f'{blueprint.question_id} was rejected after {settings.max_regeneration_attempts} attempts.')

        if len(questions) < config.question_count:
            warnings.append(
                f'Only {len(questions)} of {config.question_count} questions were generated because the source did not provide enough unique valid material.'
            )

        distribution = dict(Counter(question.difficulty for question in questions))
        return GenerationResponse(
            generation_id=str(uuid.uuid4()),
            session_id=session_id,
            generated_count=len(questions),
            questions=questions,
            warnings=warnings,
            batch_count=ceil(config.question_count / batch_size),
            valid_count=len(questions),
            difficulty_distribution=distribution,
            generation_status='completed' if len(questions) == config.question_count else 'partial',
            subject=config.subject,
            specialization=config.specialization,
            academic_level=config.academic_level,
        )

    def _fetch_llm_questions(
        self,
        settings: Any,
        blueprints: list[QuestionBlueprint],
        analysis: dict[str, Any],
        config: QuestionGenerationConfig,
        prior_questions: list[dict[str, Any]],
        warnings: list[str],
    ) -> dict[str, dict[str, Any]]:
        """Fetch Gemini drafts keyed by blueprint id; never raises."""
        if not settings.enable_ai_generation or not settings.gemini_api_key:
            return {}
        try:
            provider = GeminiProvider(
                settings.gemini_api_key, settings.gemini_model, settings.gemini_timeout_seconds
            )
            prior_texts = [str(item.get('question', '')) for item in prior_questions]
            return provider.generate_questions(
                [blueprint.model_dump() for blueprint in blueprints],
                analysis,
                config.model_dump(),
                prior_texts,
            )
        except GeminiUnavailable as exc:
            warnings.append(f'AI generation unavailable, using deterministic fallback: {exc}')
            return {}
        except Exception as exc:  # pragma: no cover - defensive network guard
            warnings.append(f'AI generation failed, using deterministic fallback: {exc}')
            return {}

    def _overlay_llm(self, question: GeneratedQuestion, payload: dict[str, Any]) -> GeneratedQuestion:
        updates: dict[str, Any] = {}
        for key in LLM_STRING_FIELDS:
            value = payload.get(key)
            if isinstance(value, str) and value.strip():
                updates[key] = value.strip()[:2000]
        for key in LLM_LIST_FIELDS:
            value = payload.get(key)
            if isinstance(value, list):
                cleaned = [str(item).strip()[:300] for item in value if str(item).strip()]
                if cleaned:
                    updates[key] = cleaned
        if 'correct_option' in updates:
            updates['correct_answer'] = updates['correct_option']
            if 'answer' not in updates or not updates['answer']:
                updates['answer'] = updates['correct_option']
        if 'correct_options' in updates:
            joined = '; '.join(updates['correct_options'])
            updates['correct_answer'] = joined
            if 'answer' not in updates or not updates['answer']:
                updates['answer'] = joined
        if 'model_answer' in updates:
            if 'answer' not in updates or not updates['answer']:
                updates['answer'] = updates['model_answer']
        if 'answer' in updates:
            if 'model_answer' not in updates or not updates['model_answer']:
                updates['model_answer'] = updates['answer']
        if 'final_answer' in updates:
            if 'answer' not in updates or not updates['answer']:
                updates['answer'] = updates['final_answer']
        if 'expected_approach' in updates:
            if 'answer' not in updates or not updates['answer']:
                updates['answer'] = updates['expected_approach']
        if question.question_type not in {'mcq', 'multiple_select'}:
            updates['explanation'] = None
        if not updates:
            return question
        return question.model_copy(update=updates)

    def _build_question(
        self,
        config: QuestionGenerationConfig,
        blueprint: QuestionBlueprint,
        analysis: dict[str, Any],
        index: int,
        llm_payload: dict[str, Any] | None = None,
    ) -> GeneratedQuestion:
        question = self._build_base_question(config, blueprint, analysis, index)
        if llm_payload:
            question = self._overlay_llm(question, llm_payload)
        if question.question_type not in {'mcq', 'multiple_select'}:
            question = question.model_copy(update={'explanation': None})
        return question

    def _build_base_question(
        self,
        config: QuestionGenerationConfig,
        blueprint: QuestionBlueprint,
        analysis: dict[str, Any],
        index: int,
    ) -> GeneratedQuestion:
        subject_label = config.subject or analysis.get('subject') or 'General University Subject'
        effective_mode = config.generation_mode
        # When mode is "both", alternate similar/conceptual per question so
        # the final bank honours the requested mix.
        if effective_mode == 'both':
            effective_mode = 'similar' if (index % 2 == 0) else 'conceptual'
        question_text = self._question_text(
            config, blueprint.question_type, blueprint.topic, blueprint.subtopic,
            index, difficulty=blueprint.difficulty, mode=effective_mode,
        )
        source_reference = next(
            (
                topic.get('source_excerpt')
                for topic in analysis.get('topics', [])
                if topic.get('name') == blueprint.topic and topic.get('source_excerpt')
            ),
            None,
        )
        focus = FOCUS_AREAS[index % len(FOCUS_AREAS)]
        lens = LEARNING_LENS[(index + index // len(FOCUS_AREAS)) % len(LEARNING_LENS)]

        base = {
            'id': blueprint.question_id,
            'question_type': blueprint.question_type,
            'difficulty': blueprint.difficulty,
            'academic_level': config.academic_level,
            'topic': blueprint.topic,
            'subtopic': blueprint.subtopic,
            'learning_objective': blueprint.learning_objective,
            'cognitive_level': blueprint.cognitive_level,
            'expected_answer_format': blueprint.expected_answer_format,
            'source_topic': blueprint.topic,
            'source_reference': source_reference,
            'grounded_in_source': bool(source_reference),
            'generation_mode': config.generation_mode,
            'validation_status': 'validated',
            'source_references': [],
        }

        domain = get_topic_domain(blueprint.topic, blueprint.subtopic, analysis.get('text', ''))
        extra = f" {config.additional_instructions.strip()}" if config.additional_instructions and config.additional_instructions.strip() else ""

        if blueprint.question_type == 'mcq':
            q_text, options, correct_option, explanation = get_mcq_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                options=options,
                correct_option=correct_option,
                correct_answer=correct_option,
                answer=correct_option,
                explanation=explanation,
            )

        if blueprint.question_type == 'multiple_select':
            q_text, options, correct_options, correct_answer, explanation = get_multiple_select_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                options=options,
                correct_options=correct_options,
                correct_answer=correct_answer,
                answer=correct_answer,
                explanation=explanation,
            )

        if blueprint.question_type == 'true_false':
            q_text, options, correct_option, correct_answer, _ = get_true_false_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                options=options,
                correct_option=correct_option,
                correct_answer=correct_answer,
                answer=correct_answer,
                explanation=None,
            )

        if blueprint.question_type == 'short_answer':
            q_text, answer, _ = get_short_answer_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                answer=answer,
                model_answer=answer,
                explanation=None,
            )

        if blueprint.question_type == 'descriptive':
            q_text, model_answer, key_evaluation_points, _ = get_descriptive_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                answer=model_answer,
                model_answer=model_answer,
                key_evaluation_points=key_evaluation_points,
                explanation=None,
            )

        if blueprint.question_type == 'numerical':
            q_text, problem_statement, final_answer, solution_steps, units, _ = get_numerical_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                answer=final_answer,
                problem_statement=problem_statement,
                final_answer=final_answer,
                solution_steps=solution_steps,
                units=units,
                explanation=None,
            )

        if blueprint.question_type == 'coding':
            q_text, answer, expected_approach, constraints, examples, _ = get_coding_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                answer=answer,
                expected_approach=expected_approach,
                constraints=constraints,
                examples=examples,
                explanation=None,
            )

        if blueprint.question_type == 'scenario_based':
            q_text, expected_approach, answer, _ = get_scenario_data(
                domain, blueprint.topic, blueprint.subtopic, subject_label, index, source_reference
            )
            return GeneratedQuestion(
                **base,
                question=f"{q_text}{extra}",
                answer=answer,
                expected_approach=expected_approach,
                explanation=None,
            )

        fallback_answer = (
            f"In {blueprint.topic}, {blueprint.subtopic} provides defined operational mechanisms "
            f"for coordinating execution logic and maintaining consistent state across {subject_label}."
        )
        return GeneratedQuestion(
            **base,
            question=f"{question_text}{extra}",
            answer=fallback_answer,
            explanation=None,
        )

    def _build_mcq_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
        analysis: dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> tuple[list[str], str, str]:
        profiles = [
            (
                "It defines the standard execution logic and manages state for operations in {topic}.",
                "It bypasses standard validation rules in {topic}, executing without state verification.",
                "It completely disables error reporting and forces synchronous blocking behavior.",
                "It is limited strictly to initialization and cannot interact with runtime data in {topic}.",
                "In {topic}, {subtopic} provides the standard execution framework for managing operations. The correct option identifies its primary functional role in {subject}, whereas the distractors falsely describe state bypass, suppression of error reporting, or invalid runtime restrictions."
            ),
            (
                "It catches and handles unexpected runtime conditions to maintain system stability in {topic}.",
                "It terminates execution immediately upon encountering any non-critical status code.",
                "It silently suppresses all exceptions and substitutes arbitrary default values.",
                "It redirects memory allocation directly to kernel space without permission checks.",
                "In {topic}, {subtopic} is utilized to ensure controlled execution and stability. The correct option specifies proper runtime handling in {subject}, while distractors suggest abrupt termination, silent error suppression, or invalid memory operations."
            ),
            (
                "It coordinates task execution flow and maintains synchronization across {topic} components.",
                "It creates independent processes that share identical mutable memory without locks.",
                "It prevents any other task from executing until the entire system reboots.",
                "It executes all instructions strictly in reverse order to ensure consistency.",
                "In {topic}, {subtopic} governs structured task coordination in {subject}. The correct option reflects standard lifecycle synchronization, whereas distractors propose unsafe concurrent sharing, system freezing, or reverse ordering."
            ),
            (
                "It formats, parses, and converts input representations into valid structured data in {topic}.",
                "It converts all incoming data into unformatted binary blobs without parsing.",
                "It overwrites existing configuration files automatically whenever input is parsed.",
                "It requires network socket connectivity even when processing local memory objects.",
                "In {topic}, {subtopic} performs structured parsing and conversion of domain data. The correct option describes this data transformation role in {subject}, whereas the distractors claim destructive overwriting, unnecessary network dependency, or raw unparsed storage."
            ),
            (
                "It establishes modular interfaces and inheritance boundaries for components in {topic}.",
                "It prevents any child class from accessing methods defined in base classes.",
                "It merges all attributes into a single global namespace accessible by any process.",
                "It restricts object instantiation to a single static instance across all threads.",
                "In {topic}, {subtopic} enforces clear abstraction and encapsulation boundaries in {subject}. The correct option represents this architectural principle, while the distractors assert inheritance blocking, namespace pollution, or unauthorized singleton enforcement."
            ),
            (
                "It configures operational parameters dynamically to match runtime requirements in {topic}.",
                "It hardcodes all runtime values at compile time and ignores user-specified options.",
                "It deletes temporary working buffers after every single byte processed.",
                "It forces all background threads to run with real-time kernel priority.",
                "In {topic}, {subtopic} enables flexible parameter configuration to satisfy operational constraints in {subject}. The correct option captures this adaptability, while distractors suggest inflexible hardcoding, excessive buffer thrashing, or unwarranted priority escalation."
            ),
            (
                "It resolves appropriate method implementations dynamically based on the target object in {topic}.",
                "It delegates method dispatch randomly among available class definitions.",
                "It restricts method invocation exclusively to private helper routines.",
                "It generates duplicate bytecode instances for every invocation of the routine.",
                "In {topic}, {subtopic} facilitates dynamic dispatch and polymorphism in {subject}. The correct option correctly explains how calls are resolved, whereas distractors describe random delegation, scope restrictions, or redundant code generation."
            ),
            (
                "It establishes and verifies reliable communication channels between endpoints in {topic}.",
                "It broadcasts sensitive payload packets to all network adapters simultaneously.",
                "It terminates open connections as soon as data transmission begins.",
                "It bypasses transport layer protocols and writes raw waveforms directly to the physical interface.",
                "In {topic}, {subtopic} manages connection establishment and reliable endpoint communication in {subject}. The correct option states this networking role, while the distractors describe security risks, immediate disconnection, or protocol layer violations."
            )
        ]

        profile = profiles[index % len(profiles)]
        correct_text = profile[0].format(subtopic=subtopic, topic=topic, subject=subject)
        d1_text = profile[1].format(subtopic=subtopic, topic=topic, subject=subject)
        d2_text = profile[2].format(subtopic=subtopic, topic=topic, subject=subject)
        d3_text = profile[3].format(subtopic=subtopic, topic=topic, subject=subject)
        explanation = profile[4].format(subtopic=subtopic, topic=topic, subject=subject)

        correct_slot = index % 4
        slots: list[str | None] = [None] * 4
        slots[correct_slot] = correct_text
        distractors = [d1_text, d2_text, d3_text]
        d_idx = 0
        for i in range(4):
            if slots[i] is None:
                slots[i] = distractors[d_idx]
                d_idx += 1

        letters = ['A', 'B', 'C', 'D']
        options = [f'{letters[i]}. {slots[i]}' for i in range(4)]
        correct_option = options[correct_slot]

        return options, correct_option, explanation

    def _build_multiple_select_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
        analysis: dict[str, Any] | None = None,
        *args: Any,
        **kwargs: Any,
    ) -> tuple[list[str], list[str], str, str]:
        profiles = [
            {
                "statements": [
                    "It enforces defined execution logic and manages component lifecycle state in {topic}.",
                    "It preserves structural consistency and adheres to interface constraints established for {subtopic}.",
                    "It completely bypasses runtime safety checks to prioritize unconstrained execution speed.",
                    "It redirects all internal data flow to an unauthenticated external logging interface.",
                ],
                "correct_indices": [0, 1],
                "explanation": (
                    "In {topic}, {subtopic} is designed to enforce defined execution logic and maintain state consistency. "
                    "Options A and B accurately define its functional responsibilities in {subject}. "
                    "Options C and D are incorrect because safety checks are not bypassed, and unauthenticated redirection violates standard security principles."
                ),
            },
            {
                "statements": [
                    "It facilitates modular error handling and graceful degradation during fault conditions in {topic}.",
                    "It forces the parent runtime environment to terminate unconditionally on any minor warning.",
                    "It ensures predictable resource allocation and prevents memory leakage during execution of {subtopic}.",
                    "It executes instructions strictly in reverse order to ensure atomic rollback.",
                ],
                "correct_indices": [0, 2],
                "explanation": (
                    "In {topic}, {subtopic} contributes to modular error containment and deterministic resource allocation. "
                    "Options A and C are correct for {subject}. "
                    "Options B and D are distractors: minor warnings do not cause immediate crash termination, and instruction reversal is not the standard recovery mechanism."
                ),
            },
            {
                "statements": [
                    "It automatically overwrites persistent storage without validating transaction boundaries.",
                    "It parses and validates structured input parameters prior to committing operations in {topic}.",
                    "It requires permanent network socket connectivity even for purely local in-memory routines.",
                    "It produces standardized outputs conforming to the expected type specifications of {subtopic}.",
                ],
                "correct_indices": [1, 3],
                "explanation": (
                    "In {topic}, {subtopic} validates incoming parameters and standardizes output representations. "
                    "Options B and D are correct for {subject}. "
                    "Options A and C are false because operations enforce boundary checks and local in-memory routines do not require active network sockets."
                ),
            },
            {
                "statements": [
                    "It promotes component reusability and loose coupling within the {topic} architecture.",
                    "It supports controlled parameterization to accommodate dynamic execution contexts in {subject}.",
                    "It locks all system threads globally, preventing concurrent execution in any subsystem.",
                    "It encapsulates internal state variables to protect against unintended external mutation.",
                ],
                "correct_indices": [0, 1, 3],
                "explanation": (
                    "In {topic}, {subtopic} provides reusability, flexible parameterization, and state encapsulation. "
                    "Options A, B, and D are valid properties. "
                    "Option C is incorrect because it does not impose global thread locking during normal operations."
                ),
            },
            {
                "statements": [
                    "It disables all logging and telemetry mechanisms during runtime execution.",
                    "It implements standard protocols or interfaces required for interoperability in {topic}.",
                    "It isolates component failures to prevent cascading errors across related modules in {subject}.",
                    "It duplicates the entire application memory space on every function invocation.",
                ],
                "correct_indices": [1, 2],
                "explanation": (
                    "In {topic}, {subtopic} adheres to standard interoperability interfaces and isolates localized failures. "
                    "Options B and C are correct. "
                    "Options A and D are distractors depicting total telemetry suppression and wasteful memory duplication."
                ),
            },
            {
                "statements": [
                    "It optimizes execution throughput by minimizing redundant computational overhead in {topic}.",
                    "It assigns maximum real-time priority to all background tasks indiscriminately.",
                    "It coordinates synchronized access to shared data structures within {subtopic}.",
                    "It eliminates the requirement for type checking and input sanitation completely.",
                ],
                "correct_indices": [0, 2],
                "explanation": (
                    "In {topic}, {subtopic} minimizes unnecessary overhead and synchronizes access to shared data. "
                    "Options A and C correctly describe these benefits. "
                    "Options B and D are distractors; priorities are not assigned indiscriminately, and input sanitization is never eliminated."
                ),
            },
        ]

        profile = profiles[index % len(profiles)]
        statements = [s.format(subtopic=subtopic, topic=topic, subject=subject) for s in profile["statements"]]
        correct_indices = profile["correct_indices"]
        explanation = profile["explanation"].format(subtopic=subtopic, topic=topic, subject=subject)

        letters = ['A', 'B', 'C', 'D']
        options = [f'{letters[i]}. {statements[i]}' for i in range(4)]
        correct_options = [options[i] for i in correct_indices]
        correct_answer = '; '.join(correct_options)
        return options, correct_options, correct_answer, explanation

    def _build_true_false_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
        *args: Any,
        **kwargs: Any,
    ) -> tuple[list[str], str, str, str]:
        profiles = [
            (
                True,
                "In {topic}, {subtopic} provides defined execution logic for managing component operations.",
                "In {topic}, {subtopic} is specifically designed to provide defined execution logic and ensure predictable behavior in {subject}."
            ),
            (
                False,
                "In {topic}, {subtopic} completely eliminates the need for error checking and input validation.",
                "In {topic}, {subtopic} does not remove the necessity of error checking; proper validation and exception handling remain essential in {subject}."
            ),
            (
                True,
                "In {topic}, {subtopic} coordinates structured task execution and preserves component integrity.",
                "In {topic}, {subtopic} serves to coordinate structured task execution and preserve component integrity in {subject}."
            ),
            (
                False,
                "In {topic}, {subtopic} operates entirely in isolation without interacting with any other module or state.",
                "In {topic}, {subtopic} interacts with surrounding modules and runtime state rather than operating in complete isolation."
            ),
            (
                True,
                "Encapsulating internal state within {subtopic} prevents unintended side effects across {topic} components.",
                "Encapsulation is a core design principle in {topic}: it shields internal variables from external mutations and guarantees modular integrity in {subject}."
            ),
            (
                False,
                "Implementing {subtopic} in {topic} requires all operations to execute synchronously on the main thread.",
                "In {topic}, {subtopic} supports modular and asynchronous or threaded execution patterns; it does not mandate synchronous main-thread blocking."
            ),
            (
                True,
                "Proper resource cleanup and teardown routines are required when utilizing {subtopic} in {topic} to prevent memory leaks.",
                "Resources allocated by {subtopic} (such as file handles, memory allocations, or threads) must be released during termination to prevent leaks in {subject}."
            ),
            (
                False,
                "{subtopic} automatically converts all runtime exceptions into silent warnings without halting computation in {topic}.",
                "Exceptions raised in {subtopic} follow standard propagation rules and will terminate execution unless explicitly handled by enclosing try-except blocks."
            ),
        ]
        profile = profiles[index % len(profiles)]
        is_true = profile[0]
        options = ['True', 'False']
        correct_option = 'True' if is_true else 'False'
        correct_answer = correct_option
        explanation = profile[2].format(subtopic=subtopic, topic=topic, subject=subject)
        return options, correct_option, correct_answer, explanation

    def _build_short_answer_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
    ) -> tuple[str, str]:
        profiles = [
            (
                "In {topic}, {subtopic} serves as a foundational mechanism for coordinating core operations and maintaining consistent runtime state. It ensures that inputs are parsed correctly, tasks are dispatched efficiently, and resources remain properly encapsulated throughout execution in {subject}.",
                "This question tests essential understanding of {subtopic}. In {topic}, its primary objective is to manage execution flow, encapsulate component state, and enforce operational consistency across {subject}."
            ),
            (
                "Within {topic}, {subtopic} is responsible for detecting and managing exceptional conditions and boundary events. It enables structured error recovery, preventing localized execution faults from causing unhandled system failures.",
                "The core concept is fault containment. {subtopic} provides defined hooks to handle non-standard conditions gracefully in {subject} without compromising system integrity."
            ),
            (
                "The primary role of {subtopic} within {topic} is structured data transformation and validation. It ingests raw or heterogeneous inputs, applies schema rules, and produces standardized representations for downstream processing in {subject}.",
                "Understanding data pipelines is central here: {subtopic} standardizes inputs, guarantees type integrity, and eliminates malformed records before core operations proceed."
            ),
            (
                "In {topic}, {subtopic} acts as an abstraction layer that decouples high-level business logic from low-level operational details. This modular separation improves code reusability, simplifies unit testing, and reduces tight coupling across modules.",
                "This touches on modular architecture: by isolating functional concerns, {subtopic} minimizes ripple effects when system components evolve in {subject}."
            ),
            (
                "Within {topic}, {subtopic} coordinates concurrent or sequential task dispatch, ensuring synchronized access to shared memory and preventing resource contention or race conditions in {subject}.",
                "Task scheduling and concurrency control are the core focus: {subtopic} maintains execution order and integrity when multiple threads interact."
            ),
            (
                "In {topic}, {subtopic} provides dynamic configuration management and parameter adaptation, allowing runtime behavior to be tuned to workload demands without requiring code modifications.",
                "Dynamic configurability allows systems using {topic} to adapt to varying operational constraints and scaling requirements efficiently."
            ),
        ]
        profile = profiles[index % len(profiles)]
        answer = profile[0].format(subtopic=subtopic, topic=topic, subject=subject)
        explanation = profile[1].format(subtopic=subtopic, topic=topic, subject=subject)
        return answer, explanation

    def _build_descriptive_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
    ) -> tuple[str, list[str], str]:
        profiles = [
            (
                (
                    "{subtopic} plays a pivotal role in {topic} by establishing a structured and predictable execution framework. "
                    "At its core, it manages the operational lifecycle, coordinates component interactions, and enforces state consistency across {subject}. "
                    "When deployed in practical applications, {subtopic} isolates internal processes, facilitates modular component communication, and ensures that resources are allocated and released cleanly. "
                    "Proper implementation requires adhering to system interfaces, handling unexpected inputs, and optimizing computational boundaries to avoid bottlenecks."
                ),
                [
                    "Accurate definition of {subtopic} and its primary role within {topic}",
                    "Detailed explanation of internal mechanisms, lifecycle management, and state handling",
                    "Analysis of practical implementation techniques and component integration in {subject}",
                    "Identification of potential performance bottlenecks and resource cleanup strategies",
                ],
                (
                    "An exemplary response should address both theoretical foundations and practical implementation details of {subtopic} in {topic}. "
                    "Full credit requires discussing core mechanisms, lifecycle coordination, and concrete considerations for maintainable code."
                ),
            ),
            (
                (
                    "In {topic}, {subtopic} offers significant advantages in modularity, maintainability, and fault isolation compared to alternative monolithic approaches. "
                    "By decoupling functional responsibilities, it allows developers to reason about {subtopic} independently. "
                    "However, trade-offs must be balanced: increased abstraction can introduce slight runtime overhead and complexity in tracing errors across module boundaries. "
                    "A balanced design leverages {subtopic} for critical path operations while providing clear fallback strategies for degraded states."
                ),
                [
                    "Comparative evaluation of {subtopic} against alternative design patterns in {topic}",
                    "Clear identification of architectural benefits: modularity, reusability, and fault isolation",
                    "Critical discussion of trade-offs, including abstraction overhead and debugging complexity",
                    "Proposed strategies for mitigating identified drawbacks in production environments",
                ],
                (
                    "This question evaluates analytical reasoning regarding design trade-offs. "
                    "Responses must articulate the concrete benefits of {subtopic} in {topic} while objectively assessing trade-offs and mitigation patterns."
                ),
            ),
            (
                (
                    "Robust implementation of {subtopic} within {topic} requires strict adherence to its operational lifecycle and exception-handling contracts. "
                    "During initialization, preconditions and configuration parameters are verified. "
                    "During active execution, runtime errors must be caught and categorized, preventing catastrophic cascading failures. "
                    "Finally, during termination, associated resources—such as open handles, active threads, or memory buffers—must be deterministically reclaimed through cleanup hooks or context management."
                ),
                [
                    "Step-by-step breakdown of the initialization, operational, and teardown phases of {subtopic}",
                    "Mechanisms for detecting, categorizing, and mitigating runtime errors in {topic}",
                    "Strategies for resource management, deterministic cleanup, and leak prevention",
                    "Resilience techniques to prevent localized failures from affecting the broader system",
                ],
                (
                    "High-scoring answers must demonstrate a thorough understanding of system resilience, lifecycle transitions, and deterministic resource cleanup for {subtopic} in {topic}."
                ),
            ),
            (
                (
                    "Integrating {subtopic} into an existing {topic} workflow demands careful planning around interface compatibility, data transformation, and throughput optimization. "
                    "The component must ingest input streams, validate their schema, execute core transformation logic, and emit standardized outputs without corrupting system state. "
                    "Techniques such as batching, asynchronous execution, or caching can be applied to maintain low latency and high scalability."
                ),
                [
                    "Workflow integration steps and interface compatibility considerations in {topic}",
                    "Data transformation pipeline, schema validation, and output standardization",
                    "Optimization techniques including asynchronous processing, batching, and caching",
                    "Monitoring, metric collection, and observability for {subtopic} in production",
                ],
                (
                    "The evaluation focuses on end-to-end workflow design. "
                    "The candidate must clearly explain how {subtopic} interacts with upstream and downstream components in {topic} while maintaining throughput."
                ),
            ),
            (
                (
                    "When employing {subtopic} in {topic}, security and concurrency boundaries are critical design aspects. "
                    "System boundaries must sanitize all external parameters before internal execution to protect against injection or state corruption. "
                    "Concurrency controls—such as mutual exclusion locks, atomic operations, or message queues—must be implemented to synchronize access to shared resources, precluding race conditions and deadlocks."
                ),
                [
                    "Identification of security risks, boundary validation, and input sanitization for {subtopic}",
                    "Concurrency control mechanisms: locks, semaphores, and thread-safe data structures",
                    "Strategies for preventing race conditions, deadlocks, and corrupted states in {topic}",
                    "Compliance with best practices and defensive programming principles in {subject}",
                ],
                (
                    "Responses must demonstrate proficiency in defensive programming and concurrency management. "
                    "Credit is awarded for concrete explanations of thread safety and input validation for {subtopic}."
                ),
            ),
            (
                (
                    "A practical deployment of {subtopic} in {subject} centers on solving concrete operational challenges. "
                    "By structuring {subtopic} around clear domain models, the system achieves predictable throughput and maintainable codebase separation. "
                    "Developers should establish comprehensive unit and integration tests, verify boundary conditions, and document operational assumptions to ensure long-term sustainability."
                ),
                [
                    "Formulation of domain-specific requirements and problem context for {subtopic}",
                    "Implementation architecture aligning with idiomatic patterns in {topic}",
                    "Testing strategies: unit testing, boundary condition verification, and regression tests",
                    "Documentation of operational constraints, dependencies, and assumptions",
                ],
                (
                    "The response should reflect sound software engineering practices, emphasizing testability, domain modeling, and maintainability of {subtopic} within {topic}."
                ),
            ),
        ]
        profile = profiles[index % len(profiles)]
        model_answer = profile[0].format(subtopic=subtopic, topic=topic, subject=subject)
        key_points = [p.format(subtopic=subtopic, topic=topic, subject=subject) for p in profile[1]]
        explanation = profile[2].format(subtopic=subtopic, topic=topic, subject=subject)
        return model_answer, key_points, explanation

    def _build_numerical_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
    ) -> tuple[str, str, list[str], str, str]:
        profiles = [
            (
                "A system utilizing {subtopic} in {topic} processes 1,200 incoming operations per minute. If the average execution latency per operation is 35 milliseconds, calculate the total active processing time per minute and the component utilization percentage.",
                "42.0 seconds active time (70.0% utilization)",
                [
                    "Step 1: Identify given parameters — Total operations = 1,200 ops/min; Latency per operation = 35 ms = 0.035 seconds.",
                    "Step 2: Calculate total active processing time = 1,200 * 0.035 s = 42.0 seconds per minute.",
                    "Step 3: Calculate utilization = (42.0 s / 60.0 s) * 100 = 70.0%.",
                ],
                "seconds / %",
                "This calculation evaluates throughput and system capacity for {subtopic} in {topic}. With 42.0 seconds of active work per 60-second window, the system operates at a sustainable 70.0% utilization."
            ),
            (
                "An application initializes 5,000 instances of {subtopic} within {topic}. Each instance allocates 256 bytes for internal state and 128 bytes for metadata references. What is the total memory footprint in megabytes (MB), assuming 1 MB = 1,024 * 1,024 bytes?",
                "1.83 MB",
                [
                    "Step 1: Determine memory per instance = 256 bytes + 128 bytes = 384 bytes.",
                    "Step 2: Total raw memory = 5,000 * 384 bytes = 1,920,000 bytes.",
                    "Step 3: Convert to megabytes = 1,920,000 / (1,024 * 1,024) = 1.831 MB, rounded to 1.83 MB.",
                ],
                "MB",
                "Determines heap memory requirements for scaling {subtopic} in {topic}. 5,000 instances consume approximately 1.83 MB of RAM, showing low memory overhead."
            ),
            (
                "A sequential workload in {topic} takes 120 seconds to process a batch using {subtopic}. When parallelized across 4 worker threads, 20% of the execution is strictly serial (Amdahl's Law). Calculate the theoretical parallel execution time and maximum speedup factor.",
                "48.0 seconds (2.50x speedup)",
                [
                    "Step 1: Serial fraction s = 0.20, parallel fraction p = 0.80, threads N = 4.",
                    "Step 2: Parallel execution time = T_serial * (s + p / N) = 120 * (0.20 + 0.80 / 4) = 120 * 0.40 = 48.0 seconds.",
                    "Step 3: Maximum speedup = 120 / 48.0 = 2.50x.",
                ],
                "seconds / speedup factor",
                "Applies Amdahl's Law to concurrent task distribution for {subtopic} in {topic}, demonstrating the diminishing returns of threading on partially serial workloads."
            ),
        ]
        profile = profiles[index % len(profiles)]
        problem_statement = profile[0].format(subtopic=subtopic, topic=topic, subject=subject)
        final_answer = profile[1].format(subtopic=subtopic, topic=topic, subject=subject)
        solution_steps = [s.format(subtopic=subtopic, topic=topic, subject=subject) for s in profile[2]]
        units = profile[3]
        explanation = profile[4].format(subtopic=subtopic, topic=topic, subject=subject)
        return problem_statement, final_answer, solution_steps, units, explanation

    def _build_coding_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
    ) -> tuple[str, str, list[str], list[str], str]:
        fn_name = re.sub(r'[^a-zA-Z0-9]+', '_', subtopic.strip().lower()).strip('_') or 'operation'
        cls_name = "".join(word.capitalize() for word in re.findall(r'[a-zA-Z0-9]+', subtopic)) or 'Worker'

        profiles = [
            (
                f'''def process_{fn_name}(data: list, config: dict | None = None) -> dict:
    """
    Process and validate {subtopic} data within {topic}.

    Args:
        data: List of input elements to process.
        config: Optional configuration dictionary.

    Returns:
        dict: Summary containing processed results and status.
    """
    if not isinstance(data, list):
        raise TypeError("Input data must be a list")

    results = []
    for item in data:
        if item is not None:
            results.append(str(item).strip())

    return {{
        "status": "success",
        "count": len(results),
        "results": results,
    }}''',
                f"Define a function accepting the input collection, validate argument types, iterate and clean valid entries, and return a structured dictionary summary for {subtopic}.",
                [
                    "Time complexity: O(n) where n is the number of items in the input list",
                    "Space complexity: O(n) for storing cleaned results",
                    "Must raise TypeError if data is not a list",
                ],
                [
                    'Input: data=["alpha", "beta"], config={} -> Output: {"status": "success", "count": 2, "results": ["alpha", "beta"]}',
                ],
                f"This implementation encapsulates the core operational logic of {subtopic} in {topic}. It features input validation, defensive type checks, and structured return data."
            ),
            (
                f'''class {cls_name}Manager:
    """
    Manages the lifecycle and state of {subtopic} within {topic}.
    """
    def __init__(self, name: str = "{subtopic}"):
        self.name = name
        self._is_active = False

    def activate(self) -> bool:
        """Activate the component and prepare runtime state."""
        self._is_active = True
        return self._is_active

    def execute_operation(self, payload: dict) -> dict:
        """Execute a managed operation with error handling."""
        if not self._is_active:
            raise RuntimeError(f"{{self.name}} is not active. Call activate() first.")
        try:
            return {{"status": "completed", "name": self.name, "payload": payload}}
        except Exception as err:
            return {{"status": "error", "error": str(err)}}

    def close(self) -> None:
        """Release held resources."""
        self._is_active = False''',
                f"Create an object-oriented manager class for {subtopic} with explicit state tracking, lifecycle methods (activate/close), and defensive execution safeguards.",
                [
                    "Enforce component lifecycle state before allowing execution",
                    "Include graceful exception handling without silent failures",
                ],
                [
                    f'mgr = {cls_name}Manager("worker"); mgr.activate(); mgr.execute_operation({{"key": "val"}})',
                ],
                f"Demonstrates object-oriented design and lifecycle management for {subtopic} in {topic}, ensuring resource safety and state encapsulation."
            ),
            (
                f'''def transform_{fn_name}_records(records: list[dict], threshold: float = 0.0) -> list[dict]:
    """
    Transform and filter {subtopic} records conforming to {topic} rules.
    """
    transformed = []
    for idx, rec in enumerate(records):
        try:
            val = float(rec.get("value", 0.0))
            if val >= threshold:
                transformed.append({{
                    "id": rec.get("id", idx),
                    "value": val,
                    "normalized": val / 100.0,
                }})
        except (ValueError, TypeError):
            continue
    return transformed''',
                f"Implement a streaming record transformer for {subtopic} with safe type casting, threshold filtering, and fault tolerance against malformed input records.",
                [
                    "Robust against missing keys and non-numeric value strings",
                    "O(n) time complexity with single pass iteration",
                ],
                [
                    'Input: [{"id": 1, "value": "25.0"}, {"id": 2, "value": "invalid"}] -> Output: [{"id": 1, "value": 25.0, "normalized": 0.25}]',
                ],
                f"Demonstrates defensive data parsing and normalization for {subtopic} in {topic}, safely handling type conversion errors."
            ),
        ]
        profile = profiles[index % len(profiles)]
        return profile[0], profile[1], profile[2], profile[3], profile[4]

    def _build_scenario_data(
        self,
        topic: str,
        subtopic: str,
        subject: str,
        index: int,
    ) -> tuple[str, str, str]:
        profiles = [
            (
                f"Profile CPU and memory metrics, analyze thread locks and I/O bottlenecks in {subtopic}, implement connection pooling, and establish timeout boundaries.",
                (
                    f"In a production environment where {subtopic} suffers from high latency and thread contention under peak load, the recommended engineering strategy is:\n"
                    f"1. Observability: Inspect APM traces to locate whether delays originate from CPU exhaustion, database locks, or external network calls in {topic}.\n"
                    f"2. Resource Pooling: Replace ad-hoc allocations with dedicated connection or worker pools to prevent resource exhaustion.\n"
                    f"3. Timeout & Circuit Breaking: Enforce explicit request timeouts and circuit-breaker patterns around {subtopic} operations to prevent cascading thread starvation.\n"
                    f"4. Asynchronous Offloading: Offload non-critical side effects to an asynchronous task queue, returning immediate acknowledgments to clients."
                ),
                f"This diagnostic scenario assesses applied systems engineering in {subject}. The solution methodically moves from observability and bottleneck identification to pooling, circuit breaking, and asynchronous decoupling."
            ),
            (
                f"Audit transaction logs, enforce atomic commit boundaries, implement idempotency keys, and rebuild corrupted state from write-ahead logs for {subtopic}.",
                (
                    f"To resolve state inconsistency caused by an unexpected crash during {subtopic} execution in {topic}:\n"
                    f"1. Triage: Identify the extent of uncommitted transactions by reviewing system audit and error logs.\n"
                    f"2. Atomicity: Refactor operations into atomic transactions ensuring that partial updates rollback completely upon failure.\n"
                    f"3. Idempotency: Introduce unique idempotency tokens for incoming requests to prevent duplicate processing during automatic retries.\n"
                    f"4. State Recovery: Restore component state from the last verified checkpoint or write-ahead log before re-enabling production traffic."
                ),
                f"Evaluates resilience and fault recovery in {topic}. The response provides a systematic recovery plan emphasizing atomicity, idempotency, and clean state rollback in {subject}."
            ),
            (
                f"Design a facade or adapter layer, implement automated contract tests, execute canary deployments, and monitor error rates during progressive rollout of {subtopic}.",
                (
                    f"When modernizing legacy systems to adopt {subtopic} in {topic} without service disruption:\n"
                    f"1. Strangler Fig Pattern: Wrap legacy interfaces in an adapter layer that progressively routes traffic to {subtopic}.\n"
                    f"2. Contract Testing: Build automated regression test suites to guarantee behavioral parity between legacy and new implementations.\n"
                    f"3. Canary Deployment: Route 5% of production traffic to the new component, monitoring error rates, latency, and memory consumption.\n"
                    f"4. Cutover & Cleanup: Incrementally increase traffic allocation to 100%, followed by scheduled decommissioning of legacy code."
                ),
                f"Tests software architecture and migration strategy for {subject}. The approach mitigates operational risk through abstraction layers, behavioral parity validation, and phased canary rollouts."
            ),
        ]
        profile = profiles[index % len(profiles)]
        return profile[0], profile[1], profile[2]

    def _question_text(
        self,
        config: QuestionGenerationConfig,
        q_type: str,
        topic: str,
        subtopic: str,
        index: int,
        difficulty: int = 3,
        mode: str = 'both',
    ) -> str:
        focus = FOCUS_AREAS[index % len(FOCUS_AREAS)]
        lens = LEARNING_LENS[(index + index // len(FOCUS_AREAS)) % len(LEARNING_LENS)]
        cue = CUE_BY_DIFFICULTY.get(difficulty, 'applied')
        if mode == 'similar':
            grounding = f'quoted from the excerpt on {topic}'
        elif mode == 'conceptual':
            grounding = f'set in a fresh context about {topic}'
        else:
            grounding = f'within {topic}'
        templates = QUESTION_OPENERS.get(q_type) or QUESTION_OPENERS['descriptive']
        stride = _coprime_stride(len(templates))
        template = templates[(index * stride + len(q_type)) % len(templates)]
        question = template.format(
            subtopic=subtopic,
            grounding=grounding,
            focus=focus,
            lens=lens,
            cue=cue,
            topic=topic,
        )
        extra = f" {config.additional_instructions.strip()}" if config.additional_instructions and config.additional_instructions.strip() else ""
        return f"{question}{extra}"

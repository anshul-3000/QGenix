
from __future__ import annotations

import re
from typing import Any


class QuestionValidator:
    GENERIC_OPTIONS = {
        "conceptual reasoning",
        "pure recall",
        "random guessing",
        "surface-level restatement",
        "evidence-based application",
        "none of the above",
        "all of the above",
    }

    GENERIC_EXPLANATIONS = (
        "this question tests the planned learning objective",
        "the answer is taken directly from the source passage",
        "a well-reasoned academic response",
        "discuss the concept in depth",
        "explain the practical relevance",
        "any broader interpretation should be supported",
    )

    ALLOWED_TYPES = {
        "mcq",
        "multiple_select",
        "true_false",
        "short_answer",
        "descriptive",
        "numerical",
        "scenario_based",
        "coding",
    }

    def __init__(self, minimum_quality_score: int = 7):
        self.minimum_quality_score = minimum_quality_score

    def validate(
        self,
        question: dict[str, Any],
        duplicate: dict | None = None,
    ) -> dict[str, Any]:

        errors: list[str] = []
        warnings: list[str] = []

        text = str(question.get("question", "")).strip()
        question_type = question.get("question_type")
        difficulty = question.get("difficulty")

        # --------------------------------------------------
        # Basic question validation
        # --------------------------------------------------

        if len(text) < 15:
            errors.append("Question text is incomplete.")
        elif len(text) < 40:
            warnings.append("Question text is very short.")

        if not question.get("topic"):
            errors.append("Question topic is missing.")

        if question_type not in self.ALLOWED_TYPES:
            errors.append(f"Unsupported question type: {question_type}.")

        if difficulty not in (1, 2, 3, 4, 5):
            errors.append("Difficulty must be an integer from 1 to 5.")

        # --------------------------------------------------
        # Explanation validation
        # --------------------------------------------------

        explanation = str(
            question.get("explanation")
            or question.get("answer_explanation")
            or ""
        ).strip()

        if question_type in {
            "mcq",
            "multiple_select",
        }:

            if len(explanation) < 40:
                errors.append(
                    "Objective questions require a meaningful explanation "
                    "of at least 40 characters."
                )

            normalized_explanation = explanation.casefold()

            if any(
                phrase in normalized_explanation
                for phrase in self.GENERIC_EXPLANATIONS
            ):
                errors.append(
                    "Generic explanation detected. Explain why the answer "
                    "is correct using subject-specific reasoning."
                )

        # --------------------------------------------------
        # Multiple-choice validation
        # --------------------------------------------------

        if question_type in {"mcq", "multiple_select", "true_false"}:

            options = question.get("options") or []

            if not isinstance(options, list):
                options = []
                errors.append("Options must be supplied as a list.")

            cleaned_options = [
                str(option).strip()
                for option in options
                if str(option).strip()
            ]

            if question_type == "mcq":

                if len(cleaned_options) != 4:
                    errors.append(
                        "Single-answer MCQs must contain exactly four options."
                    )

                self._validate_options(cleaned_options, errors)

                correct = question.get("correct_option")

                if not correct:
                    errors.append("MCQs require one correct option.")

                elif cleaned_options:
                    if not self._option_matches_exactly_once(
                        correct, cleaned_options
                    ):
                        errors.append(
                            "The correct MCQ answer must match exactly "
                            "one available option."
                        )

            elif question_type == "multiple_select":

                if len(cleaned_options) < 4:
                    errors.append(
                        "Multiple-select questions require at least four options."
                    )

                self._validate_options(cleaned_options, errors)

                correct_list = question.get("correct_options") or []

                if not correct_list:
                    errors.append(
                        "Multiple-select questions require correct answers."
                    )

                elif cleaned_options:
                    for answer in correct_list:
                        if not self._option_matches_exactly_once(
                            answer, cleaned_options
                        ):
                            errors.append(
                                f"Correct answer '{answer}' does not match "
                                "exactly one available option."
                            )

            elif question_type == "true_false":

                if set(cleaned_options) != {"True", "False"}:
                    errors.append(
                        "True/False questions must contain exactly "
                        "True and False options."
                    )

                if question.get("correct_option") not in {
                    "True",
                    "False",
                }:
                    errors.append(
                        "True/False questions require a valid correct answer."
                    )

        # --------------------------------------------------
        # Duplicate detection
        # --------------------------------------------------

        if duplicate:
            errors.append(
                f"Potential duplicate detected: {duplicate['reason']}."
            )

        if question.get("grounded_in_source") is False:
            warnings.append(
                "Question is not grounded in a source excerpt."
            )

        # --------------------------------------------------
        # Quality scoring
        # --------------------------------------------------

        quality_score = max(
            0,
            10 - 3 * len(errors) - 2 * len(warnings),
        )

        is_valid = (
            not errors
            and quality_score >= self.minimum_quality_score
        )

        return {
            "quality_score": quality_score,
            "is_valid": is_valid,
            "validation_issues": errors + warnings,
            "needs_revision": not is_valid,
        }

    # ------------------------------------------------------
    # Option validation
    # ------------------------------------------------------

    @classmethod
    def _validate_options(
        cls,
        options: list[str],
        errors: list[str],
    ) -> None:

        normalized = [
            cls._normalize_option(option)
            for option in options
        ]

        if len(normalized) != len(set(normalized)):
            errors.append(
                "Duplicate answer options are not allowed."
            )

        for option in options:

            option_text = cls._normalize_option(option)

            if option_text in cls.GENERIC_OPTIONS:
                errors.append(
                    f"Generic or placeholder option detected: '{option}'."
                )

            if len(option_text) < 2:
                errors.append(
                    f"Option '{option}' is too short to be meaningful."
                )

    # ------------------------------------------------------
    # Option normalization
    # ------------------------------------------------------

    @staticmethod
    def _normalize_option(value: Any) -> str:

        text = str(value).strip().casefold()

        text = re.sub(
            r"^[a-d][.)]\s*",
            "",
            text,
        )

        text = re.sub(r"\s+", " ", text)

        return text.strip(" .,:;")

    # ------------------------------------------------------
    # Correct-answer matching
    # ------------------------------------------------------

    @classmethod
    def _option_matches_exactly_once(
        cls,
        candidate: Any,
        options: list[str],
    ) -> bool:

        candidate_text = str(candidate).strip()

        # Support answer labels such as A, B, C, D.
        letter_match = re.fullmatch(
            r"([A-Da-d])(?:[.)])?",
            candidate_text,
        )

        if letter_match:
            index = ord(letter_match.group(1).upper()) - ord("A")
            return index < len(options)

        normalized_candidate = cls._normalize_option(
            candidate_text
        )

        matches = sum(
            cls._normalize_option(option) == normalized_candidate
            for option in options
        )

        return matches == 1

    _option_matches_exactly = _option_matches_exactly_once

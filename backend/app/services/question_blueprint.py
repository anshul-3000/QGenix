from __future__ import annotations

from uuid import uuid4

from app.schemas.generation import QuestionBlueprint, QuestionGenerationConfig


class QuestionBlueprintBuilder:
    def build(self, config: QuestionGenerationConfig, analysis: dict) -> list[QuestionBlueprint]:
        fallback_subject = config.subject or analysis.get('subject') or 'General University Subject'
        raw_topics = analysis.get('topics') or [{'name': fallback_subject, 'subtopics': ['Core concepts']}]
        # Honor explicit topic filter when the caller passes `topics`.
        requested = [(t or '').strip().lower() for t in (config.topics or []) if (t or '').strip()]
        if requested:
            filtered = [t for t in raw_topics if str(t.get('name', '')).strip().lower() in requested]
            topics = filtered or raw_topics
        else:
            topics = raw_topics
        objectives = analysis.get('learning_objectives') or [f'Explain core concepts in {fallback_subject}.']
        # Conditions from the request are enforced here:
        # - question_types cycles deterministically so every requested type appears.
        # - difficulty_levels (or difficulty_distribution) defines the exact difficulty per slot.
        question_types = config.question_types or ['mcq']
        difficulties = self._difficulty_plan(config, config.question_count)
        blueprints: list[QuestionBlueprint] = []

        for index in range(config.question_count):
            topic = topics[index % len(topics)]
            subtopics = topic.get('subtopics') or ['Core concepts']
            question_type = question_types[index % len(question_types)]
            difficulty = difficulties[index]
            subtopic = subtopics[(index // len(topics)) % len(subtopics)]
            objective = objectives[index % len(objectives)]
            if len(objectives) == 1:
                objective = [
                    f'Explain {subtopic} within {topic.get("name", fallback_subject)}.',
                    f'Apply {subtopic} within {topic.get("name", fallback_subject)}.',
                    f'Analyze trade-offs involving {subtopic} within {topic.get("name", fallback_subject)}.',
                ][index % 3]
            blueprints.append(
                QuestionBlueprint(
                    question_id=f'q_{index + 1:03d}_{uuid4().hex[:8]}',
                    topic=topic.get('name', fallback_subject),
                    subtopic=subtopic,
                    learning_objective=objective,
                    difficulty=difficulty,
                    question_type=question_type,
                    cognitive_level=self._cognitive_level(difficulty),
                    expected_answer_format=self._answer_format(question_type),
                )
            )
        return blueprints

    def _difficulty_plan(self, config: QuestionGenerationConfig, count: int) -> list[int]:
        levels = config.difficulty_levels
        # Explicit percentage split wins when provided (must sum to 100, validated).
        if config.difficulty_distribution is not None:
            return self._distribution_plan(config, count)
        if len(levels) == 1:
            return [levels[0]] * count
        if levels == [1, 2, 3, 4, 5]:
            weights = {1: 0.15, 2: 0.20, 3: 0.30, 4: 0.20, 5: 0.15}
            counts = {level: int(count * weights[level]) for level in levels}
            remainder = count - sum(counts.values())
            for level in sorted(levels, key=lambda item: weights[item], reverse=True):
                if remainder <= 0:
                    break
                counts[level] += 1
                remainder -= 1
            return [level for level in levels for _ in range(counts[level])]
        return [levels[index % len(levels)] for index in range(count)]

    def _distribution_plan(self, config: QuestionGenerationConfig, count: int) -> list[int]:
        dist = config.difficulty_distribution
        assert dist is not None
        easy_count = round(count * dist.easy / 100)
        medium_count = round(count * dist.medium / 100)
        hard_count = count - easy_count - medium_count
        # Clamp rounding drift.
        if hard_count < 0:
            hard_count = 0
        allowed = set(config.difficulty_levels) if config.difficulty_levels != [1, 2, 3, 4, 5] else {1, 2, 3, 4, 5}
        easy_pool = [level for level in (1, 2) if level in allowed] or [1, 2]
        medium_pool = [3] if 3 in allowed else sorted(allowed)
        hard_pool = [level for level in (4, 5) if level in allowed] or [4, 5]
        plan: list[int] = []
        for i in range(easy_count):
            plan.append(easy_pool[i % len(easy_pool)])
        for i in range(medium_count):
            plan.append(medium_pool[i % len(medium_pool)])
        for i in range(hard_count):
            plan.append(hard_pool[i % len(hard_pool)])
        # Interleave so difficulties are mixed instead of grouped.
        interleaved: list[int] = []
        buckets = [
            plan[:easy_count],
            plan[easy_count:easy_count + medium_count],
            plan[easy_count + medium_count:],
        ]
        for i in range(max(len(b) for b in buckets)):
            for bucket in buckets:
                if i < len(bucket):
                    interleaved.append(bucket[i])
        return interleaved[:count]

    def _cognitive_level(self, difficulty: int) -> str:
        return {1: 'Remembering', 2: 'Understanding', 3: 'Application', 4: 'Analysis', 5: 'Synthesis'}[difficulty]

    def _answer_format(self, question_type: str) -> str:
        return {
            'mcq': 'one correct option',
            'multiple_select': 'one or more correct options',
            'true_false': 'true or false',
            'short_answer': 'concise text response',
            'descriptive': 'structured written response',
            'numerical': 'worked calculation',
            'scenario_based': 'reasoned scenario response',
            'coding': 'code and explanation',
        }.get(question_type, 'written response')
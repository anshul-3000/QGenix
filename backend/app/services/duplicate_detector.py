from __future__ import annotations

import re
from difflib import SequenceMatcher


class DuplicateDetector:
    def __init__(self, threshold: float = 0.85):
        self.threshold = threshold

    def normalize(self, text: str) -> str:
        normalized = text.casefold()
        normalized = re.sub(r'[^a-z0-9\s]', ' ', normalized)
        return re.sub(r'\s+', ' ', normalized).strip()

    def similarity(self, first: str, second: str) -> float:
        return SequenceMatcher(None, self.normalize(first), self.normalize(second)).ratio()

    def content_similarity(self, first: str, second: str) -> float:
        stop_words = {
            'a', 'an', 'and', 'about', 'best', 'by', 'for', 'how', 'in', 'is',
            'of', 'on', 'the', 'to', 'used', 'when', 'which', 'within', 'would', 'you',
        }
        first_tokens = set(self.normalize(first).split()) - stop_words
        second_tokens = set(self.normalize(second).split()) - stop_words
        if not first_tokens or not second_tokens:
            return 0.0
        return len(first_tokens & second_tokens) / len(first_tokens | second_tokens)

    def find_duplicate(self, question: str, existing: list[dict], semantic_check: bool = True) -> dict | None:
        normalized = self.normalize(question)
        for candidate in existing:
            candidate_text = candidate.get('question', '')
            if normalized == self.normalize(candidate_text):
                return {'question': candidate_text, 'reason': 'exact_duplicate', 'similarity': 1.0}
            score = self.similarity(question, candidate_text)
            if score < self.threshold:
                continue
            if semantic_check:
                content_score = self.content_similarity(question, candidate_text)
                if content_score < self.threshold:
                    continue
            return {'question': candidate_text, 'reason': 'near_duplicate', 'similarity': score}
        return None
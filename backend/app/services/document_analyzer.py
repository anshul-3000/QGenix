from __future__ import annotations

import re
from collections import Counter
from typing import Any

TOPIC_KEYWORDS = (
    'machine learning', 'algorithms', 'data structures', 'database', 'network', 'statistics',
    'mathematics', 'software engineering', 'artificial intelligence', 'operating system', 'computer science',
    'finance', 'marketing', 'economics', 'systems', 'probability', 'turtle', 'pillow', 'inheritance',
    'polymorphism', 'multithreading', 'csv', 'socket', 'exception', 'graph representation learning',
)

HEADING_STOPWORDS = (
    'contents', 'introduction', 'abstract', 'preface', 'acknowledgement', 'appendix',
    'references', 'examination', 'semester', 'sessional', 'roll', 'signature',
    'invigilator', 'answer', 'question', 'duration', 'instructions', 'marks', 'credit', 'code',
)

BOILERPLATE_PATTERNS = (
    re.compile(r'^\s*Page\s+\d+:\s*$'),
    re.compile(
        r'^(Time|Max Marks|Min Marks|Total Marks|Duration|Roll No|Registration No|Note|Instructions)\s*[:\-]',
        flags=re.IGNORECASE,
    ),
    re.compile(
        r'\b(MINOR EXAMINATION|MAJOR EXAMINATION|END SEMESTER EXAMINATION|ODD SEMESTER|EVEN SEMESTER|'
        r'SEM\s+(?:I{1,3}|IV|V|1|2|3|4|5))\b',
        flags=re.IGNORECASE,
    ),
)

LABEL_PATTERN = re.compile(
    r'(?:subject|course|paper|module|discipline|assignment|programme|program|title)\s*[:\-]\s*([^\n]{3,80})',
    flags=re.IGNORECASE,
)

SPECIALIZATION_PATTERN = re.compile(
    r'(?:speciali[sz]ation|speciali[sz]ed\s+in|branch|stream|major|focus\s+area)\s*[:\-]\s*([^\n]{3,80})',
    flags=re.IGNORECASE,
)

AUTO_SOURCE_TIERS = {'label', 'heading', 'keyword', 'title', 'phrase'}


class DocumentAnalyzer:
    def analyze(
        self,
        documents: list[dict[str, Any]],
        subject: str | None = None,
        academic_level: str | None = None,
        specialization: str | None = None,
    ) -> dict[str, Any]:
        text_samples = []
        filenames: list[str] = []
        for document in documents:
            extracted = document.get('extracted_text', '')
            if extracted:
                text_samples.append(extracted)
            if document.get('filename'):
                filenames.append(str(document.get('filename')))

        combined = '\n\n'.join(text_samples)
        detection_text = self._clean_for_detection(combined)
        lower = detection_text.lower()

        topic_candidates = self._extract_topics(lower)
        detected_subject, subject_tier = self._detect_subject(detection_text, topic_candidates, filenames)
        detected_specialization = self._detect_specialization(
            detection_text, lower, topic_candidates, subject_tier
        )

        manual_subject = (subject or '').strip() or None
        manual_specialization = (specialization or '').strip() or None

        resolved_subject = manual_subject or detected_subject
        resolved_specialization = manual_specialization or detected_specialization
        question_count = self._count_question_candidates(detection_text)
        concepts = self._extract_labeled_items(detection_text, 'concept')
        definitions = self._extract_labeled_items(detection_text, 'definition')
        formulas = self._extract_labeled_items(detection_text, 'formula')
        applications = self._extract_labeled_items(detection_text, 'application')
        examples = self._extract_labeled_items(detection_text, 'example')
        existing_questions = self._extract_questions(detection_text)
        learning_objectives = self._learning_objectives(topic_candidates, applications, existing_questions)
        if not concepts:
            concepts = self._unique_items(
                subtopic
                for topic in topic_candidates
                for subtopic in self._subtopics_for(topic)
            )
        topics = [
            {
                'name': name,
                'subtopics': self._subtopics_for(name),
                'concepts': concepts[:4],
                'source_excerpt': self._source_excerpt(detection_text, name),
            }
            for name in topic_candidates[:8]
        ]
        warnings = []
        if not combined.strip():
            warnings.append('No readable text was extracted from the uploaded document.')

        if manual_subject:
            subject_source = 'manual'
        elif subject_tier in AUTO_SOURCE_TIERS:
            subject_source = 'auto_detected'
        elif subject_tier == 'filename':
            subject_source = 'filename'
        else:
            subject_source = 'none'

        return {
            'subject': resolved_subject,
            'subject_source': subject_source,
            'detected_subject': detected_subject,
            'specialization': resolved_specialization,
            'specialization_source': 'manual' if manual_specialization else ('auto_detected' if resolved_specialization else 'none'),
            'detected_specialization': detected_specialization,
            'academic_level': academic_level or 'mixed',
            'text': detection_text,
            'extracted_text': detection_text,
            'topics': topics,
            'topic_map': topics,
            'concepts': concepts,
            'definitions': definitions,
            'formulas': formulas,
            'applications': applications,
            'examples': examples,
            'existing_questions': existing_questions,
            'learning_objectives': learning_objectives,
            'question_statistics': {
                'total_questions': question_count,
            },
            'warnings': warnings,
        }

    def _clean_for_detection(self, text: str) -> str:
        if not text:
            return text
        kept: list[str] = []
        for line in text.splitlines():
            if any(pattern.search(line) for pattern in BOILERPLATE_PATTERNS):
                continue
            kept.append(line)
        return '\n'.join(kept)

    def _detect_subject(
        self, text: str, topic_candidates: list[str], filenames: list[str]
    ) -> tuple[str, str]:
        explicit = LABEL_PATTERN.search(text)
        if explicit:
            cleaned = re.sub(r'\s+', ' ', explicit.group(1)).strip(' .:-')
            if len(cleaned) == 80 and ' ' in cleaned:
                cleaned = cleaned[:cleaned.rfind(' ')].strip()
            if len(cleaned) >= 3 and self._plausible_label(cleaned):
                return (cleaned.title() if cleaned.isupper() or cleaned.islower() else cleaned), 'label'

        heading = self._detect_heading(text)
        if heading:
            return heading, 'heading'

        generic_doc_titles = {
            'table of contents', 'introduction', 'abstract', 'preface', 'acknowledgement',
            'assignment', 'assignments', 'homework', 'quiz', 'exam', 'examination', 'test',
            'question paper', 'question bank', 'questions', 'syllabus', 'tutorial', 'lab manual',
            'practical', 'lab', 'project',
        }

        for line in text.splitlines()[:8]:
            if line.rstrip().endswith(('.', '?', '!')):
                # Sentence, not a heading/title line.
                continue
            stripped = re.sub(r'\s+', ' ', line).strip(' #-*.')
            if re.match(r'^(?:q\d*|\d+)[\.\)]', stripped, re.IGNORECASE):
                continue
            if 3 <= len(stripped) <= 80 and len(stripped.split()) <= 8:
                lowered = stripped.lower()
                if lowered in generic_doc_titles or any(g in lowered for g in {'assignment', 'question bank', 'question paper'}):
                    continue
                return (stripped.title() if stripped.isupper() or stripped.islower() else stripped), 'title'

        if re.search(r'\bpython\b', text, re.IGNORECASE) and any(
            t in {'Turtle', 'Pillow', 'Multithreading', 'Inheritance', 'Polymorphism', 'Exception', 'Csv', 'Socket'}
            for t in topic_candidates
        ):
            return 'Python Programming', 'keyword'

        if topic_candidates != ['General Concepts']:
            return topic_candidates[0], 'keyword'

        phrases = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+){1,2})\b', text)
        stop = {'Table Of', 'Page Number', 'All Rights', 'Management', 'Research'}
        filtered = [p for p in phrases if p not in stop]
        if filtered:
            most_common = Counter(filtered).most_common(1)[0][0]
            return most_common, 'phrase'

        if filenames:
            stem = re.sub(r'\.(pdf|docx)$', '', filenames[0], flags=re.IGNORECASE)
            hint = re.sub(r'[_\-]+', ' ', stem).strip()
            if len(hint) >= 3:
                return (hint.title() if hint.isupper() or hint.islower() else hint), 'filename'
        return 'General University Subject', 'fallback'

    def _detect_heading(self, text: str) -> str | None:
        for line in text.splitlines():
            cleaned = re.sub(r'\s+', ' ', line).strip(' -#*:.')
            if not 10 <= len(cleaned) <= 70:
                continue
            letters = [char for char in cleaned if char.isalpha()]
            if len(letters) < 8 or not all(char.isupper() for char in letters):
                continue
            words = cleaned.split()
            if not 2 <= len(words) <= 8:
                continue
            lowered = cleaned.lower()
            if any(f'\b{word}\b' in lowered for word in HEADING_STOPWORDS):
                continue
            return cleaned.title() if cleaned.isupper() else cleaned
        return None

    def _plausible_label(self, value: str) -> bool:
        if not re.search(r'[A-Za-z]{3,}', value):
            return False
        if re.fullmatch(r'[A-Za-z]{0,4}[\s\-]?\d{2,4}[A-Za-z0-9\-/]*', value):
            return False
        return True

    def _detect_specialization(
        self, text: str, lower: str, topic_candidates: list[str], subject_tier: str
    ) -> str | None:
        explicit = SPECIALIZATION_PATTERN.search(text)
        if explicit:
            cleaned = re.sub(r'\s+', ' ', explicit.group(1)).strip(' .:-')
            if len(cleaned) >= 2 and self._plausible_label(cleaned):
                return cleaned.title() if cleaned.isupper() or cleaned.islower() else cleaned

        # Keyword-derived specialization is only trustworthy when the subject
        # itself came from keyword ranking (no explicit heading/label existed).
        if subject_tier != 'keyword':
            return None

        counts = {
            keyword: len(re.findall(r'\b' + re.escape(keyword) + r'\b', lower))
            for keyword in TOPIC_KEYWORDS
        }
        ranked = sorted(
            ((keyword.title(), count) for keyword, count in counts.items() if count),
            key=lambda item: (-item[1], item[0]),
        )
        if len(ranked) >= 2:
            top_count = ranked[0][1]
            candidate, candidate_count = ranked[1]
            if candidate_count >= max(2, 0.3 * top_count):
                return candidate
            return None
        if len(ranked) == 1:
            subtopics = self._subtopics_for(ranked[0][0])
            if subtopics and subtopics != ['Core concepts']:
                return subtopics[0]
        return None

    def _extract_topics(self, text: str) -> list[str]:
        scored: list[tuple[str, int]] = []
        for keyword in TOPIC_KEYWORDS:
            count = len(re.findall(r'\b' + re.escape(keyword) + r'\b', text))
            if count:
                scored.append((keyword.title(), count))
        if not scored:
            return ['General Concepts']
        # Most frequent topic first so subject = dominant topic,
        # specialization = second most dominant.
        scored.sort(key=lambda item: (-item[1], item[0]))
        return [name for name, _ in scored]

    def _subtopics_for(self, topic_name: str) -> list[str]:
        mapping = {
            'Machine Learning': ['Model training', 'Evaluation metrics', 'Feature engineering'],
            'Algorithms': ['Complexity analysis', 'Sorting', 'Optimization'],
            'Data Structures': ['Trees', 'Graphs', 'Hashing'],
            'Database': ['Normalization', 'Indexing', 'Transactions'],
            'Network': ['Network topology', 'Graph properties', 'Analysis'],
            'Graph Representation Learning': ['Node2Vec', 'DeepWalk', 'Autoencoders'],
            'Statistics': ['Hypothesis testing', 'Probability', 'Inference'],
            'Mathematics': ['Differential equations', 'Linear algebra', 'Optimization'],
            'Software Engineering': ['Requirements', 'Testing', 'Design patterns'],
            'Artificial Intelligence': ['Search', 'Knowledge representation', 'Planning'],
            'Operating System': ['Scheduling', 'Memory management', 'Concurrency'],
            'Computer Science': ['Programming', 'Algorithms', 'Systems'],
            'Finance': ['Valuation', 'Risk management', 'Portfolio analysis'],
            'Marketing': ['Segmentation', 'Brand strategy', 'Consumer analytics'],
            'Management': ['Strategy', 'Operations', 'Leadership'],
            'Economics': ['Demand', 'Supply', 'Policy'],
            'Research': ['Methodology', 'Analysis', 'Evidence'],
            'Systems': ['Architecture', 'Scalability', 'Control'],
            'Probability': ['Random variables', 'Distributions', 'Expectation'],
            'Exception': ['Exception handling', 'Error types', 'Recovery mechanisms'],
            'Multithreading': ['Thread creation', 'Concurrency', 'Synchronization'],
            'Turtle': ['Turtle commands', 'Graphical drawing', 'Color control'],
            'Csv': ['Data reading', 'Data writing', 'Missing values'],
            'Inheritance': ['Class hierarchy', 'Method overriding', 'Polymorphism'],
            'Pillow': ['Image opening', 'Image manipulation', 'Image saving'],
            'Polymorphism': ['Operator overloading', 'Method overriding', 'Interface'],
            'Socket': ['Connection setup', 'Data transmission', 'Connection closing'],
            'Turtle Graphics': ['Shape drawing', 'Color filling', 'Pattern creation'],
        }
        return mapping.get(topic_name, ['Core concepts'])

    def _count_question_candidates(self, text: str) -> int:
        matches = re.findall(
            r'\b(?:Q|Question|PQ|MCQ|Problem)\s*[:#.\-]?\s*\d+',
            text,
            flags=re.IGNORECASE,
        )
        return len(matches)

    def _extract_labeled_items(self, text: str, label: str) -> list[str]:
        pattern = rf'\b{label}\s*:\s*([^.!?\n]+(?:[.!?]|$))'
        return self._unique_items(re.findall(pattern, text, flags=re.IGNORECASE))

    def _extract_questions(self, text: str) -> list[str]:
        labelled = re.findall(r'\b(?:Q|Question|PQ|MCQ|Problem)\s*[:#-]?\s*\d*\s*([^\n?]+\?)', text, flags=re.IGNORECASE)
        if labelled:
            return self._unique_items(labelled)
        return self._unique_items(re.findall(r'([^.!?\n]{12,}\?)', text))

    def _learning_objectives(self, topics: list[str], applications: list[str], questions: list[str]) -> list[str]:
        objectives = [f'Explain core concepts in {topic}.' for topic in topics]
        if applications:
            objectives.append('Apply source concepts to a practical context.')
        if questions:
            objectives.append('Analyze and compare ideas represented in the source questions.')
        return self._unique_items(objectives)

    def _source_excerpt(self, text: str, topic: str) -> str | None:
        topic_lower = topic.lower()
        for sentence in re.split(r'(?<=[.!?])\s+', text):
            if topic_lower in sentence.lower():
                cleaned = re.sub(r'\s+', ' ', sentence).strip()
                if len(cleaned) >= 20:
                    return cleaned[:300]
        return None

    def _unique_items(self, items: list[str]) -> list[str]:
        unique: list[str] = []
        seen: set[str] = set()
        for item in items:
            normalized = re.sub(r'\s+', ' ', item).strip()
            key = normalized.casefold()
            if normalized and key not in seen:
                seen.add(key)
                unique.append(normalized)
        return unique

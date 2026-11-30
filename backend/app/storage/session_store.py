from __future__ import annotations

import copy
import shutil
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from threading import Lock
from typing import Any, Callable, Optional
from uuid import uuid4


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


@dataclass
class SessionRecord:
    session_id: str
    documents: list[dict[str, Any]] = field(default_factory=list)
    analysis: Optional[dict[str, Any]] = None
    questions: list[dict[str, Any]] = field(default_factory=list)
    generations: dict[str, dict[str, Any]] = field(default_factory=dict)
    created_at: datetime = field(default_factory=_utcnow)
    updated_at: datetime = field(default_factory=_utcnow)


class SessionStore:
    def __init__(self, ttl_hours: int = 6, sweep_interval_seconds: int = 60):
        self._sessions: dict[str, SessionRecord] = {}
        self._lock = Lock()
        self._ttl = timedelta(hours=ttl_hours)
        self._sweep_interval = timedelta(seconds=sweep_interval_seconds)
        self._last_sweep = _utcnow()
        self._on_expire: list[Callable[[str], None]] = []

    def on_expire(self, callback: Callable[[str], None]) -> None:
        """Register a callback invoked with session_id when a session is purged."""
        self._on_expire.append(callback)

    def create_session(self) -> str:
        session_id = str(uuid4())
        with self._lock:
            self._sessions[session_id] = SessionRecord(session_id=session_id)
        return session_id

    def get_session(self, session_id: str) -> Optional[SessionRecord]:
        with self._lock:
            self._maybe_sweep_locked()
            record = self._sessions.get(session_id)
            if record is None:
                return None
            if _utcnow() - record.updated_at > self._ttl:
                self._remove_locked(session_id)
                return None
            return copy.deepcopy(record)

    def sweep_expired(self) -> list[str]:
        """Remove every expired session; returns the removed ids."""
        with self._lock:
            self._last_sweep = _utcnow()
            now = _utcnow()
            expired = [
                session_id
                for session_id, record in self._sessions.items()
                if now - record.updated_at > self._ttl
            ]
            for session_id in expired:
                self._remove_locked(session_id)
            return expired

    def upsert_document(self, session_id: str, document: dict[str, Any]) -> None:
        with self._lock:
            record = self._sessions.setdefault(session_id, SessionRecord(session_id=session_id))
            record.documents.append(document)
            record.updated_at = _utcnow()

    def set_analysis(self, session_id: str, analysis: dict[str, Any]) -> None:
        with self._lock:
            record = self._sessions.setdefault(session_id, SessionRecord(session_id=session_id))
            record.analysis = analysis
            record.updated_at = _utcnow()

    def add_generation(self, session_id: str, generation_id: str, payload: dict[str, Any]) -> None:
        with self._lock:
            record = self._sessions.setdefault(session_id, SessionRecord(session_id=session_id))
            record.generations[generation_id] = payload
            record.updated_at = _utcnow()

    def replace_question(
        self, session_id: str, question_id: str, updates: dict[str, Any]
    ) -> Optional[dict[str, Any]]:
        with self._lock:
            record = self._sessions.get(session_id)
            if record is None:
                return None
            for index, question in enumerate(record.questions):
                if question.get('id') == question_id:
                    updated = {**question, **updates, 'id': question_id}
                    record.questions[index] = updated
                    record.updated_at = _utcnow()
                    return copy.deepcopy(updated)
            return None

    def delete_question(self, session_id: str, question_id: str) -> bool:
        with self._lock:
            record = self._sessions.get(session_id)
            if record is None:
                return False
            remaining = [q for q in record.questions if q.get('id') != question_id]
            if len(remaining) == len(record.questions):
                return False
            record.questions = remaining
            record.updated_at = _utcnow()
            return True

    def set_question_list(self, session_id: str, questions: list[dict[str, Any]]) -> None:
        with self._lock:
            record = self._sessions.setdefault(session_id, SessionRecord(session_id=session_id))
            record.questions = questions
            record.updated_at = _utcnow()

    def _maybe_sweep_locked(self) -> None:
        if _utcnow() - self._last_sweep >= self._sweep_interval:
            self._last_sweep = _utcnow()
            now = _utcnow()
            expired = [
                session_id
                for session_id, record in self._sessions.items()
                if now - record.updated_at > self._ttl
            ]
            for session_id in expired:
                self._remove_locked(session_id)

    def _remove_locked(self, session_id: str) -> None:
        self._sessions.pop(session_id, None)
        for callback in self._on_expire:
            try:
                callback(session_id)
            except Exception:
                pass


def _delete_session_files(session_id: str) -> None:
    try:
        from app.core.config import get_settings

        target = get_settings().temp_storage_dir / session_id
        if target.is_dir():
            shutil.rmtree(target, ignore_errors=True)
    except Exception:
        pass


session_store = SessionStore()
session_store.on_expire(_delete_session_files)

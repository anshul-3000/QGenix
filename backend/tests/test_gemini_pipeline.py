from __future__ import annotations

import pytest

from app.services.gemini_provider import GeminiProvider, GeminiUnavailable


def test_gemini_provider_requires_backend_api_key():
    provider = GeminiProvider(api_key="", model_name="gemini-test")
    with pytest.raises(GeminiUnavailable):
        provider.generate_json("{}")


def test_gemini_provider_parses_json_code_fence():
    provider = GeminiProvider(api_key="test-key", model_name="gemini-test")
    raw = '```json\n{"rejected_ids": [], "issues": []}\n```'
    parsed = provider._parse_json(raw)
    assert parsed == {"rejected_ids": [], "issues": []}

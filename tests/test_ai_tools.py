import io
import json

import pytest

from nexora.ai_tools import AIConfigurationError, AIRequestError, generate_response


def test_ai_requires_key_and_model(monkeypatch):
    monkeypatch.delenv("NEXORA_AI_API_KEY", raising=False)
    monkeypatch.delenv("NEXORA_AI_MODEL", raising=False)
    with pytest.raises(AIConfigurationError):
        generate_response("سلام")


def test_ai_uses_responses_api_without_leaking_secret(monkeypatch):
    captured = {}
    class Response(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *_args): self.close()

    def fake_urlopen(request, timeout):
        captured["url"] = request.full_url
        captured["headers"] = dict(request.header_items())
        captured["payload"] = json.loads(request.data.decode("utf-8"))
        captured["timeout"] = timeout
        return Response(json.dumps({"output_text": "سلام، پاسخ آماده است."}).encode("utf-8"))

    monkeypatch.setenv("NEXORA_AI_API_KEY", "test-secret")
    monkeypatch.setenv("NEXORA_AI_MODEL", "test-model")
    monkeypatch.setattr("nexora.ai_tools.urlopen", fake_urlopen)
    assert generate_response("سلام", "پاسخ فارسی") == "سلام، پاسخ آماده است."
    assert captured["url"] == "https://api.openai.com/v1/responses"
    assert captured["payload"]["input"] == "سلام"
    assert captured["payload"]["instructions"] == "پاسخ فارسی"
    assert captured["timeout"] == 45


def test_ai_rejects_non_https_and_oversized_prompt(monkeypatch):
    monkeypatch.setenv("NEXORA_AI_API_KEY", "x")
    monkeypatch.setenv("NEXORA_AI_MODEL", "test")
    monkeypatch.setenv("NEXORA_AI_BASE_URL", "http://localhost/v1")
    with pytest.raises(AIConfigurationError):
        generate_response("سلام")
    with pytest.raises(ValueError):
        generate_response("x" * 8001)


def test_ai_empty_response_is_reported(monkeypatch):
    class Response(io.BytesIO):
        def __enter__(self): return self
        def __exit__(self, *_args): self.close()
    monkeypatch.setenv("NEXORA_AI_API_KEY", "test-secret")
    monkeypatch.setenv("NEXORA_AI_MODEL", "test-model")
    monkeypatch.setattr("nexora.ai_tools.urlopen", lambda *_a, **_k: Response(b'{"output":[]}'))
    with pytest.raises(AIRequestError):
        generate_response("سلام")

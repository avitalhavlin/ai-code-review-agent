import pytest


ai_service = pytest.importorskip("src.services.ai_service")
AIService = ai_service.AIService


def test_initialize_client_wraps_configuration_error(monkeypatch):
    service = object.__new__(AIService)

    def missing_key():
        raise ValueError("key missing")

    monkeypatch.setattr(service, "_get_api_key_manually", missing_key)

    with pytest.raises(RuntimeError, match="Failed to initialize Gemini Client: key missing"):
        service._initialize_client()


def test_analyze_code_returns_error_string_when_provider_fails():
    class FailingModels:
        def generate_content(self, **kwargs):
            raise TimeoutError("provider timeout")

    class FailingClient:
        models = FailingModels()

    service = object.__new__(AIService)
    service.client = FailingClient()

    assert service.analyze_code("print('hello')") == "Error during AI analysis: provider timeout"

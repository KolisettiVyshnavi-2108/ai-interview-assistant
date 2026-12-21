
import json
from types import SimpleNamespace

import pytest

from src.communication_analyzer.analyzer import analyze_communication


EXPECTED_DIMENSIONS = [
    "grammar_and_sentence_formation",
    "fluency",
    "vocabulary",
    "clarity_of_explanation",
    "answer_structure",
    "professional_communication",
]


def create_mock_response():
    evaluation = {
        dimension: {
            "score": 8,
            "feedback": "The answer demonstrates good communication.",
            "suggestion": "Provide more specific examples.",
        }
        for dimension in EXPECTED_DIMENSIONS
    }

    return SimpleNamespace(
        message=SimpleNamespace(
            content=[
                SimpleNamespace(text=json.dumps(evaluation))
            ]
        )
    )


def test_analyze_communication_with_valid_answer(monkeypatch):
    class FakeCohereClient:
        def __init__(self, api_key):
            self.api_key = api_key

        def chat(self, **kwargs):
            return create_mock_response()

    monkeypatch.setattr(
        "src.communication_analyzer.analyzer.cohere.ClientV2",
        FakeCohereClient,
    )

    monkeypatch.setenv("COHERE_API_KEY", "test-api-key")

    answer = (
        "I developed a machine learning project using Python. "
        "I collected data, trained the model, and evaluated its performance."
    )

    result = analyze_communication(answer)

    assert isinstance(result, dict)
    assert list(result.keys()) == EXPECTED_DIMENSIONS

    for dimension in EXPECTED_DIMENSIONS:
        assert 1 <= result[dimension]["score"] <= 10
        assert isinstance(result[dimension]["feedback"], str)
        assert isinstance(result[dimension]["suggestion"], str)


def test_empty_answer_raises_error():
    with pytest.raises(ValueError, match="answer"):
        analyze_communication("")


def test_whitespace_answer_raises_error():
    with pytest.raises(ValueError, match="answer"):
        analyze_communication("   ")


def test_invalid_model_response_raises_error(monkeypatch):
    class FakeCohereClient:
        def __init__(self, api_key):
            self.api_key = api_key

        def chat(self, **kwargs):
            return SimpleNamespace(
                message=SimpleNamespace(
                    content=[
                        SimpleNamespace(text='{"invalid": "response"}')
                    ]
                )
            )

    monkeypatch.setattr(
        "src.communication_analyzer.analyzer.cohere.ClientV2",
        FakeCohereClient,
    )

    monkeypatch.setenv("COHERE_API_KEY", "test-api-key")

    with pytest.raises(RuntimeError, match="invalid"):
        analyze_communication("I developed a Python application.")


def test_answer_must_be_string():
    with pytest.raises(ValueError, match="answer"):
        analyze_communication(None)

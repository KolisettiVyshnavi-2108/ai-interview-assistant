
import json
from types import SimpleNamespace

import pytest

from src.answer_evaluator.evaluator import evaluate_answer


EXPECTED_DIMENSIONS = [
    "technical_correctness",
    "relevance",
    "completeness",
    "explanation_quality",
]


def create_mock_response():
    evaluation = {
        dimension: {
            "score": 8,
            "feedback": "The answer demonstrates good understanding.",
            "suggestion": "Include more specific technical details.",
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


def test_evaluate_answer_with_valid_input(monkeypatch):
    class FakeCohereClient:
        def __init__(self, api_key):
            self.api_key = api_key

        def chat(self, **kwargs):
            return create_mock_response()

    monkeypatch.setattr(
        "src.answer_evaluator.evaluator.cohere.ClientV2",
        FakeCohereClient,
    )
    monkeypatch.setenv("COHERE_API_KEY", "test-api-key")

    result = evaluate_answer(
        question="What is machine learning?",
        answer="Machine learning enables systems to learn patterns from data.",
    )

    assert isinstance(result, dict)
    assert list(result.keys()) == EXPECTED_DIMENSIONS

    for dimension in EXPECTED_DIMENSIONS:
        assert 1 <= result[dimension]["score"] <= 10
        assert isinstance(result[dimension]["feedback"], str)
        assert isinstance(result[dimension]["suggestion"], str)


def test_empty_question_raises_error():
    with pytest.raises(ValueError, match="question"):
        evaluate_answer(
            question="",
            answer="Machine learning enables systems to learn from data.",
        )


def test_empty_answer_raises_error():
    with pytest.raises(ValueError, match="answer"):
        evaluate_answer(
            question="What is machine learning?",
            answer="",
        )


def test_whitespace_question_raises_error():
    with pytest.raises(ValueError, match="question"):
        evaluate_answer(
            question="   ",
            answer="Machine learning enables systems to learn from data.",
        )


def test_whitespace_answer_raises_error():
    with pytest.raises(ValueError, match="answer"):
        evaluate_answer(
            question="What is machine learning?",
            answer="   ",
        )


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
        "src.answer_evaluator.evaluator.cohere.ClientV2",
        FakeCohereClient,
    )
    monkeypatch.setenv("COHERE_API_KEY", "test-api-key")

    with pytest.raises(RuntimeError, match="invalid"):
        evaluate_answer(
            question="What is machine learning?",
            answer="Machine learning enables systems to learn from data.",
        )


def test_question_must_be_string():
    with pytest.raises(ValueError, match="question"):
        evaluate_answer(
            question=None,
            answer="Machine learning enables systems to learn from data.",
        )


def test_answer_must_be_string():
    with pytest.raises(ValueError, match="answer"):
        evaluate_answer(
            question="What is machine learning?",
            answer=None,
        )

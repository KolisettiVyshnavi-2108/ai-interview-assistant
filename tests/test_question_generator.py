
import json
from types import SimpleNamespace

import pytest

from src.question_generator.generator import generate_interview_questions


def test_generate_questions_with_valid_inputs(monkeypatch):
    expected_questions = [
        "Explain your experience with Python.",
        "How does FastAPI work?",
        "What is machine learning?",
        "Explain SQL joins.",
        "Describe a project you developed.",
    ]

    class FakeCohereClient:
        def __init__(self, api_key):
            self.api_key = api_key

        def chat(self, **kwargs):
            return SimpleNamespace(
                message=SimpleNamespace(
                    content=[
                        SimpleNamespace(text=json.dumps(expected_questions))
                    ]
                )
            )

    monkeypatch.setattr(
        "src.question_generator.generator.cohere.ClientV2",
        FakeCohereClient,
    )

    monkeypatch.setenv("COHERE_API_KEY", "test-api-key")

    questions = generate_interview_questions(
        resume_text="Python developer with FastAPI, SQL, and ML experience.",
        job_description="Python developer with FastAPI knowledge.",
        num_questions=5,
    )

    assert isinstance(questions, list)
    assert len(questions) == 5
    assert all(isinstance(question, str) for question in questions)
    assert questions == expected_questions


def test_empty_resume_raises_error():
    with pytest.raises(ValueError, match="resume"):
        generate_interview_questions(
            resume_text="",
            job_description="Python developer required",
            num_questions=5,
        )


def test_empty_job_description_raises_error():
    with pytest.raises(ValueError, match="job description"):
        generate_interview_questions(
            resume_text="Python developer with SQL experience",
            job_description="",
            num_questions=5,
        )


def test_invalid_question_count_raises_error():
    with pytest.raises(ValueError, match="num_questions"):
        generate_interview_questions(
            resume_text="Python developer",
            job_description="Python developer required",
            num_questions=0,
        )


def test_whitespace_inputs_raise_error():
    with pytest.raises(ValueError):
        generate_interview_questions(
            resume_text="   ",
            job_description="Python developer required",
            num_questions=5,
        )

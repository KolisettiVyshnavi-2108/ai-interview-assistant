from unittest.mock import patch

from fastapi.testclient import TestClient

from app.backend.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "message": "Welcome to AI Interview Assistant API",
        "status": "running",
    }


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@patch("app.backend.main.extract_resume_text")
def test_resume_upload_success(mock_extract):
    mock_extract.return_value = "Python developer with AI experience."

    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "resume.pdf",
                b"%PDF-1.7\nsample PDF content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["extracted_text"] == ("Python developer with AI experience.")
    assert response.json()["character_count"] == 36


def test_resume_upload_invalid_extension():
    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "resume.txt",
                b"sample text",
                "text/plain",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Only PDF resume files are supported.")


def test_resume_upload_empty_file():
    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "resume.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Uploaded resume file is empty.")


def test_resume_upload_invalid_pdf_signature():
    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "resume.pdf",
                b"This is not a PDF file",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400
    assert response.json()["detail"] == ("Uploaded file is not a valid PDF.")


def test_resume_upload_file_too_large():
    large_content = b"%PDF-1.7\n" + b"A" * (10 * 1024 * 1024)

    response = client.post(
        "/api/resume/upload",
        files={
            "file": (
                "resume.pdf",
                large_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413
    assert response.json()["detail"] == ("Resume file size must not exceed 10 MB.")


@patch("app.backend.main.generate_interview_questions")
def test_generate_questions_success(mock_generate):
    mock_generate.return_value = [
        "Explain Python.",
        "What is machine learning?",
    ]

    response = client.post(
        "/api/questions/generate",
        json={
            "resume_text": "Python developer",
            "job_description": "AI Engineer",
            "num_questions": 2,
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["total_questions"] == 2
    assert len(response.json()["questions"]) == 2


def test_generate_questions_invalid_count():
    response = client.post(
        "/api/questions/generate",
        json={
            "resume_text": "Python developer",
            "job_description": "AI Engineer",
            "num_questions": 25,
        },
    )

    assert response.status_code == 422


@patch("app.backend.main.evaluate_answer")
def test_evaluate_answer_success(mock_evaluate):
    mock_evaluate.return_value = {
        "technical_correctness": {
            "score": 9,
            "feedback": "Correct answer.",
            "suggestion": "Add an example.",
        }
    }

    response = client.post(
        "/api/answers/evaluate",
        json={
            "question": "What is Python?",
            "answer": "Python is a programming language.",
        },
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["evaluation"]["technical_correctness"]["score"] == 9


@patch("app.backend.main.analyze_communication")
def test_communication_analysis_success(mock_analyze):
    mock_analyze.return_value = {
        "fluency": {
            "score": 8,
            "feedback": "Good flow.",
            "suggestion": "Practice more.",
        }
    }

    response = client.post(
        "/api/communication/analyze",
        json={"answer": "I am interested in AI engineering."},
    )

    assert response.status_code == 200
    assert response.json()["status"] == "success"
    assert response.json()["analysis"]["fluency"]["score"] == 8

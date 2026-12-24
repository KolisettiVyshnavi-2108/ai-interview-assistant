from pathlib import Path
import tempfile

from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from src.resume_parser.parser import extract_resume_text
from src.question_generator.generator import generate_interview_questions
from src.answer_evaluator.evaluator import evaluate_answer
from src.communication_analyzer.analyzer import analyze_communication

app = FastAPI(
    title="AI Interview Assistant API",
    description=(
        "Backend API for AI-powered interview preparation, "
        "question generation, answer evaluation, and communication analysis."
    ),
    version="1.0.0",
)
MAX_UPLOAD_SIZE = 10 * 1024 * 1024  # 10 MB


class QuestionGenerationRequest(BaseModel):
    resume_text: str
    job_description: str
    num_questions: int = Field(default=5, ge=1, le=20)


class AnswerEvaluationRequest(BaseModel):
    question: str
    answer: str


class CommunicationAnalysisRequest(BaseModel):
    answer: str


@app.get("/")
def root():
    return {
        "message": "Welcome to AI Interview Assistant API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "AI Interview Assistant API",
    }


@app.post("/api/resume/upload")
async def upload_resume(file: UploadFile = File(...)):
    if not file.filename or Path(file.filename).suffix.lower() != ".pdf":
        raise HTTPException(
            status_code=400,
            detail="Only PDF resume files are supported.",
        )

    try:
        file_content = await file.read(MAX_UPLOAD_SIZE + 1)

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded resume file is empty.",
            )

        if len(file_content) > MAX_UPLOAD_SIZE:
            raise HTTPException(
                status_code=413,
                detail="Resume file size must not exceed 10 MB.",
            )

        if not file_content.startswith(b"%PDF-"):
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is not a valid PDF.",
            )

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf_path = Path(temp_dir) / "resume.pdf"
            pdf_path.write_bytes(file_content)

            resume_text = extract_resume_text(pdf_path)

        return {
            "filename": file.filename,
            "status": "success",
            "message": "Resume uploaded and parsed successfully.",
            "extracted_text": resume_text,
            "character_count": len(resume_text),
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    finally:
        await file.close()


@app.post("/api/questions/generate")
def generate_questions(request: QuestionGenerationRequest):
    try:
        questions = generate_interview_questions(
            resume_text=request.resume_text,
            job_description=request.job_description,
            num_questions=request.num_questions,
        )

        return {
            "status": "success",
            "total_questions": len(questions),
            "questions": questions,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


@app.post("/api/answers/evaluate")
def evaluate_interview_answer(request: AnswerEvaluationRequest):
    try:
        evaluation = evaluate_answer(
            question=request.question,
            answer=request.answer,
        )

        return {
            "status": "success",
            "evaluation": evaluation,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error


@app.post("/api/communication/analyze")
def analyze_interview_communication(
    request: CommunicationAnalysisRequest,
):
    try:
        analysis = analyze_communication(
            answer=request.answer,
        )

        return {
            "status": "success",
            "analysis": analysis,
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error),
        ) from error

    except RuntimeError as error:
        raise HTTPException(
            status_code=502,
            detail=str(error),
        ) from error

# AI Interview Assistant

An AI-powered interview preparation platform that helps candidates prepare for technical interviews using resume analysis, AI-generated questions, answer evaluation, and communication feedback.

## Features

### 1. Resume Parser
- Upload resumes in PDF format.
- Extract text using PyMuPDF.
- Validate file type, PDF signature, and file size.
- Reject empty or invalid PDF files.

### 2. AI Question Generator
- Generate interview questions based on extracted resume content.
- Use Cohere's `command-a-03-2025` model.
- Parse structured JSON responses.

### 3. Answer Evaluator
Evaluate candidate answers across four dimensions:
- Technical correctness
- Relevance
- Completeness
- Explanation quality

### 4. Communication Analyzer
Analyze written answers across six dimensions:
- Grammar and sentence formation
- Fluency
- Vocabulary
- Clarity of explanation
- Answer structure
- Professional communication

### 5. Streamlit Frontend
- Resume upload interface
- Interview question generation
- Answer evaluation
- Communication analysis
- Backend health check

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core programming language |
| Streamlit | Frontend interface |
| FastAPI | Backend API |
| Cohere | AI-powered question generation and evaluation |
| PyMuPDF | PDF text extraction |
| Pandas | Data handling |
| Requests | Frontend-to-backend HTTP communication |
| Pytest | Automated testing |
| Black | Code formatting |
| Flake8 | Code quality |
| GitHub Actions | Continuous integration |

## Application Workflow

1. Upload a candidate's resume in PDF format.
2. Extract resume text using the resume parser.
3. Generate interview questions using Cohere.
4. Submit an answer for evaluation.
5. Analyze written communication quality.
6. Display structured feedback through the Streamlit interface.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message |
| GET | `/health` | Backend health check |
| POST | `/api/resume/upload` | Upload and parse a resume |
| POST | `/api/questions/generate` | Generate interview questions |
| POST | `/api/answers/evaluate` | Evaluate a candidate's answer |
| POST | `/api/communication/analyze` | Analyze written communication |

Interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

## Repository Structure

```text
ai-interview-assistant/
│
├── app/
│   ├── backend/
│   │   └── main.py
│   └── frontend/
│       └── app.py
│
├── src/
│   ├── resume_parser/
│   ├── question_generator/
│   ├── answer_evaluator/
│   └── communication_analyzer/
│
├── config/
├── data/
├── docs/
├── models/
├── tests/
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Prerequisites

- Python 3.13
- Git
- pip
- Cohere API key

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/KolisettiVyshnavi-2108/ai-interview-assistant.git
```

### 2. Navigate to the project directory

```bash
cd ai-interview-assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the virtual environment

For Git Bash on Windows:

```bash
source venv/Scripts/activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## Environment Configuration

Create a `.env` file in the project root and configure your Cohere API key.

```env
COHERE_API_KEY=your_cohere_api_key_here
```

The frontend also supports an optional backend URL:

```env
API_BASE_URL=http://127.0.0.1:8000
```

**Security:** Never commit your actual `.env` file or expose API keys in GitHub.

## Running the Application

The application uses separate backend and frontend processes.

### 1. Start the FastAPI backend

Open the first terminal and run:

```bash
uvicorn app.backend.main:app --reload
```

Backend URL:

`http://127.0.0.1:8000`

### 2. Start the Streamlit frontend

Open a second terminal, activate the virtual environment, and run:

```bash
streamlit run app/frontend/app.py
```

The frontend will open at:

`http://localhost:8501`

Keep both processes running while using the application.

## Running Tests

Run the complete test suite:

```bash
pytest -q
```

**Latest verified result:** 36 tests passed.

## Code Quality Checks

### Black

```bash
black --check app src config tests
```

### Flake8

```bash
flake8 app src config tests
```

### Python Compilation

```bash
python -m compileall app src config tests
```

## Continuous Integration

GitHub Actions runs automated checks when code is pushed or pull requests are created against the `main` branch.

The CI workflow includes:

- Python environment setup
- Dependency installation
- Python compilation checks
- Pytest test execution
- Black formatting validation
- Flake8 linting

## Current Limitations

- Resume parsing currently supports PDF files.
- Scanned PDFs without selectable text are not supported because OCR is not implemented.
- Communication analysis evaluates written text, not actual speech, pronunciation, pauses, or voice tone.
- A live deployment has not yet been configured.

## Future Enhancements

- Job description-based interview question generation.
- OCR support for scanned resumes.
- Speech-based communication analysis.
- Interview history and progress tracking.
- Deployment and production monitoring.

## Author

**Vaishnavi Kolisetti**

AI & Data Science Undergraduate | Aspiring AI Engineer

GitHub: [KolisettiVyshnavi-2108](https://github.com/KolisettiVyshnavi-2108)
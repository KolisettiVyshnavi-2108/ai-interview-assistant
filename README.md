# AI Interview Assistant

An AI-powered interview preparation platform designed to help candidates prepare for job interviews using their resume and a job description.

## Project Overview

AI Interview Assistant aims to analyze a candidate's resume and job description, generate relevant interview questions, evaluate submitted answers, and provide actionable feedback to improve interview performance.

The project is currently under development.

## Planned Features

- Resume and job description input
- AI-generated interview questions
- Candidate answer evaluation
- Personalized feedback and ratings
- Suggestions to improve interview answers

## Communication Evaluation

The assistant is designed to evaluate communication quality across six dimensions:

- Grammar and sentence formation
- Fluency
- Vocabulary
- Clarity of explanation
- Answer structure
- Professional communication

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Planned frontend framework |
| FastAPI | Planned backend framework |
| Cohere | AI integration |
| PyMuPDF | PDF processing |
| Pandas | Data handling |
| Pytest | Testing |
| Black | Code formatting |
| Flake8 | Code quality checks |

## Project Workflow

The planned application workflow is:

1. Provide a resume and job description.
2. Generate relevant interview questions.
3. Submit answers to the generated questions.
4. Evaluate answers and communication quality.
5. Receive feedback, ratings, and improvement suggestions.

## Repository Structure

```text
ai-interview-assistant/
│
├── app/
│   ├── backend/
│   └── frontend/
│
├── src/
│   ├── resume_parser/
│   ├── question_generator/
│   ├── answer_evaluator/
│   └── communication_analyzer/
│
├── config/
├── data/
├── models/
├── tests/
│   └── test_project_structure.py
│
├── .github/
│   └── workflows/
│       └── python-ci.yml
│
├── .dvc/
├── .env.example
├── .gitignore
├── .gitattributes
├── .dvcignore
├── requirements.txt
└── README.md
```

## Prerequisites

- Python 3.13
- Git
- pip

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

1. Create a `.env` file in the project root directory.
2. Copy the variables from `.env.example`.
3. Add your own API keys.

Example:

```env
COHERE_API_KEY=your_cohere_api_key_here
OPENAI_API_KEY=your_openai_api_key_here
```

**Security:** Never commit your actual `.env` file or expose API keys in GitHub.

## Running Tests

Run the test suite using:

```bash
python -m pytest -v
```

The current test suite includes project structure validation.

## Code Quality Checks

Check Python formatting:

```bash
black --check app src config tests
```

Run linting:

```bash
flake8 app src config tests
```

## Continuous Integration

GitHub Actions is configured to run automated checks when code is pushed or pull requests are created against the `main` branch.

The workflow includes:

- Python environment setup
- Dependency installation
- Python syntax validation
- Automated tests using Pytest
- Code formatting checks using Black
- Linting using Flake8

## Data and Model Versioning

DVC (Data Version Control) is initialized in this repository for tracking dataset and
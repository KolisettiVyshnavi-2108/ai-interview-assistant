
import json
import os
import re

import cohere
from dotenv import load_dotenv


load_dotenv()

MODEL_NAME = "command-a-03-2025"
MAX_QUESTIONS = 20


def generate_interview_questions(
    resume_text: str,
    job_description: str,
    num_questions: int = 5,
) -> list[str]:
    """
    Generate interview questions using resume information
    and a job description through the Cohere API.
    """

    # Validate resume input
    if not isinstance(resume_text, str) or not resume_text.strip():
        raise ValueError("A valid resume is required.")

    # Validate job description
    if (
        not isinstance(job_description, str)
        or not job_description.strip()
    ):
        raise ValueError("A valid job description is required.")

    # Validate number of questions
    if (
        not isinstance(num_questions, int)
        or isinstance(num_questions, bool)
        or not 1 <= num_questions <= MAX_QUESTIONS
    ):
        raise ValueError(
            f"num_questions must be an integer between 1 and {MAX_QUESTIONS}."
        )

    # Load Cohere API key
    api_key = os.getenv("COHERE_API_KEY")

    if not api_key:
        raise RuntimeError("COHERE_API_KEY is not configured.")

    # Initialize Cohere client
    client = cohere.ClientV2(api_key=api_key)

    # Prepare AI prompt
    prompt = f"""
You are an experienced technical interviewer.

Generate exactly {num_questions} relevant interview questions
using the candidate's resume and the job description.

Include a balanced mix of:
- Technical questions based on the required skills.
- Questions about projects and experience mentioned in the resume.
- Questions that assess the candidate's suitability for the role.

Do not invent experience or skills that are not present in the resume.

Return ONLY a valid JSON array of strings.
Do not include explanations.

RESUME:
{resume_text}

JOB DESCRIPTION:
{job_description}
"""

    try:
        # Send prompt to Cohere
        response = client.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.3,
        )

        # Extract text from Cohere response
        content = "".join(
            part.text
            for part in response.message.content
            if getattr(part, "text", None)
        ).strip()

        # Remove opening Markdown code fence
        content = re.sub(
            r"^```(?:json)?\s*",
            "",
            content,
            flags=re.IGNORECASE,
        )

        # Remove closing Markdown code fence
        content = re.sub(
            r"\s*```$",
            "",
            content,
        ).strip()

        # Convert JSON response into Python list
        questions = json.loads(content)

        # Validate AI-generated response
        if not isinstance(questions, list):
            raise ValueError("The model response must be a JSON list.")

        if len(questions) != num_questions:
            raise ValueError(
                f"Expected {num_questions} questions, "
                f"but received {len(questions)}."
            )

        if not all(
            isinstance(question, str) and question.strip()
            for question in questions
        ):
            raise ValueError(
                "The model returned empty or invalid questions."
            )

        return [question.strip() for question in questions]

    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            "Cohere returned an invalid interview question response."
        ) from error

    except Exception as error:
        raise RuntimeError(
            "Unable to generate interview questions using Cohere."
        ) from error

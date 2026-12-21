
import json
import os
import re

import cohere
from dotenv import load_dotenv


load_dotenv()

MODEL_NAME = "command-a-03-2025"

EXPECTED_DIMENSIONS = [
    "technical_correctness",
    "relevance",
    "completeness",
    "explanation_quality",
]


def evaluate_answer(question: str, answer: str) -> dict:
    """
    Evaluate an interview answer across four dimensions.

    Each dimension contains:
        score: Integer between 1 and 10.
        feedback: Evaluation of the candidate's answer.
        suggestion: Actionable improvement advice.
    """

    if not isinstance(question, str) or not question.strip():
        raise ValueError("A valid interview question is required.")

    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("A valid interview answer is required.")

    api_key = os.getenv("COHERE_API_KEY")

    if not api_key:
        raise RuntimeError("COHERE_API_KEY is not configured.")

    prompt = f"""
You are an expert technical interview evaluator.

Evaluate the candidate's answer based on the interview question.

Use ONLY these four evaluation dimensions:

1. technical_correctness
   Evaluate whether the technical information is accurate.

2. relevance
   Evaluate whether the answer directly addresses the question.

3. completeness
   Evaluate whether the answer covers the important concepts.

4. explanation_quality
   Evaluate whether the technical explanation is understandable
   and sufficiently detailed.

Rules:
- Evaluate the answer in the context of the given question.
- Do not invent candidate skills or experience.
- Do not reward irrelevant information.
- Do not evaluate grammar or professional communication.
- Do not add extra dimensions.
- Scores must be integers from 1 to 10.
- Feedback and suggestions must be non-empty strings.
- If the answer is incorrect or incomplete, explain why.

Return ONLY a valid JSON object in this format:

{{
    "technical_correctness": {{
        "score": 8,
        "feedback": "The technical explanation is accurate.",
        "suggestion": "Include a practical technical example."
    }},
    "relevance": {{
        "score": 8,
        "feedback": "The answer addresses the question.",
        "suggestion": "Keep the explanation focused on the question."
    }},
    "completeness": {{
        "score": 7,
        "feedback": "Some important details are missing.",
        "suggestion": "Explain the key concepts in more detail."
    }},
    "explanation_quality": {{
        "score": 8,
        "feedback": "The explanation is understandable.",
        "suggestion": "Organize the explanation into clear steps."
    }}
}}

INTERVIEW QUESTION:
{question}

CANDIDATE ANSWER:
{answer}
"""

    try:
        client = cohere.ClientV2(api_key=api_key)

        response = client.chat(
            model=MODEL_NAME,
            messages=[
                {
                    "role": "user",
                    "content": prompt,
                }
            ],
            temperature=0.2,
        )

        content = "".join(
            part.text
            for part in response.message.content
            if getattr(part, "text", None)
        ).strip()

        content = re.sub(
            r"^```(?:json)?\s*",
            "",
            content,
            flags=re.IGNORECASE,
        )

        content = re.sub(
            r"\s*```$",
            "",
            content,
        ).strip()

        evaluation = json.loads(content)

        if (
            not isinstance(evaluation, dict)
            or set(evaluation.keys()) != set(EXPECTED_DIMENSIONS)
        ):
            raise ValueError("The model returned invalid evaluation dimensions.")

        for dimension in EXPECTED_DIMENSIONS:
            result = evaluation[dimension]

            if not isinstance(result, dict):
                raise ValueError(f"Invalid result for {dimension}.")

            if set(result.keys()) != {"score", "feedback", "suggestion"}:
                raise ValueError(f"Invalid fields for {dimension}.")

            score = result["score"]

            if (
                not isinstance(score, int)
                or isinstance(score, bool)
                or not 1 <= score <= 10
            ):
                raise ValueError(f"Invalid score for {dimension}.")

            if (
                not isinstance(result["feedback"], str)
                or not result["feedback"].strip()
            ):
                raise ValueError(f"Invalid feedback for {dimension}.")

            if (
                not isinstance(result["suggestion"], str)
                or not result["suggestion"].strip()
            ):
                raise ValueError(f"Invalid suggestion for {dimension}.")

            result["feedback"] = result["feedback"].strip()
            result["suggestion"] = result["suggestion"].strip()

        return evaluation

    except (json.JSONDecodeError, ValueError) as error:
        raise RuntimeError(
            "Cohere returned an invalid answer evaluation response."
        ) from error

    except Exception as error:
        raise RuntimeError(
            "Unable to evaluate the interview answer using Cohere."
        ) from error

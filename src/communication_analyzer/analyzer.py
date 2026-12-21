
import json
import os
import re

import cohere
from dotenv import load_dotenv


load_dotenv()

MODEL_NAME = "command-a-03-2025"

EXPECTED_DIMENSIONS = [
    "grammar_and_sentence_formation",
    "fluency",
    "vocabulary",
    "clarity_of_explanation",
    "answer_structure",
    "professional_communication",
]


def analyze_communication(answer: str) -> dict:
    """
    Evaluate an interview answer across six communication dimensions.

    Each dimension contains:
        score: Integer between 1 and 10.
        feedback: Evaluation of the candidate's answer.
        suggestion: Actionable improvement advice.
    """

    # Validate answer
    if not isinstance(answer, str) or not answer.strip():
        raise ValueError("A valid interview answer is required.")

    # Load API key
    api_key = os.getenv("COHERE_API_KEY")

    if not api_key:
        raise RuntimeError("COHERE_API_KEY is not configured.")

    # Initialize Cohere client
    client = cohere.ClientV2(api_key=api_key)

    prompt = f"""
You are an expert interview communication evaluator.

Evaluate the candidate's interview answer using ONLY these
six communication dimensions:

1. grammar_and_sentence_formation
2. fluency
3. vocabulary
4. clarity_of_explanation
5. answer_structure
6. professional_communication

For each dimension provide:
- score: Integer from 1 to 10.
- feedback: Specific observations about the answer.
- suggestion: Practical improvement advice.

Evaluation rules:
- Evaluate only the provided answer.
- Do not invent information about the candidate.
- Do not evaluate technical correctness or resume quality.
- Do not add any extra dimensions.
- Scores must be integers between 1 and 10.
- Feedback and suggestions must be non-empty strings.

Return ONLY a valid JSON object in this format:

{{
    "grammar_and_sentence_formation": {{
        "score": 8,
        "feedback": "Clear sentence formation.",
        "suggestion": "Use more varied sentence structures."
    }},
    "fluency": {{
        "score": 8,
        "feedback": "The ideas flow logically.",
        "suggestion": "Use smoother transitions."
    }},
    "vocabulary": {{
        "score": 8,
        "feedback": "Appropriate vocabulary.",
        "suggestion": "Use more precise technical terminology."
    }},
    "clarity_of_explanation": {{
        "score": 8,
        "feedback": "The explanation is understandable.",
        "suggestion": "Add specific examples."
    }},
    "answer_structure": {{
        "score": 8,
        "feedback": "The answer has a logical structure.",
        "suggestion": "Organize the answer into clear steps."
    }},
    "professional_communication": {{
        "score": 8,
        "feedback": "The tone is professional.",
        "suggestion": "Maintain concise professional language."
    }}
}}

CANDIDATE ANSWER:
{answer}
"""

    try:
        # Send answer for AI evaluation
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

        # Extract response text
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

        # Parse JSON response
        evaluation = json.loads(content)

        # Validate dimensions
        if (
            not isinstance(evaluation, dict)
            or set(evaluation.keys()) != set(EXPECTED_DIMENSIONS)
        ):
            raise ValueError("The model returned invalid evaluation dimensions.")

        # Validate every dimension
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
            "Cohere returned an invalid communication evaluation response."
        ) from error

    except Exception as error:
        raise RuntimeError(
            "Unable to analyze communication using Cohere."
        ) from error

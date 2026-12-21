
from pathlib import Path

import pymupdf


def extract_resume_text(pdf_path: str | Path) -> str:
    """
    Extract text from a PDF resume.

    Args:
        pdf_path: Path to the uploaded PDF resume.

    Returns:
        Extracted and cleaned resume text.

    Raises:
        ValueError: If the PDF is invalid, empty, or contains no extractable text.
        FileNotFoundError: If the specified file does not exist.
    """
    file_path = Path(pdf_path)

    if not file_path.exists():
        raise FileNotFoundError(f"Resume file not found: {file_path}")

    if not file_path.is_file():
        raise ValueError("The provided path is not a file.")

    if file_path.suffix.lower() != ".pdf":
        raise ValueError("Only PDF resume files are supported.")

    try:
        with pymupdf.open(file_path) as document:
            if document.is_encrypted:
                raise ValueError("Password-protected PDF files are not supported.")

            extracted_pages = []

            for page in document:
                page_text = page.get_text("text").strip()

                if page_text:
                    extracted_pages.append(page_text)

            resume_text = "\n\n".join(extracted_pages).strip()

    except ValueError:
        raise
    except Exception as error:
        raise ValueError("Unable to read the PDF resume.") from error

    if not resume_text:
        raise ValueError(
            "No extractable text found in the PDF. "
            "The file may be empty or scanned."
        )

    return resume_text

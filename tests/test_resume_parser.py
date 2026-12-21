
import pymupdf
import pytest

from src.resume_parser.parser import extract_resume_text


def create_test_pdf(file_path, text=None):
    document = pymupdf.open()
    page = document.new_page()

    if text:
        page.insert_text((50, 50), text)

    document.save(file_path)
    document.close()


def test_extract_text_from_valid_pdf(tmp_path):
    pdf_path = tmp_path / "resume.pdf"
    expected_text = "Python Developer with FastAPI experience"

    create_test_pdf(pdf_path, expected_text)

    extracted_text = extract_resume_text(pdf_path)

    assert expected_text in extracted_text


def test_empty_pdf_raises_error(tmp_path):
    pdf_path = tmp_path / "empty.pdf"

    create_test_pdf(pdf_path)

    with pytest.raises(ValueError):
        extract_resume_text(pdf_path)


def test_invalid_pdf_raises_error(tmp_path):
    pdf_path = tmp_path / "invalid.pdf"
    pdf_path.write_text("This is not a valid PDF")

    with pytest.raises(ValueError):
        extract_resume_text(pdf_path)

def test_missing_file_raises_error(tmp_path):
    pdf_path = tmp_path / "missing.pdf"

    with pytest.raises(FileNotFoundError):
        extract_resume_text(pdf_path)


def test_non_pdf_file_raises_error(tmp_path):
    file_path = tmp_path / "resume.txt"
    file_path.write_text("This is a text file")

    with pytest.raises(ValueError, match="Only PDF"):
        extract_resume_text(file_path)


def test_extract_text_from_multi_page_pdf(tmp_path):
    pdf_path = tmp_path / "multi_page_resume.pdf"

    document = pymupdf.open()

    first_page = document.new_page()
    first_page.insert_text((50, 50), "Python Developer")

    second_page = document.new_page()
    second_page.insert_text((50, 50), "Machine Learning Engineer")

    document.save(pdf_path)
    document.close()

    extracted_text = extract_resume_text(pdf_path)

    assert "Python Developer" in extracted_text
    assert "Machine Learning Engineer" in extracted_text

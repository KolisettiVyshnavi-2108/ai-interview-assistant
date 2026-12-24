import os

import requests
import streamlit as st

API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000",
).rstrip("/")

MAX_UPLOAD_SIZE = 10 * 1024 * 1024

st.set_page_config(
    page_title="AI Interview Assistant",
    page_icon="🎯",
    layout="wide",
)

if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "resume_filename" not in st.session_state:
    st.session_state.resume_filename = ""


def get_error_message(response):
    try:
        return response.json().get("detail", response.text)
    except ValueError:
        return response.text


def post_json(endpoint, payload):
    response = requests.post(
        f"{API_BASE_URL}{endpoint}",
        json=payload,
        timeout=120,
    )

    if not response.ok:
        raise RuntimeError(get_error_message(response))

    return response.json()


st.title("🎯 AI Interview Assistant")

st.write(
    "Prepare for interviews using AI-powered resume analysis, "
    "question generation, answer evaluation, and communication feedback."
)


# Backend Connection
st.sidebar.header("Backend Connection")

if st.sidebar.button("Check Backend"):
    try:
        response = requests.get(
            f"{API_BASE_URL}/health",
            timeout=60,
        )
        response.raise_for_status()
        st.sidebar.success("Backend connected!")

    except requests.RequestException as error:
        st.sidebar.error(f"Backend connection failed: {error}")

st.sidebar.caption(f"API: {API_BASE_URL}")


# Application Tabs
upload_tab, questions_tab, evaluation_tab, communication_tab = st.tabs(
    [
        "📄 Resume Upload",
        "❓ Generate Questions",
        "📝 Evaluate Answer",
        "💬 Communication Analysis",
    ]
)


# Resume Upload
with upload_tab:
    st.header("Upload Your Resume")

    uploaded_file = st.file_uploader(
        "Choose your resume (PDF only)",
        type=["pdf"],
    )

    if st.button("Upload Resume", type="primary"):
        if uploaded_file is None:
            st.warning("Please select a PDF resume first.")

        elif uploaded_file.size > MAX_UPLOAD_SIZE:
            st.error("Resume file must not exceed 10 MB.")

        else:
            try:
                with st.spinner("Uploading and parsing resume..."):
                    response = requests.post(
                        f"{API_BASE_URL}/api/resume/upload",
                        files={
                            "file": (
                                uploaded_file.name,
                                uploaded_file.getvalue(),
                                "application/pdf",
                            )
                        },
                        timeout=120,
                    )

                if not response.ok:
                    raise RuntimeError(get_error_message(response))

                result = response.json()

                st.session_state.resume_text = result["extracted_text"]
                st.session_state.resume_filename = result["filename"]

                st.success(result["message"])
                st.write(f"**Filename:** {result['filename']}")
                st.write(f"**Characters extracted:** " f"{result['character_count']}")

            except (requests.RequestException, RuntimeError) as error:
                st.error(f"Resume upload failed: {error}")

    if st.session_state.resume_text:
        st.success(f"Loaded resume: {st.session_state.resume_filename}")

        with st.expander("View extracted resume text"):
            st.text(st.session_state.resume_text)


# Question Generation
with questions_tab:
    st.header("Generate Interview Questions")

    if not st.session_state.resume_text:
        st.info("Upload your resume first in the Resume Upload tab.")

    job_description = st.text_area(
        "Job Description",
        placeholder="Paste the job description here...",
        height=180,
    )

    num_questions = st.number_input(
        "Number of questions",
        min_value=1,
        max_value=20,
        value=5,
        step=1,
    )

    if st.button("Generate Questions", type="primary"):
        if not st.session_state.resume_text:
            st.warning("Please upload your resume first.")

        elif not job_description.strip():
            st.warning("Please enter a job description.")

        else:
            try:
                with st.spinner("Generating interview questions..."):
                    result = post_json(
                        "/api/questions/generate",
                        {
                            "resume_text": st.session_state.resume_text,
                            "job_description": job_description,
                            "num_questions": int(num_questions),
                        },
                    )

                st.success(f"Generated {result['total_questions']} questions!")

                for index, question in enumerate(
                    result["questions"],
                    start=1,
                ):
                    st.markdown(f"**Q{index}. {question}**")

            except (
                requests.RequestException,
                RuntimeError,
            ) as error:
                st.error(f"Question generation failed: {error}")


# Answer Evaluation
with evaluation_tab:
    st.header("Evaluate Your Interview Answer")

    question = st.text_area(
        "Interview Question",
        placeholder="Enter the interview question...",
    )

    answer = st.text_area(
        "Your Answer",
        placeholder="Type your answer here...",
        height=200,
    )

    if st.button("Evaluate Answer", type="primary"):
        if not question.strip() or not answer.strip():
            st.warning("Please enter both question and answer.")

        else:
            try:
                with st.spinner("Evaluating your answer..."):
                    result = post_json(
                        "/api/answers/evaluate",
                        {
                            "question": question,
                            "answer": answer,
                        },
                    )

                st.success("Answer evaluation completed!")
                st.subheader("Evaluation Results")
                st.json(result["evaluation"])

            except (
                requests.RequestException,
                RuntimeError,
            ) as error:
                st.error(f"Answer evaluation failed: {error}")


# Communication Analysis
with communication_tab:
    st.header("Communication Analysis")

    communication_answer = st.text_area(
        "Enter your interview answer",
        placeholder="Type the answer you want to analyze...",
        height=220,
    )

    if st.button("Analyze Communication", type="primary"):
        if not communication_answer.strip():
            st.warning("Please enter an answer first.")

        else:
            try:
                with st.spinner("Analyzing communication..."):
                    result = post_json(
                        "/api/communication/analyze",
                        {"answer": communication_answer},
                    )

                st.success("Communication analysis completed!")
                st.subheader("Communication Feedback")
                st.json(result["analysis"])

            except (
                requests.RequestException,
                RuntimeError,
            ) as error:
                st.error(f"Communication analysis failed: {error}")


st.divider()

st.caption("AI Interview Assistant | Built with Streamlit, FastAPI and Cohere")
s

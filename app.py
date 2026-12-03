import os
import json
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader
from pydantic import BaseModel, Field

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
st.title("📄 AI Resume Analyzer")

api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    st.error("GROQ_API_KEY not found. Add it to your .env file.")
    st.stop()

client = Groq(api_key=api_key)

# 1. Define the exact structured output schema using Pydantic
class ResumeAnalysis(BaseModel):
    match_score: int = Field(description="Overall match score between 0 and 100")
    extracted_skills: list[str] = Field(description="Technical and domain skills found in the resume")
    matching_skills: list[str] = Field(description="Skills present in both the resume and job description")
    missing_skills: list[str] = Field(description="Required skills from the job description missing in the resume")
    experience_summary: str = Field(description="2-sentence summary of the candidate's relevant background")
    improvement_suggestions: list[str] = Field(description="Actionable bullet points to tailor the resume for this role")

# 2. Fetch active models dynamically from your Groq account
try:
    available_models = [
        m.id for m in client.models.list().data
        if "whisper" not in m.id and "guard" not in m.id
    ]
    available_models.sort()
except Exception as e:
    st.error(f"Could not fetch models: {e}")
    st.stop()

with st.sidebar:
    st.header("Settings")
    model_choice = st.selectbox("Model", options=available_models, index=0)

# 3. Helper function to extract text from an uploaded PDF
def extract_pdf_text(uploaded_file) -> str:
    reader = PdfReader(uploaded_file)
    text = []
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text.append(page_text)
    return "\n".join(text)

# 4. Main UI Layout: Two columns for Resume Upload & Job Description
col1, col2 = st.columns(2)

with col1:
    st.subheader("1. Upload Resume")
    uploaded_resume = st.file_uploader("Upload your resume (PDF)", type=["pdf"])

with col2:
    st.subheader("2. Job Description")
    job_description = st.text_area(
        "Paste the target job description here",
        height=200,
        placeholder="e.g., Looking for a Python AI Engineer with experience in FastAPI, RAG, LangGraph, and PostgreSQL...",
    )

# 5. Run Analysis
if st.button("Analyze Resume", type="primary"):
    if not uploaded_resume or not job_description.strip():
        st.warning("Please upload a PDF resume and paste a job description first.")
        st.stop()

    with st.spinner("Extracting text and analyzing match..."):
        resume_text = extract_pdf_text(uploaded_resume)
        if not resume_text.strip():
            st.error("Could not extract text from this PDF. Ensure it is not a scanned image.")
            st.stop()

        schema_json = json.dumps(ResumeAnalysis.model_json_schema(), indent=2)

        system_prompt = (
            "You are an expert technical recruiter and ATS analyzer. "
            "Compare the candidate's resume against the job description. "
            "Respond ONLY with valid JSON conforming strictly to this schema:\n"
            f"{schema_json}"
        )

        user_prompt = (
            f"### RESUME TEXT:\n{resume_text}\n\n"
            f"### JOB DESCRIPTION:\n{job_description}"
        )

        try:
            response = client.chat.completions.create(
                model=model_choice,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
                response_format={"type": "json_object"},
                temperature=0.2,
            )

            raw_json = response.choices[0].message.content
            result = ResumeAnalysis.model_validate_json(raw_json)

            # 6. Render Results Dashboard
            st.divider()
            st.subheader("Analysis Results")

            score_col, summary_col = st.columns([1, 3])
            with score_col:
                st.metric(label="ATS Match Score", value=f"{result.match_score}%")
            with summary_col:
                st.info(result.experience_summary)

            s_col1, s_col2, s_col3 = st.columns(3)
            with s_col1:
                st.markdown("**✅ Matching Skills**")
                for skill in result.matching_skills:
                    st.markdown(f"- {skill}")
            with s_col2:
                st.markdown("**❌ Missing Skills**")
                for skill in result.missing_skills:
                    st.markdown(f"- {skill}")
            with s_col3:
                st.markdown("**🧰 All Extracted Skills**")
                st.write(", ".join(result.extracted_skills) if result.extracted_skills else "None detected")

            st.subheader("💡 Actionable Improvement Suggestions")
            for idx, tip in enumerate(result.improvement_suggestions, 1):
                st.markdown(f"**{idx}.** {tip}")

        except Exception as e:
            st.error(f"Analysis failed: {e}")
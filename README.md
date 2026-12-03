# 📄 AI Resume Analyzer

An AI-powered Applicant Tracking System (ATS) and resume evaluation tool built with **Python**, **Streamlit**, **Groq**, and **Pydantic**. Upload a PDF resume and paste a target job description to get an instant match score, skill gap breakdown, and actionable tailoring suggestions.

## ✨ Features
- **PDF Resume Extraction:** Parses multi-page PDF resumes cleanly using `pypdf`.
- **Schema-Enforced Structured Output:** Uses **Pydantic** (`BaseModel`) with JSON response formatting to guarantee reliable, typed analysis outputs.
- **Skill Gap Breakdown:** Extracts all technical/domain skills from the resume and categorizes them into **Matching Skills** and **Missing Skills** relative to the target role.
- **ATS Match Score & Tailoring Tips:** Computes a 0–100% compatibility score alongside concrete, bulleted suggestions to optimize resume impact.
- **Dynamic Model Selection:** Queries the Groq API at startup to list active open-source LLMs available to your account.

## 🛠️ Tech Stack
- **Language:** Python 3.10+
- **Frontend UI:** Streamlit
- **LLM Inference:** Groq Python SDK
- **Data Validation:** Pydantic v2
- **PDF Parsing:** `pypdf`
- **Environment Management:** `python-dotenv`

## 🚀 Getting Started

### 1. Clone the Repository

git clone [https://github.com/your-username/your-repo-name.git](https://github.com/your-username/your-repo-name.git)
cd your-repo-name

2. Install Dependencies
Bash
pip install -r requirements.txt
3. Configure Environment Variables
Create a .env file in the root directory and add your Groq API key (get a free key at console.groq.com):

Code snippet
GROQ_API_KEY=gsk_your_api_key_here
4. Run the Application
Bash
streamlit run app.py
📂 Project Structure
Plaintext
├── app.py              # Main Streamlit UI, PDF parser, and Pydantic LLM pipeline
├── requirements.txt    # Python package dependencies
└── .env                # Environment variables (excluded from Git)

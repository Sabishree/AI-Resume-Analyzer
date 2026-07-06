# AI Resume Analyzer

An AI-powered Resume Analyzer that accepts a resume (PDF/DOCX) and a job description,
then uses Google Gemini to analyze how well the resume matches the job.

## Features
- Resume upload (PDF/DOCX) with validation
- Resume text extraction and cleaning
- Job description input with validation
- AI-generated resume summary (professional summary, profile, skills, experience overview)
- ATS score (0-100) with explanation, strong points, and weak points
- Skill match: matching skills, missing skills, match percentage
- Skill gap analysis: skills available, skills to learn, high-impact skills
- AI-generated interview questions (Technical, Python, AI/LLM, Behavioural)
- Resume improvement suggestions
- Analysis history stored in SQLite, viewable in-app

## Tech Stack
- Python, Streamlit
- SQLite
- Google Gemini API
- PyPDF2, python-docx, pandas

## Project Structure
```
AI-Resume-Analyzer/
├── app.py                       # Streamlit app (UI + page routing)
├── config.py                    # Central configuration
├── requirements.txt
├── uploads/                     # Temporary resume storage
├── parser/
│   ├── pdf_parser.py            # PDF text extraction
│   ├── docx_parser.py           # DOCX text extraction
│   └── resume_parser.py         # Unified parser entry point
├── ai/
│   ├── llm_client.py            # Gemini API wrapper
│   ├── prompts.py                # Prompt templates
│   └── resume_analyzer.py       # Orchestrates AI analysis + JSON parsing
├── database_manager/
│   └── db_manager.py            # SQLite operations (save/fetch history)
└── utils/
    ├── validators.py            # Input validation
    ├── file_handler.py          # Save uploaded files
    └── text_cleaner.py          # Text cleaning
```

## Setup
1. Clone the repo
2. Create a virtual environment and activate it
3. `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and add your Gemini API key (get one free at https://aistudio.google.com/app/apikey)
5. Run: `streamlit run app.py`

## How it works
1. Upload a resume (PDF/DOCX) → text is extracted and cleaned
2. Paste a job description
3. Click "Analyze Resume" → Gemini analyzes both and returns a single structured JSON with all results
4. Results are displayed: ATS score, summary, skill match, skill gap, interview questions, suggestions
5. Optionally save the analysis to history (SQLite) and view past analyses on the History page

## Status
✅ Core features complete — portfolio-ready AI Developer project.

"""
app.py

Main Streamlit entry point for the AI Resume Analyzer.

Final version — wires together all phases:
- Phase 1: config
- Phase 2: resume parsing (PDF/DOCX)
- Phase 3: upload + job description UI
- Phase 4: Gemini AI client
- Phase 5-7: AI analysis (summary, ATS score, skill match, skill gap,
  interview questions, resume suggestions)
- Phase 8: SQLite history
"""

import streamlit as st
import pandas as pd

from config import APP_NAME
from utils.validators import validate_resume_file, validate_job_description
from utils.file_handler import save_uploaded_file
from parser.resume_parser import parse_resume
from ai.resume_analyzer import analyze_resume
from database_manager.db_manager import init_db, save_analysis, get_all_analyses

st.set_page_config(page_title=APP_NAME, page_icon="📄", layout="wide")


def init_session_state():
    """Initialize variables that need to persist across reruns."""
    defaults = {
        "resume_text": "",
        "resume_name": "",
        "job_description": "",
        "analysis_result": None,
        "saved_current_result": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def render_upload_section():
    """Render the resume upload widget and handle parsing."""
    st.subheader("1. Upload Your Resume")

    uploaded_file = st.file_uploader("Upload a PDF or DOCX resume", type=["pdf", "docx"])

    if uploaded_file is not None:
        try:
            validate_resume_file(uploaded_file)
            file_path = save_uploaded_file(uploaded_file)
            resume_text = parse_resume(file_path)

            st.session_state.resume_text = resume_text
            st.session_state.resume_name = uploaded_file.name

            st.success(f"✅ Resume '{uploaded_file.name}' uploaded and parsed successfully.")

            with st.expander("Preview extracted resume text"):
                st.text(resume_text[:2000])

        except ValueError as e:
            st.error(f"❌ {e}")
            st.session_state.resume_text = ""
            st.session_state.resume_name = ""


def render_job_description_section():
    """Render the job description text area."""
    st.subheader("2. Paste Job Description")
    jd_text = st.text_area(
        "Paste the full job description here",
        height=250,
        placeholder="Paste job description text...",
    )
    st.session_state.job_description = jd_text


def render_analyze_button():
    """Validate inputs and run the AI analysis."""
    st.subheader("3. Analyze")

    if st.button("Analyze Resume", type="primary"):
        try:
            if not st.session_state.resume_text:
                raise ValueError("Please upload a valid resume before analyzing.")

            validate_job_description(st.session_state.job_description)

            with st.spinner("🤖 AI is analyzing your resume... this may take 10-20 seconds."):
                result = analyze_resume(
                    st.session_state.resume_text,
                    st.session_state.job_description,
                )

            st.session_state.analysis_result = result
            st.session_state.saved_current_result = False
            st.success("✅ Analysis complete! Scroll down to see results.")

        except ValueError as e:
            st.error(f"❌ {e}")


def render_results():
    """Render the full analysis results if available."""
    result = st.session_state.analysis_result
    if not result:
        return

    st.divider()
    st.header("📊 Analysis Results")

    summary = result.get("summary", {})
    ats = result.get("ats_score", {})
    skill_match = result.get("skill_match", {})
    skill_gap = result.get("skill_gap", {})
    questions = result.get("interview_questions", {})
    suggestions = result.get("suggestions", [])

    # --- ATS Score ---
    st.subheader("🎯 ATS Score")
    score = ats.get("score", 0)
    col1, col2 = st.columns([1, 3])
    with col1:
        st.metric("Score", f"{score}/100")
    with col2:
        st.progress(min(max(score, 0), 100) / 100)
    st.write(ats.get("explanation", ""))

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**✅ Strong Points**")
        for point in ats.get("strong_points", []):
            st.write(f"- {point}")
    with col2:
        st.markdown("**⚠️ Weak Points**")
        for point in ats.get("weak_points", []):
            st.write(f"- {point}")

    st.divider()

    # --- Resume Summary ---
    st.subheader("📝 Resume Summary")
    st.write(f"**Professional Summary:** {summary.get('professional_summary', '')}")
    st.write(f"**Candidate Profile:** {summary.get('candidate_profile', '')}")
    st.write(f"**Experience Overview:** {summary.get('experience_overview', '')}")
    st.write("**Main Skills:**")
    st.write(", ".join(summary.get("main_skills", [])))

    st.divider()

    # --- Skill Match ---
    st.subheader("🔍 Skill Match")
    match_pct = skill_match.get("match_percentage", 0)
    st.metric("Match Percentage", f"{match_pct}%")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**✅ Matching Skills**")
        for skill in skill_match.get("matching_skills", []):
            st.write(f"- {skill}")
    with col2:
        st.markdown("**❌ Missing Skills**")
        for skill in skill_match.get("missing_skills", []):
            st.write(f"- {skill}")

    st.divider()

    # --- Skill Gap Analysis ---
    st.subheader("📈 Skill Gap Analysis")
    col1, col2, col3 = st.columns(3)
    with col1:
        st.markdown("**Already Available**")
        for s in skill_gap.get("already_available", []):
            st.write(f"- {s}")
    with col2:
        st.markdown("**Skills to Learn**")
        for s in skill_gap.get("skills_to_learn", []):
            st.write(f"- {s}")
    with col3:
        st.markdown("**High Impact Skills**")
        for s in skill_gap.get("high_impact_skills", []):
            st.write(f"- {s}")

    st.divider()

    # --- Interview Questions ---
    st.subheader("🎤 AI Interview Questions")
    tabs = st.tabs(["Technical", "Python", "AI/LLM", "Behavioural"])
    with tabs[0]:
        for q in questions.get("technical", []):
            st.write(f"- {q}")
    with tabs[1]:
        for q in questions.get("python", []):
            st.write(f"- {q}")
    with tabs[2]:
        for q in questions.get("ai_llm", []):
            st.write(f"- {q}")
    with tabs[3]:
        for q in questions.get("behavioural", []):
            st.write(f"- {q}")

    st.divider()

    # --- Suggestions ---
    st.subheader("💡 Resume Improvement Suggestions")
    for s in suggestions:
        st.write(f"- {s}")

    st.divider()

    # --- Save to History ---
    if st.session_state.saved_current_result:
        st.info("✅ This analysis is already saved to history.")
    else:
        if st.button("💾 Save to History"):
            save_analysis(
                resume_name=st.session_state.resume_name,
                ats_score=score,
                matched_skills=skill_match.get("matching_skills", []),
                missing_skills=skill_match.get("missing_skills", []),
                summary=summary.get("professional_summary", ""),
                suggestions=suggestions,
            )
            st.session_state.saved_current_result = True
            st.success("✅ Saved to history!")
            st.rerun()


def render_history_page():
    """Render the analysis history page."""
    st.header("🕓 Analysis History")

    records = get_all_analyses()

    if not records:
        st.info("No analyses saved yet. Go to the Analyze page to run your first analysis.")
        return

    table_data = [
        {
            "Resume": r["resume_name"],
            "ATS Score": r["ats_score"],
            "Matched Skills": len(r["matched_skills"]),
            "Missing Skills": len(r["missing_skills"]),
            "Date": r["created_at"],
        }
        for r in records
    ]
    st.dataframe(pd.DataFrame(table_data), use_container_width=True)

    st.subheader("View Full Details")
    options = [f"#{r['id']} - {r['resume_name']} ({r['created_at']})" for r in records]
    selected = st.selectbox("Select an analysis to view details", options)

    selected_id = int(selected.split(" - ")[0].replace("#", ""))
    record = next(r for r in records if r["id"] == selected_id)

    st.write(f"**Resume:** {record['resume_name']}")
    st.write(f"**ATS Score:** {record['ats_score']}/100")
    st.write(f"**Summary:** {record['summary']}")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Matching Skills**")
        for s in record["matched_skills"]:
            st.write(f"- {s}")
    with col2:
        st.markdown("**Missing Skills**")
        for s in record["missing_skills"]:
            st.write(f"- {s}")

    st.markdown("**Suggestions**")
    for s in record["suggestions"]:
        st.write(f"- {s}")


def main():
    init_db()
    init_session_state()

    st.title(f"📄 {APP_NAME}")
    st.caption("Upload your resume and a job description to get an AI-powered match analysis.")

    page = st.sidebar.radio("Navigate", ["Analyze Resume", "History"])

    if page == "Analyze Resume":
        render_upload_section()
        st.divider()
        render_job_description_section()
        st.divider()
        render_analyze_button()
        render_results()
    else:
        render_history_page()


if __name__ == "__main__":
    main()

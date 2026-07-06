"""
ai/prompts.py

Central place for all prompt templates used by the AI Resume Analyzer.
Keeping prompts separate from logic makes them easy to tune without
touching the actual API-calling code.

Phase 4: just the shared base system prompt.
Phase 5+ will add specific templates (summary, ATS score, skill match,
interview questions, suggestions) here.
"""

# This sets the AI's role/persona for every resume-analysis call.
# Every specific prompt (summary, ATS score, etc.) will reuse this as the
# system prompt so the AI stays consistent in tone and behavior.
BASE_SYSTEM_PROMPT = """You are an expert AI Resume Analyst and technical recruiter
with years of experience reviewing resumes against job descriptions for ATS
(Applicant Tracking System) compatibility and hiring fit.

Your job is to give honest, specific, and practical feedback — not generic
compliments. Always base your analysis strictly on the resume text and job
description provided to you. Do not invent skills, experience, or projects
that are not present in the resume.

When asked to return structured data (JSON), respond with ONLY valid JSON —
no markdown code fences, no explanations before or after."""


def build_analysis_prompt(resume_text: str, job_description: str) -> str:
    """
    Build the single prompt that asks the AI to analyze the resume against
    the job description and return ALL required sections as one JSON object.

    Doing this as one combined call (instead of 5 separate API calls) keeps
    the project simple, fast, and light on free-tier API quota — while still
    covering every required feature.

    Args:
        resume_text: Cleaned resume text extracted in Phase 2.
        job_description: The job description pasted by the user.

    Returns:
        The full prompt string to send to generate_completion().
    """
    # Truncate very long inputs to keep the request reasonable in size
    resume_text = resume_text[:6000]
    job_description = job_description[:4000]

    return f"""Analyze the following RESUME against the JOB DESCRIPTION and
return your analysis as a single valid JSON object with EXACTLY this structure
(no extra text, no markdown fences):

{{
  "summary": {{
    "professional_summary": "2-3 sentence professional summary of the candidate",
    "candidate_profile": "1-2 sentence overview of who this candidate is",
    "main_skills": ["skill1", "skill2", "..."],
    "experience_overview": "short overview of work/project experience, or 'No formal experience listed' if none found"
  }},
  "ats_score": {{
    "score": 0-100 integer,
    "explanation": "why this score was given",
    "strong_points": ["point1", "point2", "..."],
    "weak_points": ["point1", "point2", "..."]
  }},
  "skill_match": {{
    "matching_skills": ["skills present in both resume and job description"],
    "missing_skills": ["skills required by job description but missing from resume"],
    "match_percentage": 0-100 integer
  }},
  "skill_gap": {{
    "already_available": ["skills candidate already has that are relevant"],
    "skills_to_learn": ["skills candidate should learn"],
    "high_impact_skills": ["skills that would most improve hiring chances if learned"]
  }},
  "interview_questions": {{
    "technical": ["3-4 technical questions based on resume content"],
    "python": ["2-3 Python questions relevant to candidate's level"],
    "ai_llm": ["2-3 AI/LLM related questions relevant to the role"],
    "behavioural": ["3-4 behavioural questions"]
  }},
  "suggestions": ["specific, practical resume improvement suggestions covering missing keywords, wording, missing projects, missing technical skills, and formatting"]
}}

Base everything strictly on the actual resume and job description text below.
Do not invent skills or experience that aren't present in the resume.

RESUME:
\"\"\"
{resume_text}
\"\"\"

JOB DESCRIPTION:
\"\"\"
{job_description}
\"\"\"

Return ONLY the JSON object, nothing else."""

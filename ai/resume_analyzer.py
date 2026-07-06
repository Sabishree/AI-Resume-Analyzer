"""
ai/resume_analyzer.py

Orchestrates the full resume analysis: builds the prompt, calls the LLM,
and safely parses the JSON response into a Python dict that app.py can
use directly to render results.

This is the ONLY function app.py needs to call for AI analysis —
it hides all prompt-building and JSON-parsing details.
"""

import json
import re

from ai.llm_client import generate_completion
from ai.prompts import BASE_SYSTEM_PROMPT, build_analysis_prompt


def _extract_json(raw_text: str) -> str:
    """
    Gemini sometimes wraps JSON in markdown code fences even when told not to.
    This strips ```json ... ``` or ``` ... ``` wrappers if present.
    """
    text = raw_text.strip()
    match = re.search(r"```(?:json)?\s*(.*?)\s*```", text, re.DOTALL)
    if match:
        return match.group(1).strip()
    return text


def analyze_resume(resume_text: str, job_description: str) -> dict:
    """
    Run the full AI analysis of a resume against a job description.

    Args:
        resume_text: Cleaned resume text (from Phase 2 parser).
        job_description: Job description text pasted by the user.

    Returns:
        A dict with keys: summary, ats_score, skill_match, skill_gap,
        interview_questions, suggestions.

    Raises:
        ValueError: If the AI call fails or the response isn't valid JSON.
    """
    prompt = build_analysis_prompt(resume_text, job_description)
    raw_response = generate_completion(BASE_SYSTEM_PROMPT, prompt, temperature=0.3)

    json_text = _extract_json(raw_response)

    try:
        result = json.loads(json_text)
    except json.JSONDecodeError as e:
        raise ValueError(
            f"AI response could not be parsed as JSON: {e}\n\n"
            f"Raw response was:\n{raw_response[:500]}"
        )

    # Basic sanity check so the UI doesn't crash on a malformed response
    required_keys = {
        "summary", "ats_score", "skill_match",
        "skill_gap", "interview_questions", "suggestions",
    }
    missing = required_keys - result.keys()
    if missing:
        raise ValueError(f"AI response is missing expected fields: {missing}")

    return result

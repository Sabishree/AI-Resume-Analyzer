"""
ai/llm_client.py

A thin wrapper around the Google Gemini API so the rest of the app never
has to deal with SDK details directly. Every AI feature (summary, ATS
score, skill match, interview questions, suggestions) will call
generate_completion().

Keeping this in one place means:
- One spot to handle errors (auth issues, rate limits, timeouts)
- One spot to swap providers later if needed
"""

import google.generativeai as genai

from config import GEMINI_API_KEY, GEMINI_MODEL

# Tracks whether we've already configured the SDK with the API key
# (configure() only needs to run once per process).
_configured = False


def _ensure_configured():
    """Configure the Gemini SDK with the API key (once)."""
    global _configured
    if not _configured:
        if not GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY is not set. Please add it to your .env file."
            )
        genai.configure(api_key=GEMINI_API_KEY)
        _configured = True


def generate_completion(system_prompt: str, user_prompt: str, temperature: float = 0.3) -> str:
    """
    Send a prompt to the LLM and return the plain text response.

    Args:
        system_prompt: Instructions that set the AI's role/behavior.
        user_prompt: The actual task/content for this specific call.
        temperature: Creativity level (0 = focused/deterministic, 1 = more varied).
                     Kept low by default since resume analysis should be consistent.

    Returns:
        The model's text response.

    Raises:
        ValueError: If the API call fails for any reason (auth, rate limit,
                    network, etc.) — wrapped in a clear, user-friendly message.
    """
    try:
        _ensure_configured()

        model = genai.GenerativeModel(
            model_name=GEMINI_MODEL,
            system_instruction=system_prompt,
        )

        response = model.generate_content(
            user_prompt,
            generation_config=genai.types.GenerationConfig(
                temperature=temperature,
            ),
        )

        content = response.text
        if not content or not content.strip():
            raise ValueError("The AI returned an empty response. Please try again.")

        return content.strip()

    except ValueError:
        raise
    except Exception as e:
        raise ValueError(f"AI request failed: {e}")

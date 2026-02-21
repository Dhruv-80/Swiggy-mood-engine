"""
Mood Classification Service.

Analyses user text input and classifies the emotional state into a
structured mood object using an LLM.

Usage:
    from app.services.mood_service import analyze_mood

    result = analyze_mood("I'm so stressed about my exams")
    # {
    #     "mood": "Stress",
    #     "intensity": 0.85,
    #     "risk_of_binge": 0.7
    # }
"""

import json
import re

from app.services.llm_provider import get_llm_provider, LLMProviderError


# ─── Constants ────────────────────────────────────────────────────

VALID_MOODS = {"Stress", "Happy", "Tired", "Gym", "Lonely", "Neutral"}

MOOD_PROMPT_TEMPLATE = """
You are a mood classification engine for a food recommendation app.

Analyse the following user text and classify their current emotional state.

User text: "{user_input}"

Return ONLY a valid JSON object with exactly these fields:
- "mood": one of {valid_moods}
- "intensity": a float between 0.0 and 1.0 indicating how strong the mood is
- "risk_of_binge": a float between 0.0 and 1.0 indicating the likelihood of emotional/binge eating
- "search_queries": a list of 3-5 highly relevant, distinct search queries for Swiggy (e.g., ["finger food", "wraps", "pizza slice", "snacks"]) based on their specific food cravings. Cover both specific items they asked for and broader related categories.

Rules:
1. Choose the SINGLE most dominant mood.
2. "Gym" means the user is in a fitness / post-workout mindset.
3. "intensity" of 1.0 = extreme, 0.0 = barely noticeable.
4. "risk_of_binge" should be higher for Stress, Lonely, and Tired moods.
5. "search_queries" MUST be optimized for a food delivery app search bar. Broaden out if the request is very specific so we don't return 0 results.
6. Return ONLY the JSON object, no markdown, no explanation.

JSON:
""".strip()


# ─── Exceptions ───────────────────────────────────────────────────

class MoodAnalysisError(Exception):
    """Raised when mood analysis fails (LLM error, parse error, etc.)."""
    pass


# ─── Core function ────────────────────────────────────────────────

def analyze_mood(user_input: str) -> dict:
    """Classify the user's mood from free-text input.

    Args:
        user_input: Natural language text describing how the user feels.

    Returns:
        dict with keys: mood (str), intensity (float), risk_of_binge (float).

    Raises:
        MoodAnalysisError: If the LLM call or response parsing fails.
    """
    if not user_input or not user_input.strip():
        raise MoodAnalysisError("User input cannot be empty.")

    # Build the prompt
    prompt = MOOD_PROMPT_TEMPLATE.format(
        user_input=user_input.strip(),
        valid_moods=", ".join(sorted(VALID_MOODS)),
    )

    # Call the LLM
    try:
        provider = get_llm_provider()
        raw_response = provider.generate(prompt)
    except LLMProviderError as e:
        raise MoodAnalysisError(f"LLM call failed: {e}") from e

    # Parse and validate the response
    return _parse_mood_response(raw_response)


# ─── Helpers ──────────────────────────────────────────────────────

def _parse_mood_response(raw: str) -> dict:
    """Parse the raw LLM output into a validated mood dict.

    Handles common LLM quirks like wrapping JSON in markdown code fences.
    """
    # Strip markdown code fences if present (```json ... ```)
    cleaned = re.sub(r"```(?:json)?\s*", "", raw).strip()
    cleaned = cleaned.rstrip("`").strip()

    try:
        data = json.loads(cleaned)
    except json.JSONDecodeError as e:
        raise MoodAnalysisError(
            f"Failed to parse LLM response as JSON: {e}\nRaw response: {raw}"
        ) from e

    # Validate required fields
    _validate_mood_data(data)

    return {
        "mood": data["mood"],
        "intensity": float(data["intensity"]),
        "risk_of_binge": float(data["risk_of_binge"]),
        "search_queries": [str(q).strip() for q in data.get("search_queries", []) if str(q).strip()],
    }


def _validate_mood_data(data: dict) -> None:
    """Ensure the parsed dict contains valid mood fields."""
    missing = {"mood", "intensity", "risk_of_binge", "search_queries"} - set(data.keys())
    if missing:
        raise MoodAnalysisError(f"Missing fields in LLM response: {missing}")

    if not isinstance(data.get("search_queries"), list):
        raise MoodAnalysisError("'search_queries' must be a list of strings.")

    if data["mood"] not in VALID_MOODS:
        raise MoodAnalysisError(
            f"Invalid mood '{data['mood']}'. Must be one of: {VALID_MOODS}"
        )

    for field in ("intensity", "risk_of_binge"):
        try:
            val = float(data[field])
        except (TypeError, ValueError):
            raise MoodAnalysisError(f"Field '{field}' must be a number, got: {data[field]}")
        if not 0.0 <= val <= 1.0:
            raise MoodAnalysisError(f"Field '{field}' must be between 0.0 and 1.0, got: {val}")

"""
Mood analysis API route.

POST /api/analyze_mood — classifies user text into a structured mood object.
"""

from flask import Blueprint, jsonify, request

from app.services.mood_service import analyze_mood, MoodAnalysisError

mood_bp = Blueprint("mood", __name__)

MAX_INPUT_LENGTH = 500


@mood_bp.route("/api/analyze_mood", methods=["POST"])
def analyze_mood_route():
    """Analyse user text and return mood classification.

    Request body (JSON):
        { "text": "I feel so stressed about deadlines" }

    Success response (200):
        { "mood": "Stress", "intensity": 0.85, "risk_of_binge": 0.7 }

    Error responses:
        400 — missing or invalid input
        500 — LLM or parsing failure
    """
    data = request.get_json(silent=True)

    # ── Input validation ──────────────────────────────────────────
    if not data or "text" not in data:
        return jsonify({"error": "Request body must include a 'text' field."}), 400

    text = data["text"]
    if not isinstance(text, str) or not text.strip():
        return jsonify({"error": "'text' must be a non-empty string."}), 400

    if len(text) > MAX_INPUT_LENGTH:
        return jsonify({
            "error": f"'text' exceeds maximum length of {MAX_INPUT_LENGTH} characters."
        }), 400

    # ── Mood analysis ─────────────────────────────────────────────
    try:
        result = analyze_mood(text)
        return jsonify(result), 200
    except MoodAnalysisError as e:
        return jsonify({"error": str(e)}), 500

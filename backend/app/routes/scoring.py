"""
Food scoring API route.

POST /api/score — scores and ranks food items based on mood, health,
budget, and rating.
"""

from flask import Blueprint, jsonify, request

from app.services.scoring_service import score_food_items

scoring_bp = Blueprint("scoring", __name__)


@scoring_bp.route("/api/score", methods=["POST"])
def score_items_route():
    """Score food items and return ranked recommendations.

    Request body (JSON):
        {
            "food_items": [
                {"name": "Chicken Biryani", "price": 250, "calories": 600,
                 "protein": 30, "rating": 4.5, "category": "biryani"},
                ...
            ],
            "mood_data": {
                "mood": "Stress",
                "intensity": 0.8,
                "risk_of_binge": 0.6
            },
            "user_profile": {
                "budget": 300
            }
        }

    Success response (200):
        [ { ...item, "scores": { mood_score, health_score, budget_score,
            rating_score, final_score } }, ... ]
        Sorted by final_score descending.

    Error responses:
        400 — missing or invalid input
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    food_items = data.get("food_items")
    mood_data = data.get("mood_data")
    user_profile = data.get("user_profile", {"budget": 300})

    # ── Validation ────────────────────────────────────────────────
    if not food_items or not isinstance(food_items, list):
        return jsonify({"error": "'food_items' must be a non-empty list."}), 400

    if not mood_data or not isinstance(mood_data, dict):
        return jsonify({"error": "'mood_data' must be an object with mood, intensity, risk_of_binge."}), 400

    if "mood" not in mood_data:
        return jsonify({"error": "'mood_data.mood' is required."}), 400

    # ── Score ─────────────────────────────────────────────────────
    results = score_food_items(food_items, mood_data, user_profile)
    return jsonify(results), 200

"""
Dashboard & data ingestion routes.

GET  /api/dashboard_data — analytics (mood frequency, spend, junk ratio)
POST /api/mood_log       — store a mood analysis result
POST /api/order          — store an order record
"""

from datetime import datetime, timezone

from flask import Blueprint, jsonify, request

from app.database import db
from app.models.mood_log import MoodLog
from app.models.order import Order
from app.models.user import User
from app.services.dashboard_service import get_dashboard_data

dashboard_bp = Blueprint("dashboard", __name__)

# Categories considered "junk food"
JUNK_CATEGORIES = {
    "dessert", "pizza", "burger", "fried", "fast food",
    "fries", "cake", "ice cream", "candy", "soda",
}


@dashboard_bp.route("/api/dashboard_data", methods=["GET"])
def dashboard_data_route():
    """Return dashboard analytics.

    Query params:
        user_id (optional) — filter to a specific user.

    Success response (200):
        {
            "mood_frequency": {"Stress": 5, "Happy": 3},
            "avg_spend_per_mood": {"Stress": 285.5},
            "late_night_orders": 2,
            "junk_ratio": 0.35,
            "total_mood_logs": 10,
            "total_orders": 8
        }
    """
    user_id = request.args.get("user_id", type=int)
    data = get_dashboard_data(user_id)
    return jsonify(data), 200


@dashboard_bp.route("/api/mood_log", methods=["POST"])
def create_mood_log():
    """Store a mood analysis result.

    Request body (JSON):
        {
            "user_id": 1,            // optional
            "mood": "Stress",
            "intensity": 0.85,
            "risk_of_binge": 0.7,
            "input_text": "stressed" // optional
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    mood = data.get("mood")
    intensity = data.get("intensity")
    risk_of_binge = data.get("risk_of_binge")

    if not mood or intensity is None or risk_of_binge is None:
        return jsonify({
            "error": "mood, intensity, and risk_of_binge are required."
        }), 400

    log = MoodLog(
        user_id=data.get("user_id"),
        mood=mood,
        intensity=float(intensity),
        risk_of_binge=float(risk_of_binge),
        input_text=data.get("input_text", ""),
    )
    db.session.add(log)
    db.session.commit()

    return jsonify({"id": log.id, **log.to_dict()}), 201


@dashboard_bp.route("/api/order", methods=["POST"])
def create_order():
    """Store a food order record.

    Request body (JSON):
        {
            "user_id": 1,            // optional
            "mood_log_id": 3,        // optional — links to the mood event
            "order_value": 285.0,
            "items_json": "[...]",   // optional
            "category": "biryani"    // optional
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    order_value = data.get("order_value")
    if order_value is None:
        return jsonify({"error": "order_value is required."}), 400

    category = (data.get("category") or "other").lower()
    is_junk = category in JUNK_CATEGORIES

    # Determine if late-night (10 PM – 5 AM)
    now = datetime.now(timezone.utc)
    hour = now.hour
    is_late_night = hour >= 22 or hour < 5

    order = Order(
        user_id=data.get("user_id"),
        mood_log_id=data.get("mood_log_id"),
        order_value=float(order_value),
        items_json=data.get("items_json", ""),
        category=category,
        is_junk=is_junk,
        is_late_night=is_late_night,
    )
    db.session.add(order)
    db.session.commit()

    return jsonify({"id": order.id, **order.to_dict()}), 201

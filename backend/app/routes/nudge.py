"""
Behavioral Nudge routes.

POST /api/nudge_check  — standalone nudge check (no order placed)
POST /api/place_order  — nudge-gated order placement (force=true to override)
"""

import logging

from flask import Blueprint, jsonify, request

from app.services.nudge_service import check_nudges
from app.services.mcp_service import MCPClient, MCPError

logger = logging.getLogger(__name__)

nudge_bp = Blueprint("nudge", __name__)


@nudge_bp.route("/api/nudge_check", methods=["POST"])
def nudge_check_route():
    """Run nudge checks without placing an order.

    Request body (JSON):
        {
            "mood_data": {
                "mood": "Stress",
                "intensity": 0.85,
                "risk_of_binge": 0.9
            },
            "user_id": 1,         // optional
            "order_value": 350    // optional
        }

    Success response (200):
        {
            "nudges_triggered": true,
            "warnings": [ { "type", "reason", "suggestion", "severity" } ],
            "can_continue": true
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    mood_data = data.get("mood_data")
    user_id = data.get("user_id")
    order_value = data.get("order_value", 0)

    warnings = check_nudges(
        mood_data=mood_data,
        user_id=user_id,
        order_value=float(order_value),
    )

    return jsonify({
        "nudges_triggered": len(warnings) > 0,
        "warnings": warnings,
        "can_continue": True,
    }), 200


@nudge_bp.route("/api/place_order", methods=["POST"])
def place_order_route():
    """Place an order with nudge checks.

    First runs all nudge checks. If any trigger, returns warnings
    with can_continue=true. Client must re-submit with force=true
    to proceed despite warnings.

    Request body (JSON):
        {
            "address_id": "abc123",          // required
            "mood_data": { ... },            // optional
            "user_id": 1,                    // optional
            "order_value": 350,              // optional
            "force": false                   // set true to skip nudges
        }

    Nudge response (200):
        {
            "nudges_triggered": true,
            "warnings": [...],
            "can_continue": true,
            "message": "Warnings detected. Set force=true to proceed."
        }

    Order response (200):
        {
            "nudges_triggered": false,
            "order": { ...order confirmation... }
        }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    address_id = data.get("address_id", "").strip()
    if not address_id:
        return jsonify({"error": "'address_id' is required."}), 400

    mood_data = data.get("mood_data")
    user_id = data.get("user_id")
    order_value = data.get("order_value", 0)
    force = data.get("force", False)

    # ── Run nudge checks ──────────────────────────────────────────
    warnings = check_nudges(
        mood_data=mood_data,
        user_id=user_id,
        order_value=float(order_value),
    )

    if warnings and not force:
        logger.info(f"Nudges blocked order: {[w['type'] for w in warnings]}")
        return jsonify({
            "nudges_triggered": True,
            "warnings": warnings,
            "can_continue": True,
            "message": "Warnings detected. Set force=true to proceed anyway.",
        }), 200

    # ── Place order via MCP ───────────────────────────────────────
    try:
        client = MCPClient()
        order_result = client.place_order(address_id)
    except MCPError as e:
        return jsonify({"error": f"Order placement failed: {e}"}), 500

    return jsonify({
        "nudges_triggered": len(warnings) > 0,
        "warnings": warnings,
        "order": order_result,
    }), 200

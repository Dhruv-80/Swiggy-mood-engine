"""
Health check blueprint.
Provides a lightweight endpoint for readiness/liveness probes.
"""

from flask import Blueprint, jsonify

health_bp = Blueprint("health", __name__)


@health_bp.route("/api/health", methods=["GET"])
def health_check():
    """Return service health status.

    Returns:
        JSON response with status and service name.
    """
    return jsonify({
        "status": "healthy",
        "service": "swiggy-mood-engine",
    })

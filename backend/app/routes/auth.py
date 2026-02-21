"""
Authentication routes.

Proxies auth requests to the MCP proxy (server.js) and extracts
user identity from the Swiggy JWT for the frontend.
"""

import logging

import requests
from flask import Blueprint, jsonify

auth_bp = Blueprint("auth", __name__)
logger = logging.getLogger(__name__)

MCP_PROXY = "http://localhost:3000"


@auth_bp.route("/api/auth/status", methods=["GET"])
def auth_status():
    """Check if the MCP proxy is authenticated and return user info.

    Returns:
        {
            "authenticated": true/false,
            "user": { "user_id": "...", ... } | null
        }
    """
    try:
        # Check proxy auth status
        status_resp = requests.get(f"{MCP_PROXY}/auth/status", timeout=5)
        status = status_resp.json()

        if not status.get("authenticated"):
            return jsonify({
                "authenticated": False,
                "user": None,
            }), 200

        # Get user info from JWT
        user_resp = requests.get(f"{MCP_PROXY}/auth/user", timeout=5)
        user_data = user_resp.json() if user_resp.status_code == 200 else None

        # Get user's name from addresses (Swiggy JWT doesn't include name)
        user_name = None
        try:
            from app.services.mcp_service import MCPClient
            client = MCPClient()
            addresses = client.get_addresses()
            addr_list = []
            if isinstance(addresses, dict):
                addr_list = addresses.get("data", addresses).get("addresses", [])
            if addr_list:
                # Extract name from first address (format: "Name: address...")
                first_addr = addr_list[0].get("addressLine", "")
                if ":" in first_addr:
                    user_name = first_addr.split(":")[0].strip()
        except Exception:
            pass

        user_info = None
        if user_data and "user_id" in user_data:
            user_info = {
                "user_id": user_data["user_id"],
                "name": user_name or f"User {user_data['user_id']}",
                "session_id": user_data.get("session_id"),
            }

        return jsonify({
            "authenticated": True,
            "user": user_info,
        }), 200

    except requests.exceptions.ConnectionError:
        return jsonify({
            "authenticated": False,
            "user": None,
            "error": "MCP proxy is not running. Start it with: node server.js",
        }), 200
    except Exception as e:
        logger.error(f"Auth status check failed: {e}")
        return jsonify({
            "authenticated": False,
            "user": None,
            "error": str(e),
        }), 200


@auth_bp.route("/api/auth/login_url", methods=["GET"])
def login_url():
    """Return the MCP proxy auth start URL for frontend redirect."""
    return jsonify({
        "url": f"{MCP_PROXY}/auth/start",
    }), 200


@auth_bp.route("/api/auth/logout", methods=["POST"])
def logout():
    """Clear the MCP proxy session."""
    try:
        resp = requests.get(f"{MCP_PROXY}/auth/logout", timeout=5)
        return jsonify(resp.json()), 200
    except Exception as e:
        logger.error(f"Logout failed: {e}")
        return jsonify({"error": str(e)}), 500

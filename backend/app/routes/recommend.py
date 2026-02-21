"""
Recommendation API route.

POST /api/recommend — the flagship endpoint that chains:
1. Mood analysis (Phase 2)
2. Swiggy MCP restaurant search + menu items (Phase 4)
3. Food scoring engine (Phase 3)
4. Returns ranked food recommendations
"""

import logging

from flask import Blueprint, jsonify, request

from app.services.mcp_service import MCPClient, MCPError
from app.services.mood_service import analyze_mood, MoodAnalysisError
from app.services.scoring_service import score_food_items

logger = logging.getLogger(__name__)

recommend_bp = Blueprint("recommend", __name__)


# ─── Mood → simple real food queries ──────────────────────────────
# Each mood maps to a list of simple terms Swiggy search actually understands.
# The recommend flow picks the first query; if zero results, tries the next.

MOOD_SEARCH_QUERIES = {
    "Stress":  ["biryani", "pizza", "ice cream"],
    "Happy":   ["pizza", "burger", "cake"],
    "Tired":   ["thali", "soup", "rice"],
    "Gym":     ["salad", "chicken breast", "egg"],
    "Lonely":  ["biryani", "pasta", "momos"],
    "Neutral": ["meals", "thali", "fried rice"],
}


def _get_food_queries_for_mood(mood: str) -> list[str]:
    """Return a list of Swiggy-friendly search queries for a mood."""
    return MOOD_SEARCH_QUERIES.get(mood, ["meals", "biryani"])


def _parse_restaurant(r: dict) -> dict:
    """Parse a restaurant from MCP search_restaurants response."""
    return {
        "id": str(r.get("id", "")),
        "name": r.get("name", "Unknown"),
        "cuisines": r.get("cuisines", []),
        "avgRating": _safe_float(r.get("avgRating", 0)),
        "costForTwo": r.get("costForTwo", ""),
        "areaName": r.get("areaName", ""),
        "deliveryTime": r.get("deliveryTimeMinutes", 0),
        "imageUrl": r.get("imageUrl", ""),
    }


def _parse_menu_items(items_data: list, restaurant: dict) -> list[dict]:
    """Parse menu items from MCP search_menu response, injecting restaurant info."""
    items = []
    for entry in items_data:
        if not isinstance(entry, dict):
            continue

        price = _safe_float(entry.get("price", entry.get("defaultPrice", 0)))
        # Convert paise to rupees if price looks like paise (> 1000 for a meal)
        if price > 5000:
            price = price / 100

        item = {
            "name": entry.get("name", "Unknown"),
            "price": price,
            "rating": _safe_float(entry.get("rating", entry.get("avgRating", 0))),
            "category": ", ".join(restaurant.get("cuisines", [])[:2]).lower() or "other",
            "restaurant": restaurant.get("name", ""),
            "restaurant_id": restaurant.get("id", ""),
            "item_id": str(entry.get("menu_item_id", entry.get("id", ""))),
            "description": entry.get("description", ""),
            "is_veg": entry.get("isVeg", None),
            "imageUrl": entry.get("imageUrl", ""),
            "inStock": entry.get("inStock", 1),
            # Scoring engine needs these
            "calories": 0,
            "protein": 0,
        }

        # Only include in-stock items with valid data
        if item["inStock"] and item["name"] != "Unknown":
            items.append(item)

    return items


def _safe_float(value) -> float:
    """Safely convert a value to float, defaulting to 0."""
    try:
        if isinstance(value, str):
            value = value.replace("₹", "").replace(",", "").strip()
        return float(value)
    except (ValueError, TypeError):
        return 0.0


@recommend_bp.route("/api/recommend", methods=["POST"])
def recommend_route():
    """Get mood-based food recommendations from Swiggy.

    Request body (JSON):
        {
            "text": "I'm feeling stressed about deadlines",
            "budget": 300,           // optional, default 300
            "address_id": "12345",   // required — from /api/addresses
            "query": "biryani"       // optional — override search query
        }

    Success response (200):
        {
            "mood_data": { "mood": "Stress", "intensity": 0.8, ... },
            "recommendations": [ { ...item, "scores": {...} }, ... ],
            "search_query": "biryani",
            "total_items": 5
        }
    """
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "'text' is required for mood analysis."}), 400

    address_id = data.get("address_id", "").strip()
    if not address_id:
        return jsonify({
            "error": "'address_id' is required. Call GET /api/addresses first."
        }), 400

    budget = data.get("budget", 300)
    custom_query = data.get("query", "").strip()

    # ── Step 1: Mood analysis ─────────────────────────────────────
    try:
        mood_data = analyze_mood(text)
        logger.info(f"Mood detected: {mood_data}")
    except MoodAnalysisError as e:
        return jsonify({"error": f"Mood analysis failed: {e}"}), 500

    # ── Step 2: Search Swiggy via MCP ─────────────────────────────
    # Strategy: search_restaurants → pick top 3 → search_menu in each
    llm_queries = mood_data.get("search_queries", [])
    if not isinstance(llm_queries, list):
        llm_queries = []
    
    # Priority: 1. User specified query, 2. LLM specifically extracted queries, 3. Hardcoded mood fallbacks
    queries = []
    if custom_query:
        queries.append(custom_query)
        
    for lq in llm_queries:
        if lq and lq not in queries:
            queries.append(lq)
            
    fallback_queries = _get_food_queries_for_mood(mood_data["mood"])
    for fq in fallback_queries:
        if fq and fq not in queries:
            queries.append(fq)
            
    search_query = queries[0] if queries else "meals"

    all_items = []
    client = MCPClient()

    for query in queries:
        search_query = query
        try:
            # 2a: Find restaurants
            rest_result = client.fetch_restaurants(query, address_id)
            restaurants_raw = []
            if isinstance(rest_result, dict):
                restaurants_raw = rest_result.get("data", rest_result).get("restaurants", [])
            if not restaurants_raw:
                continue

            # 2b: Get menu items from top 3 restaurants
            for r in restaurants_raw[:3]:
                restaurant = _parse_restaurant(r)
                try:
                    menu_result = client.search_menu_items(
                        query=query,
                        address_id=address_id,
                        restaurant_id=restaurant["id"],
                    )
                    items_raw = []
                    if isinstance(menu_result, dict):
                        items_raw = menu_result.get("data", menu_result).get("items", [])
                    all_items.extend(_parse_menu_items(items_raw, restaurant))
                except MCPError as e:
                    logger.warning(f"Menu search failed for {restaurant['name']}: {e}")
                    continue

        except MCPError as e:
            logger.warning(f"Restaurant search failed for '{query}': {e}")
            continue

        # If we got results, stop trying more queries
        if all_items:
            break

    # ── Step 3: Score ─────────────────────────────────────────────
    if not all_items:
        return jsonify({
            "mood_data": mood_data,
            "recommendations": [],
            "search_query": search_query,
            "total_items": 0,
            "message": "No food items found. Try a different search query.",
        }), 200

    user_profile = {"budget": budget}
    scored_items = score_food_items(all_items, mood_data, user_profile)

    return jsonify({
        "mood_data": mood_data,
        "recommendations": scored_items,
        "search_query": search_query,
        "total_items": len(scored_items),
    }), 200


@recommend_bp.route("/api/addresses", methods=["GET"])
def addresses_route():
    """Fetch the user's saved Swiggy delivery addresses."""
    try:
        client = MCPClient()
        addresses = client.get_addresses()
        return jsonify(addresses), 200
    except MCPError as e:
        return jsonify({"error": f"Failed to fetch addresses: {e}"}), 500


@recommend_bp.route("/api/restaurants", methods=["POST"])
def restaurants_route():
    """Search for restaurants on Swiggy."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    query = data.get("query", "").strip()
    address_id = data.get("address_id", "").strip()

    if not query or not address_id:
        return jsonify({"error": "'query' and 'address_id' are required."}), 400

    try:
        client = MCPClient()
        results = client.fetch_restaurants(query, address_id)
        return jsonify(results), 200
    except MCPError as e:
        return jsonify({"error": f"Restaurant search failed: {e}"}), 500


@recommend_bp.route("/api/menu", methods=["POST"])
def menu_route():
    """Get a restaurant's menu from Swiggy."""
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be valid JSON."}), 400

    restaurant_id = data.get("restaurant_id", "").strip()
    address_id = data.get("address_id", "").strip()

    if not restaurant_id or not address_id:
        return jsonify({"error": "'restaurant_id' and 'address_id' are required."}), 400

    try:
        client = MCPClient()
        menu = client.fetch_menu(restaurant_id, address_id)
        return jsonify(menu), 200
    except MCPError as e:
        return jsonify({"error": f"Menu fetch failed: {e}"}), 500

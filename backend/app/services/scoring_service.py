"""
Food Scoring Engine.

Ranks food items using a weighted scoring formula that balances
mood affinity, nutritional health, budget fit, and user rating.

Usage:
    from app.services.scoring_service import score_food_items

    results = score_food_items(
        food_items=[
            {"name": "Chicken Biryani", "price": 250, "calories": 600,
             "protein": 30, "rating": 4.5, "category": "biryani"},
            {"name": "Caesar Salad", "price": 180, "calories": 250,
             "protein": 20, "rating": 4.0, "category": "salad"},
        ],
        mood_data={"mood": "Stress", "intensity": 0.8, "risk_of_binge": 0.6},
        user_profile={"budget": 300},
    )
    # Returns items sorted by final_score (descending), each with score breakdown.

Example output:
    [
        {
            "name": "Chicken Biryani",
            "price": 250, "calories": 600, "protein": 30,
            "rating": 4.5, "category": "biryani",
            "scores": {
                "mood_score": 0.90,
                "health_score": 0.45,
                "budget_score": 0.17,
                "rating_score": 0.90,
                "final_score": 0.64
            }
        },
        ...
    ]
"""

# ─── Mood ↔ Category Affinity Matrix ─────────────────────────────
# Each mood maps to a dict of { category: affinity (0-1) }.
# Categories not listed default to a baseline affinity.

MOOD_CATEGORY_AFFINITY = {
    "Stress": {
        "comfort":  1.0,
        "biryani":  0.9,
        "dessert":  0.9,
        "pizza":    0.8,
        "burger":   0.8,
        "chinese":  0.7,
        "thali":    0.7,
        "salad":    0.3,
        "grilled":  0.3,
    },
    "Happy": {
        # Happy people enjoy everything — high baseline
        "dessert":  0.9,
        "pizza":    0.8,
        "biryani":  0.8,
        "salad":    0.7,
        "grilled":  0.7,
        "thali":    0.7,
        "comfort":  0.7,
        "chinese":  0.7,
        "burger":   0.7,
    },
    "Tired": {
        "comfort":  0.9,
        "biryani":  0.9,
        "thali":    0.8,
        "burger":   0.8,
        "pizza":    0.8,
        "chinese":  0.7,
        "dessert":  0.6,
        "salad":    0.3,
        "grilled":  0.4,
    },
    "Gym": {
        "grilled":  1.0,
        "salad":    0.9,
        "protein":  0.9,
        "thali":    0.6,
        "biryani":  0.4,
        "comfort":  0.2,
        "pizza":    0.2,
        "burger":   0.2,
        "dessert":  0.1,
    },
    "Lonely": {
        "comfort":  1.0,
        "biryani":  0.8,
        "pizza":    0.8,
        "thali":    0.7,
        "dessert":  0.7,
        "chinese":  0.7,
        "burger":   0.6,
        "salad":    0.3,
        "grilled":  0.3,
    },
    "Neutral": {
        # Even distribution — no strong preferences
    },
}

DEFAULT_AFFINITY = 0.5  # Fallback for unlisted categories

# ─── Scoring weights ─────────────────────────────────────────────

WEIGHT_MOOD   = 0.35
WEIGHT_HEALTH = 0.25
WEIGHT_BUDGET = 0.20
WEIGHT_RATING = 0.20


# ─── Sub-score calculators ────────────────────────────────────────

def _mood_score(category: str, mood: str, intensity: float) -> float:
    """How well does this food category match the user's current mood?

    Uses the affinity matrix, amplified by mood intensity.
    Higher intensity → the affinity gap matters more.

    Args:
        category:  Food category (lowercase).
        mood:      One of the valid mood strings.
        intensity: Mood intensity (0-1).

    Returns:
        Score between 0.0 and 1.0.
    """
    affinities = MOOD_CATEGORY_AFFINITY.get(mood, {})
    base_affinity = affinities.get(category.lower(), DEFAULT_AFFINITY)

    # Intensity amplifies the affinity signal:
    # At low intensity (→ 0), score drifts toward 0.5 (neutral).
    # At high intensity (→ 1), score matches the raw affinity.
    score = DEFAULT_AFFINITY + intensity * (base_affinity - DEFAULT_AFFINITY)
    return round(max(0.0, min(1.0, score)), 2)


def _health_score(calories: float, protein: float) -> float:
    """Nutritional healthiness score based on protein-to-calorie density.

    Rewards high-protein, moderate-calorie items.
    Ideal ratio target: ~0.05 (50g protein per 1000 cal).

    Args:
        calories: Total calories.
        protein:  Grams of protein.

    Returns:
        Score between 0.0 and 1.0.
    """
    if calories <= 0:
        return 0.5  # Unknown — neutral score

    protein_ratio = protein / calories
    ideal_ratio = 0.05  # ~50g protein per 1000 cal

    # Ratio score: how close to ideal (capped at 1.0)
    ratio_score = min(protein_ratio / ideal_ratio, 1.0)

    # Calorie penalty: very high calorie items get penalised
    # 0-400 cal: no penalty, 400-800: mild, 800+: heavy
    if calories <= 400:
        calorie_factor = 1.0
    elif calories <= 800:
        calorie_factor = 1.0 - 0.3 * ((calories - 400) / 400)
    else:
        calorie_factor = 0.7 - 0.3 * min((calories - 800) / 400, 1.0)

    score = 0.6 * ratio_score + 0.4 * calorie_factor
    return round(max(0.0, min(1.0, score)), 2)


def _budget_score(price: float, budget: float) -> float:
    """How affordable is this item relative to the user's budget?

    Items at or under budget score high; over-budget items drop off.

    Args:
        price:  Item price in rupees.
        budget: User's per-meal budget in rupees.

    Returns:
        Score between 0.0 and 1.0.
    """
    if budget <= 0:
        return 0.5  # No budget set — neutral

    score = 1.0 - (price / budget)
    return round(max(0.0, min(1.0, score)), 2)


def _rating_score(rating: float) -> float:
    """Normalise a 5-star rating to 0-1 scale.

    Args:
        rating: Restaurant/item rating (0-5).

    Returns:
        Score between 0.0 and 1.0.
    """
    return round(max(0.0, min(1.0, rating / 5.0)), 2)


# ─── Main scoring function ───────────────────────────────────────

def score_food_items(
    food_items: list[dict],
    mood_data: dict,
    user_profile: dict,
) -> list[dict]:
    """Score and rank food items based on mood, health, budget, and rating.

    Args:
        food_items: List of dicts, each with keys:
            name, price, calories, protein, rating, category.
        mood_data: Dict with keys: mood, intensity, risk_of_binge.
        user_profile: Dict with key: budget (per-meal budget in ₹).

    Returns:
        List of food item dicts sorted by final_score (highest first),
        each augmented with a 'scores' dict containing the breakdown.
    """
    mood = mood_data.get("mood", "Neutral")
    intensity = mood_data.get("intensity", 0.5)
    budget = user_profile.get("budget", 300)  # Default ₹300

    scored = []
    for item in food_items:
        ms = _mood_score(item.get("category", ""), mood, intensity)
        hs = _health_score(item.get("calories", 0), item.get("protein", 0))
        bs = _budget_score(item.get("price", 0), budget)
        rs = _rating_score(item.get("rating", 0))

        final = round(
            WEIGHT_MOOD * ms
            + WEIGHT_HEALTH * hs
            + WEIGHT_BUDGET * bs
            + WEIGHT_RATING * rs,
            2,
        )

        scored.append({
            **item,
            "scores": {
                "mood_score":   ms,
                "health_score": hs,
                "budget_score": bs,
                "rating_score": rs,
                "final_score":  final,
            },
        })

    # Sort by final_score descending
    scored.sort(key=lambda x: x["scores"]["final_score"], reverse=True)
    return scored

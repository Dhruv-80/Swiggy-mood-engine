"""
Behavioral Nudging Service.

Performs pre-order checks to detect risky eating patterns and returns
actionable warnings with alternative suggestions.

Checks:
1. Binge risk    — risk_of_binge > 0.7
2. Monthly spend — total this month exceeds configurable limit
3. Late night    — order placed between 11 PM and 5 AM (IST)
"""

import logging
import os
from datetime import datetime, timezone, timedelta

from sqlalchemy import func, extract

from app.database import db
from app.models.order import Order

logger = logging.getLogger(__name__)

# IST offset: UTC+5:30
IST = timezone(timedelta(hours=5, minutes=30))

# Configurable thresholds
BINGE_RISK_THRESHOLD = float(os.getenv("BINGE_RISK_THRESHOLD", "0.7"))
MONTHLY_SPEND_LIMIT = float(os.getenv("MONTHLY_SPEND_LIMIT", "5000"))
LATE_NIGHT_START = 23  # 11 PM IST
LATE_NIGHT_END = 5     # 5 AM IST


def check_nudges(
    mood_data: dict = None,
    user_id: int = None,
    order_value: float = 0,
) -> list[dict]:
    """Run all nudge checks and return triggered warnings.

    Args:
        mood_data:   Dict with mood, intensity, risk_of_binge (from mood analysis).
        user_id:     Optional user ID for spend-limit lookups.
        order_value: Value of the order about to be placed.

    Returns:
        List of warning dicts, each with type, reason, suggestion, severity.
        Empty list means no nudges triggered.
    """
    warnings = []

    # ── Check 1: Binge risk ───────────────────────────────────────
    if mood_data:
        binge_warning = _check_binge_risk(mood_data)
        if binge_warning:
            warnings.append(binge_warning)

    # ── Check 2: Monthly spend limit ─────────────────────────────
    spend_warning = _check_monthly_spend(user_id, order_value)
    if spend_warning:
        warnings.append(spend_warning)

    # ── Check 3: Late night ───────────────────────────────────────
    late_warning = _check_late_night()
    if late_warning:
        warnings.append(late_warning)

    if warnings:
        logger.info(f"Nudges triggered: {[w['type'] for w in warnings]}")

    return warnings


def _check_binge_risk(mood_data: dict) -> dict | None:
    """Check if binge eating risk exceeds threshold."""
    risk = mood_data.get("risk_of_binge", 0)
    if risk > BINGE_RISK_THRESHOLD:
        mood = mood_data.get("mood", "unknown")
        return {
            "type": "binge_risk",
            "reason": (
                f"Your binge risk is high ({risk:.2f}). "
                f"Emotional eating detected — mood: {mood}."
            ),
            "suggestion": (
                "Try a lighter option like a salad, grilled chicken, "
                "or a protein-rich meal instead of comfort food."
            ),
            "severity": "high" if risk > 0.85 else "medium",
        }
    return None


def _check_monthly_spend(user_id: int = None, order_value: float = 0) -> dict | None:
    """Check if monthly spending exceeds the limit."""
    current_spend = get_monthly_spend(user_id)
    projected = current_spend + order_value

    if projected > MONTHLY_SPEND_LIMIT:
        return {
            "type": "spend_limit",
            "reason": (
                f"This order (₹{order_value:.0f}) would bring your monthly "
                f"spend to ₹{projected:.0f}, exceeding your ₹{MONTHLY_SPEND_LIMIT:.0f} limit."
            ),
            "suggestion": (
                "Consider cooking at home or picking a budget-friendly "
                "option like a thali or combo meal under ₹150."
            ),
            "severity": "high" if projected > MONTHLY_SPEND_LIMIT * 1.2 else "medium",
        }
    return None


def _check_late_night() -> dict | None:
    """Check if current time is between 11 PM and 5 AM IST."""
    now_ist = datetime.now(IST)
    hour = now_ist.hour

    if hour >= LATE_NIGHT_START or hour < LATE_NIGHT_END:
        return {
            "type": "late_night",
            "reason": (
                f"It's {now_ist.strftime('%I:%M %p')} IST. "
                "Late-night eating can disrupt sleep and digestion."
            ),
            "suggestion": (
                "If you're hungry, try a light snack like fruit, yogurt, "
                "or warm soup instead of a heavy meal."
            ),
            "severity": "medium",
        }
    return None


def get_monthly_spend(user_id: int = None) -> float:
    """Sum all order values for the current calendar month.

    Args:
        user_id: Optional — filter to a specific user.

    Returns:
        Total spend this month in ₹.
    """
    now = datetime.now(timezone.utc)
    start_of_month = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)

    query = db.session.query(func.sum(Order.order_value)).filter(
        Order.timestamp >= start_of_month
    )

    if user_id:
        query = query.filter(Order.user_id == user_id)

    return query.scalar() or 0.0

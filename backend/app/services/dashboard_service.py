"""
Dashboard Analytics Service.

Computes mood frequency, average spend per mood, late-night order count,
and junk food ratio from stored data.
"""

from sqlalchemy import func

from app.database import db
from app.models.mood_log import MoodLog
from app.models.order import Order


def get_dashboard_data(user_id: int = None) -> dict:
    """Compute dashboard analytics.

    Args:
        user_id: Optional — filter data to a specific user.

    Returns:
        Dict with mood_frequency, avg_spend_per_mood,
        late_night_orders, junk_ratio.
    """
    return {
        "mood_frequency": _mood_frequency(user_id),
        "avg_spend_per_mood": _avg_spend_per_mood(user_id),
        "late_night_orders": _late_night_count(user_id),
        "junk_ratio": _junk_ratio(user_id),
        "total_mood_logs": _total_mood_logs(user_id),
        "total_orders": _total_orders(user_id),
    }


def _mood_frequency(user_id: int = None) -> dict:
    """Count how many times each mood was logged.

    Returns:
        { "Stress": 12, "Happy": 8, ... }
    """
    query = db.session.query(
        MoodLog.mood, func.count(MoodLog.id)
    ).group_by(MoodLog.mood)

    if user_id:
        query = query.filter(MoodLog.user_id == user_id)

    return {mood: count for mood, count in query.all()}


def _avg_spend_per_mood(user_id: int = None) -> dict:
    """Average order value grouped by mood.

    Joins orders with mood_logs to correlate spending with mood.

    Returns:
        { "Stress": 285.5, "Happy": 210.0, ... }
    """
    query = db.session.query(
        MoodLog.mood, func.avg(Order.order_value)
    ).join(
        Order, Order.mood_log_id == MoodLog.id
    ).group_by(MoodLog.mood)

    if user_id:
        query = query.filter(Order.user_id == user_id)

    return {mood: round(avg_val, 2) for mood, avg_val in query.all()}


def _late_night_count(user_id: int = None) -> int:
    """Count orders placed between 10 PM and 5 AM.

    Returns:
        Integer count of late-night orders.
    """
    query = db.session.query(func.count(Order.id)).filter(
        Order.is_late_night == True  # noqa: E712
    )

    if user_id:
        query = query.filter(Order.user_id == user_id)

    return query.scalar() or 0


def _junk_ratio(user_id: int = None) -> float:
    """Percentage of orders flagged as junk food.

    Returns:
        Float between 0.0 and 1.0 (e.g. 0.35 = 35% junk).
    """
    total = _total_orders(user_id)
    if total == 0:
        return 0.0

    junk_query = db.session.query(func.count(Order.id)).filter(
        Order.is_junk == True  # noqa: E712
    )
    if user_id:
        junk_query = junk_query.filter(Order.user_id == user_id)

    junk_count = junk_query.scalar() or 0
    return round(junk_count / total, 2)


def _total_mood_logs(user_id: int = None) -> int:
    """Total mood log entries."""
    query = db.session.query(func.count(MoodLog.id))
    if user_id:
        query = query.filter(MoodLog.user_id == user_id)
    return query.scalar() or 0


def _total_orders(user_id: int = None) -> int:
    """Total order entries."""
    query = db.session.query(func.count(Order.id))
    if user_id:
        query = query.filter(Order.user_id == user_id)
    return query.scalar() or 0

"""
Order model — stores food order records.
"""

from datetime import datetime, timezone

from app.database import db


class Order(db.Model):
    """Records a food order linked to a mood event."""

    __tablename__ = "orders"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    mood_log_id = db.Column(db.Integer, db.ForeignKey("mood_logs.id"), nullable=True)
    order_value = db.Column(db.Float, nullable=False, default=0.0)  # ₹
    items_json = db.Column(db.Text, nullable=True)                  # JSON string of items
    category = db.Column(db.String(50), nullable=True)              # Primary food category
    is_junk = db.Column(db.Boolean, default=False)                  # Junk food flag
    is_late_night = db.Column(db.Boolean, default=False)            # Ordered 10 PM – 5 AM
    timestamp = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "mood_log_id": self.mood_log_id,
            "order_value": self.order_value,
            "items_json": self.items_json,
            "category": self.category,
            "is_junk": self.is_junk,
            "is_late_night": self.is_late_night,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

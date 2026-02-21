"""
User model.
"""

from datetime import datetime, timezone

from app.database import db


class User(db.Model):
    """Represents an app user."""

    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(100), nullable=False, default="Anonymous")
    phone = db.Column(db.String(20), nullable=True)
    address_id = db.Column(db.String(50), nullable=True)
    created_at = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    mood_logs = db.relationship("MoodLog", backref="user", lazy="dynamic")
    orders = db.relationship("Order", backref="user", lazy="dynamic")

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "phone": self.phone,
            "address_id": self.address_id,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }

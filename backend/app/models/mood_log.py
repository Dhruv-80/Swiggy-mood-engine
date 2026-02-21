"""
MoodLog model — stores mood analysis results.
"""

from datetime import datetime, timezone

from app.database import db


class MoodLog(db.Model):
    """Records a mood classification event."""

    __tablename__ = "mood_logs"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=True)
    mood = db.Column(db.String(20), nullable=False)          # Stress, Happy, etc.
    intensity = db.Column(db.Float, nullable=False)           # 0.0 – 1.0
    risk_of_binge = db.Column(db.Float, nullable=False)       # 0.0 – 1.0
    input_text = db.Column(db.Text, nullable=True)            # Original user text
    timestamp = db.Column(
        db.DateTime, default=lambda: datetime.now(timezone.utc)
    )

    def to_dict(self):
        return {
            "id": self.id,
            "user_id": self.user_id,
            "mood": self.mood,
            "intensity": self.intensity,
            "risk_of_binge": self.risk_of_binge,
            "input_text": self.input_text,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
        }

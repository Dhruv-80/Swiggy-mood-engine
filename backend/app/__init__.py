"""
Application factory for the Swiggy Mood Engine backend.
Uses the factory pattern so the app can be created with different
configurations (dev, prod, testing) without import-time side effects.
"""

import os

from dotenv import load_dotenv
from flask import Flask
from flask_cors import CORS

from config import config_by_name


def create_app(config_name=None):
    """Create and configure the Flask application.

    Args:
        config_name: One of 'development', 'production', 'testing'.
                     Defaults to the FLASK_ENV environment variable,
                     falling back to 'development'.

    Returns:
        Configured Flask application instance.
    """

    # Load .env file (no-op if it doesn't exist)
    load_dotenv()

    if config_name is None:
        config_name = os.getenv("FLASK_ENV", "development")

    flask_app = Flask(__name__)
    flask_app.config.from_object(config_by_name[config_name])

    # --------------- Extensions ---------------
    CORS(flask_app)

    # Database
    from app.database import db
    db.init_app(flask_app)

    # Import models so SQLAlchemy registers the tables
    from app.models import User, MoodLog, Order  # noqa: F401

    # Create tables
    with flask_app.app_context():
        db.create_all()

    # --------------- Blueprints ---------------
    from app.routes.health import health_bp
    from app.routes.mood import mood_bp
    from app.routes.scoring import scoring_bp
    from app.routes.recommend import recommend_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.nudge import nudge_bp
    from app.routes.auth import auth_bp

    flask_app.register_blueprint(health_bp)
    flask_app.register_blueprint(mood_bp)
    flask_app.register_blueprint(scoring_bp)
    flask_app.register_blueprint(recommend_bp)
    flask_app.register_blueprint(dashboard_bp)
    flask_app.register_blueprint(nudge_bp)
    flask_app.register_blueprint(auth_bp)

    return flask_app

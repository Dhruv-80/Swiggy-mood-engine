"""
Configuration classes for the Swiggy Mood Engine backend.
Loads settings from environment variables with sensible defaults.
"""

import os


class Config:
    """Base configuration."""

    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    DEBUG = False
    TESTING = False

    # Database
    basedir = os.path.abspath(os.path.dirname(__file__))
    SQLALCHEMY_DATABASE_URI = os.getenv(
        "DATABASE_URL",
        "sqlite:///" + os.path.join(basedir, "mood_engine.db"),
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # LLM provider settings
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "gemini")  # "openai" or "gemini"
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")

    # MCP proxy settings
    MCP_PROXY_URL = os.getenv("MCP_PROXY_URL", "http://localhost:3000")
    MCP_TIMEOUT = int(os.getenv("MCP_TIMEOUT", "30"))

    # Nudge thresholds
    MONTHLY_SPEND_LIMIT = float(os.getenv("MONTHLY_SPEND_LIMIT", "5000"))


class DevelopmentConfig(Config):
    """Development configuration."""

    DEBUG = True
    ENV = "development"


class ProductionConfig(Config):
    """Production configuration."""

    DEBUG = False
    ENV = "production"


class TestingConfig(Config):
    """Testing configuration."""

    TESTING = True
    DEBUG = True
    ENV = "testing"


# Map environment names to config classes
config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "testing": TestingConfig,
}

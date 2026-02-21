"""
Entry point for the Swiggy Mood Engine backend.

Usage:
    python run.py
"""

import os

from app import create_app

config_name = os.getenv("FLASK_ENV", "development")
app = create_app(config_name)

if __name__ == "__main__":
    port = int(os.getenv("PORT", 5001))
    app.run(host="0.0.0.0", port=port)

"""
Shared SQLAlchemy database instance.

Imported by models and initialised in the app factory (app/__init__.py).
"""

from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

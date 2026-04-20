"""Initialisation helpers — provides DB connection, logger, and table creation."""
import logging
import os
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

db = SQLAlchemy()


def _build_database_uri() -> str:
    """Construct DB URI from .env variables."""
    engine = os.getenv("DB_ENGINE", "sqlite")
    if engine == "sqlite":
        name = os.getenv("DB_NAME", "network.db")
        return f"sqlite:///{name}"
    host = os.getenv("DB_HOST", "localhost")
    port = os.getenv("DB_PORT", "5432")
    user = os.getenv("DB_USER", "postgres")
    password = os.getenv("DB_PASSWORD", "")
    name = os.getenv("DB_NAME", "network")
    return f"{engine}://{user}:{password}@{host}:{port}/{name}"


def get_db_connection(app):
    """Bind SQLAlchemy to the Flask app and return the db instance."""
    if "SQLALCHEMY_DATABASE_URI" not in app.config:
        app.config["SQLALCHEMY_DATABASE_URI"] = _build_database_uri()
    app.config.setdefault("SQLALCHEMY_TRACK_MODIFICATIONS", False)
    db.init_app(app)
    return db


def get_logger(name: str = "network_service") -> logging.Logger:
    """Create and return a configured logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        handler.setFormatter(logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s: %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        ))
        logger.addHandler(handler)
    logger.setLevel(os.getenv("LOG_LEVEL", "INFO").upper())
    return logger


def create_tables(app):
    """Create all tables in the database if they don't exist."""
    with app.app_context():
        import app.models  # noqa: F401 — registers models with SQLAlchemy
        db.create_all()

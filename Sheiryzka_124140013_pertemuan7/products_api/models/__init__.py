import os
import re
from pathlib import Path

import zope.sqlalchemy
from dotenv import load_dotenv
from sqlalchemy import engine_from_config
from sqlalchemy.engine import URL
from sqlalchemy.orm import configure_mappers, sessionmaker

from .category import Category
from .product import Product
from .meta import Base

configure_mappers()


def get_database_url() -> str:
    """Build a safely escaped PostgreSQL URL from the project .env file."""
    project_root = Path(__file__).resolve().parents[2]
    load_dotenv(project_root / ".env")
    schema = os.getenv("DB_SCHEMA", "public")
    if not re.fullmatch(r"[a-z_][a-z0-9_]*", schema):
        raise ValueError("DB_SCHEMA must be a simple lowercase PostgreSQL schema name")
    query = {} if schema == "public" else {"options": f"-c search_path={schema},public"}
    url = URL.create(
        drivername="postgresql+psycopg2",
        username=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "postgres"),
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        database=os.getenv("DB_NAME", "products_api_db"),
        query=query,
    )
    return url.render_as_string(hide_password=False)


def get_engine(settings, prefix="sqlalchemy."):
    return engine_from_config(settings, prefix)


def get_session_factory(engine):
    return sessionmaker(bind=engine, expire_on_commit=False)


def get_tm_session(session_factory, transaction_manager):
    dbsession = session_factory()
    zope.sqlalchemy.register(dbsession, transaction_manager=transaction_manager)
    return dbsession


def includeme(config):
    settings = config.get_settings()
    settings["tm.manager_hook"] = "pyramid_tm.explicit_manager"
    engine = settings.get("dbengine") or get_engine(settings)
    session_factory = get_session_factory(engine)
    config.registry["dbsession_factory"] = session_factory
    config.add_request_method(
        lambda request: get_tm_session(session_factory, request.tm),
        "dbsession",
        reify=True,
    )


__all__ = ["Base", "Category", "Product", "get_database_url"]

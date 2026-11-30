from logging.config import fileConfig
import os

from alembic import context
from sqlalchemy import engine_from_config, pool

from products_api.models import Base, get_database_url


config = context.config
if config.config_file_name is not None and config.get_section("loggers"):
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def _is_testing_database():
    filename = os.path.basename(config.config_file_name or "")
    settings = config.get_section(config.config_ini_section) or {}
    url = str(settings.get("sqlalchemy.url", ""))
    return filename == "testing.ini" or ":memory:" in url or url.startswith("sqlite:")


def run_migrations_offline():
    settings = config.get_section(config.config_ini_section) or {}
    url = settings.get("sqlalchemy.url") if _is_testing_database() else get_database_url()
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
        version_table="products_api_alembic_version",
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online():
    section = config.get_section(config.config_ini_section) or {}
    section["sqlalchemy.url"] = (
        section.get("sqlalchemy.url") if _is_testing_database() else get_database_url()
    )
    connectable = engine_from_config(
        section,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    with connectable.connect() as connection:
        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
            version_table="products_api_alembic_version",
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

"""alembic environment: migrates the database named by booking settings."""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import Connection

from booking.core.settings import Settings
from booking.db import models  # noqa: F401  (registers tables on Base.metadata)
from booking.db.base import Base
from booking.db.session import build_engine

config = context.config
if config.config_file_name is not None and config.attributes.get("configure_logger", True):
    fileConfig(config.config_file_name, disable_existing_loggers=False)

target_metadata = Base.metadata


def database_url() -> str:
    # an explicit url (tests, ci) wins over the environment
    return config.get_main_option("sqlalchemy.url") or Settings().database_url


def configure(connection: Connection | None = None, url: str | None = None) -> None:
    context.configure(
        connection=connection,
        url=url,
        target_metadata=target_metadata,
        # sqlite cannot alter tables in place; batch mode recreates them when needed
        render_as_batch=True,
        compare_type=True,
        literal_binds=connection is None,
    )


def run_migrations_offline() -> None:
    configure(url=database_url())
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    engine = build_engine(database_url())
    with engine.connect() as connection:
        configure(connection=connection)
        with context.begin_transaction():
            context.run_migrations()
    engine.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

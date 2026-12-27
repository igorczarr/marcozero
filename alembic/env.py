from logging.config import fileConfig


from alembic import context

# this is the Alembic Config object, which provides
# access to the values within the .ini file in use.
config = context.config

# Interpret the config file for Python logging.
# This line sets up loggers basically.
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

from database.models import Base
import database.research_core_models  # noqa: F401
import database.research_core_decision_models  # noqa: F401
import database.pemee_models  # noqa: F401
target_metadata = Base.metadata

# other values from the config, defined by the needs of env.py,
# can be acquired:
# my_important_option = config.get_main_option("my_important_option")
# ... etc.


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode.

    This configures the context with just a URL
    and not an Engine, though an Engine is acceptable
    here as well.  By skipping the Engine creation
    we don't even need a DBAPI to be available.

    Calls to context.execute() here emit the given string to the
    script output.

    """
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def _ensure_postgres_version_num_width(connection) -> None:
    """Alarga alembic_version.version_num para suportar revisões > 32 chars no PostgreSQL."""
    if connection.dialect.name != "postgresql":
        return
    from sqlalchemy import inspect, text

    insp = inspect(connection)
    if "alembic_version" not in insp.get_table_names():
        return
    cols = {c["name"]: c for c in insp.get_columns("alembic_version")}
    vcol = cols.get("version_num")
    length = getattr(vcol["type"], "length", None) if vcol else None
    if length is not None and length < 128:
        connection.execute(text("ALTER TABLE alembic_version ALTER COLUMN version_num TYPE VARCHAR(128)"))
        connection.commit()
    elif connection.in_transaction():
        # Encerra transação implícita (autobegin) aberta por `inspect(connection)` no SQLAlchemy 2.0
        connection.commit()


def run_migrations_online() -> None:
    """Run migrations in 'online' mode.

    In this scenario we need to create an Engine
    and associate a connection with the context.

    """
    from database.connection import engine as connectable

    with connectable.connect() as connection:
        _ensure_postgres_version_num_width(connection)
        context.configure(
            connection=connection, target_metadata=target_metadata
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

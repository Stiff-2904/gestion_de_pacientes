from logging.config import fileConfig

import django
import os
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from sqlalchemy import pool
from alembic import context

config = context.config

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

from radiografias.core.database import Base, engine as db_engine
from radiografias.models.paciente import Paciente
from radiografias.models.usuario import Usuario
target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = str(db_engine.url)  # usa la URL real de Django
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )
    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    with db_engine.connect() as connection:  # usa el engine real de Django
        context.configure(
            connection=connection,
            target_metadata=target_metadata
        )
        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()
"""Alembic 读取应用的模型和连接配置，供 upgrade、check 及 revision 使用。"""

from alembic import context
from app import models
from app.database import Base, engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()

"""创建 SQLAlchemy 连接池和请求会话，由路由依赖、数据模型及脚本使用。"""

from datetime import datetime, timezone, timedelta

from sqlalchemy import create_engine, MetaData
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.config import settings

engine = create_engine(settings.url(), pool_pre_ping=True)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    """所有表共用的元数据，显式指定 InnoDB 外键的命名规则。"""

    metadata = MetaData(naming_convention={"fk": "fk_%(table_name)s_%(column_0_name)s",
                                          "ix": "ix_%(table_name)s_%(column_0_name)s"})


def now() -> datetime:
    """以北京时间存储无时区的 MySQL DATETIME，截止日期也遵循同一时区。"""
    return datetime.now(timezone(timedelta(hours=8))).replace(tzinfo=None)


def get_db():
    """每个请求使用一个会话。关闭时自动回滚尚未提交的工作。"""
    with SessionLocal() as db:
        yield db

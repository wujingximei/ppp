"""注册用户并创建会话，依赖密码工具及 SQLAlchemy，由认证路由调用。"""

import secrets
from datetime import timedelta

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.database import now
from app.models import User, LoginSession
from app.schemas.user import Register, Login
from app.security import digest, matches, hasher, LIFETIME


def register(db: Session, data: Register) -> User:
    """把密码哈希后写入用户表，由唯一索引处理并发注册。"""
    user = User(username=data.username, nickname=data.nickname, password_hash=hasher.hash(data.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(409, "用户名已存在")
    return user


def login(db: Session, data: Login) -> tuple[User, str]:
    """验证账号密码，数据库只存令牌摘要，原始值交给浏览器。"""
    user = db.scalar(select(User).where(User.username == data.username))
    if not user or not matches(user.password_hash, data.password):
        raise HTTPException(401, "用户名或密码错误")
    token = secrets.token_urlsafe(32)
    db.add(LoginSession(user_id=user.id, token_hash=digest(token),
                        expires_at=now() + timedelta(seconds=LIFETIME)))
    db.commit()
    return user, token

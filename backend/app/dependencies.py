"""从 Cookie 查找当前用户，依赖 get_db 和登录会话表，由需登录的路由调用。"""

from typing import Annotated
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db, now
from app.models import User, LoginSession
from app.security import COOKIE, digest

Db = Annotated[Session, Depends(get_db)]


def get_current_user(request: Request, db: Db) -> User:
    """按令牌摘要和过期时间查用户，拒绝缺失或失效的会话。"""
    token = request.cookies.get(COOKIE, "")
    statement = select(User).join(LoginSession).where(
        LoginSession.token_hash == digest(token), LoginSession.expires_at > now()
    )
    user = db.scalar(statement)
    if not user:
        raise HTTPException(401, "请先登录或重新登录")
    return user


Current = Annotated[User, Depends(get_current_user)]

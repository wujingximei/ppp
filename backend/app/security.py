"""封装密码与随机令牌的哈希，依赖 Argon2 和 hashlib，供认证服务、依赖和演示脚本使用。"""

from hashlib import sha256
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError

hasher = PasswordHasher()
COOKIE = "taskflow_session"
LIFETIME = 8 * 3600


def matches(encoded: str, password: str) -> bool:
    """Argon2 用异常表示密码不匹配，转换为业务层易读的布尔值。"""
    try:
        return hasher.verify(encoded, password)
    except VerifyMismatchError:
        return False


def digest(token: str) -> str:
    """随机令牌熵足够高，使用 SHA-256 生成可索引的会话摘要。"""
    return sha256(token.encode()).hexdigest()

"""用户输入与公开字段，依赖 Pydantic，供注册、登录和个人资料路由使用。"""

from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints

Username = Annotated[str, StringConstraints(strip_whitespace=True, pattern=r"^[a-zA-Z0-9_]{3,32}$")]


class Login(BaseModel):
    """用户名和原始密码，密码不自动去除空格。"""

    username: Username
    password: str = Field(min_length=8, max_length=128)


class Profile(BaseModel):
    """允许用户修改的昵称。"""

    nickname: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=40)]


class Register(Login, Profile):
    """注册时同时需要账号、昵称和密码。"""


class UserOut(Profile):
    """公开资料，只允许这三个字段返回给浏览器。"""

    id: int
    username: str

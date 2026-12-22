"""定义项目接口字段，依赖 Pydantic 和用户名规则，供项目路由使用。"""

from typing import Annotated
from pydantic import BaseModel, Field, StringConstraints
from app.schemas.user import Username


class ProjectForm(BaseModel):
    """项目名称及介绍。"""

    name: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    description: str = Field(default="", max_length=500)


class AddMember(BaseModel):
    """通过准确的账号添加成员。"""

    username: Username

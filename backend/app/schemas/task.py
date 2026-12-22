"""约束任务字段，依赖 Pydantic，由任务接口和业务层使用。"""

from datetime import date, datetime
from typing import Annotated, Literal
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, field_validator

Status = Literal["todo", "doing", "done"]
Priority = Literal["low", "medium", "high"]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=120)]


class TaskCreate(BaseModel):
    """创建时必须有标题，其余字段有默认值。"""

    model_config = ConfigDict(extra="forbid")
    title: Title
    description: str = Field(default="", max_length=2000)
    status: Status = "todo"
    priority: Priority = "medium"
    due_date: date | None = None
    assignee_id: int | None = None


class TaskPatch(TaskCreate):
    """修改时允许省略标题，显式 null 只用于取消日期和分配。"""

    title: Title | None = None

    @field_validator("title")
    @classmethod
    def require_title(cls, value):
        """省略字段时不执行校验，主动清空标题时拒绝请求。"""
        if value is None:
            raise ValueError("标题不能为空")
        return value


class TaskOut(TaskCreate):
    """返回任务的业务字段和系统生成的标识。"""

    model_config = ConfigDict(from_attributes=True)
    id: int
    project_id: int
    creator_id: int
    created_at: datetime

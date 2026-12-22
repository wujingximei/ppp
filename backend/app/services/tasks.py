"""任务查询、权限与变更历史，依赖 SQLAlchemy 和成员关系，由任务路由调用。"""

from fastapi import HTTPException
from sqlalchemy import select, func
from sqlalchemy.orm import Session

from app.models import Task, TaskLog, Member, User
from app.permissions import require_member
from app.schemas.task import TaskCreate, TaskPatch


def search(db: Session, project_id: int, q: str, status: str | None, priority: str | None,
           assignee_id: int | None, page: int, size: int):
    """列表和总数共用过滤条件，按 ID 倒序使分页稳定。"""
    filters = [Task.project_id == project_id]
    if q:
        filters.append(Task.title.contains(q, autoescape=True))
    if status:
        filters.append(Task.status == status)
    if priority:
        filters.append(Task.priority == priority)
    if assignee_id:
        filters.append(Task.assignee_id == assignee_id)

    total = db.scalar(select(func.count(Task.id)).where(*filters))
    query = select(Task).where(*filters).order_by(Task.id.desc())
    items = db.scalars(query.offset((page - 1) * size).limit(size)).all()
    return {"items": items, "total": total}


def create_task(db: Session, project_id: int, data: TaskCreate, user_id: int) -> Task:
    """用一个事务保存任务与第一条历史。"""
    require_member(db, project_id, user_id)
    if data.assignee_id is not None:
        require_member(db, project_id, data.assignee_id)

    task = Task(project_id=project_id, creator_id=user_id, **data.model_dump())
    db.add(task)
    db.flush()  # 取得 MySQL 自增 ID，事务此时仍可回滚。
    db.add(TaskLog(task_id=task.id, user_id=user_id, action="create"))
    db.commit()
    return task


def edit_task(db: Session, task: Task, user_id: int, data: TaskPatch) -> Task:
    """仅更新本次提交的字段，记录状态和负责人变化。"""
    member = require_member(db, task.project_id, user_id)
    if member.role != "owner" and user_id not in (task.creator_id, task.assignee_id):
        raise HTTPException(403, "仅项目负责人、创建者或任务负责人可以修改")
    if data.assignee_id is not None:
        require_member(db, task.project_id, data.assignee_id)

    for field, value in data.model_dump(exclude_unset=True).items():
        old = getattr(task, field)
        if field in ("status", "assignee_id") and old != value:
            db.add(TaskLog(task_id=task.id, user_id=user_id, action=field,
                           old_value=str(old) if old is not None else None,
                           new_value=str(value) if value is not None else None))
        setattr(task, field, value)
    db.commit()
    return task

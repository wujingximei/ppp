"""检查项目角色和任务可见性，依赖项目成员表，供任务、评论、项目和统计接口使用。"""

from fastapi import HTTPException
from sqlalchemy.orm import Session
from app.models import Member, Task


def require_member(db: Session, project_id: int, user_id: int) -> Member:
    """只允许成员访问项目，也用于核实分配对象。"""
    member = db.get(Member, (project_id, user_id))
    if not member:
        raise HTTPException(403, "用户不属于该项目")
    return member


def require_owner(db: Session, project_id: int, user_id: int):
    """限制只有项目负责人可以管理项目和成员。"""
    if require_member(db, project_id, user_id).role != "owner":
        raise HTTPException(403, "只有项目负责人可以操作")


def visible_task(db: Session, task_id: int, user_id: int) -> Task:
    """先找到任务，再按任务实际所属的项目检查权限。"""
    task = db.get(Task, task_id)
    if not task:
        raise HTTPException(404, "任务不存在")
    require_member(db, task.project_id, user_id)
    return task

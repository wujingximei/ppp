"""管理项目成员关系，依赖用户、项目和任务表，由项目路由调用。"""

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import Project, Member, Task, User
from app.schemas.project import ProjectForm


def create_project(db: Session, data: ProjectForm, user_id: int) -> Project:
    """项目与负责人关系必须同时保存。"""
    project = Project(**data.model_dump())
    db.add(project)
    db.flush()
    db.add(Member(project_id=project.id, user_id=user_id, role="owner"))
    db.commit()
    return project


def add_member(db: Session, project_id: int, username: str):
    """按用户名找到已注册账号并加入当前项目。"""
    user = db.scalar(select(User).where(User.username == username))
    if not user:
        raise HTTPException(404, "找不到该账号，请先注册")
    if db.get(Member, (project_id, user.id)):
        raise HTTPException(409, "已经是项目成员")
    db.add(Member(project_id=project_id, user_id=user.id, role="member"))
    db.commit()


def remove_member(db: Session, project_id: int, user_id: int):
    """移除前先要求转交该成员的全部任务，保留历史作者。"""
    member = db.get(Member, (project_id, user_id))
    if not member:
        raise HTTPException(404, "成员不存在")
    if member.role == "owner":
        raise HTTPException(409, "不能移除项目负责人")
    assigned = select(Task.id).where(Task.project_id == project_id, Task.assignee_id == user_id)
    if db.scalar(assigned):
        raise HTTPException(409, "请先转交或取消该成员负责的所有任务")
    db.delete(member)
    db.commit()

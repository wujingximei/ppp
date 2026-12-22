"""由统计接口调用，使用 MySQL 分组查询计算任务状态、逾期数量和分配情况。"""

from sqlalchemy import select, func
from sqlalchemy.orm import Session
from app.database import now
from app.models import Task, User


def summarize(db: Session, project_id: int) -> dict:
    """逾期只计算北京时间今天之前且尚未完成的任务。"""
    in_project = Task.project_id == project_id
    states = select(Task.status, func.count()).where(in_project).group_by(Task.status)
    counts = {"todo": 0, "doing": 0, "done": 0}
    counts.update(db.execute(states).all())

    overdue = select(func.count(Task.id)).where(in_project, Task.status != "done",
                                                Task.due_date < now().date())
    people = (select(User.username, User.nickname, func.count(Task.id))
              .select_from(Task).outerjoin(User, Task.assignee_id == User.id)
              .where(in_project).group_by(User.username, User.nickname).order_by(func.count(Task.id).desc()))
    distribution = [{"name": f"{name} (@{account})" if account else "未分配", "value": count}
                    for account, name, count in db.execute(people)]
    return {"total": sum(counts.values()), "states": counts, "overdue": db.scalar(overdue),
            "people": distribution}

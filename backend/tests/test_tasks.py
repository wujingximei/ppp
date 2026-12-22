"""任务测试，依赖真实 MySQL 和测试事务，由 pytest 执行。"""

import pytest
from sqlalchemy import func, select, event
from app.models import Task, TaskLog
from app.services.tasks import create_task
from app.schemas.task import TaskCreate


def test_patch(client, task):
    """只改状态不会清空标题，非法状态和空标题都被拒绝。"""
    path = f"/api/tasks/{task}"
    assert client.patch(path, json={"status": "doing"}).json()["title"] == "演示"
    assert client.patch(path, json={"status": "other"}).status_code == 422
    assert client.patch(path, json={"title": None}).status_code == 422
    assert client.patch(path, json={"assignee_id": 9999999}).status_code == 403
    assert len(client.get(path + "/logs").json()) == 2
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404


def test_search(client, task, project):
    """验证分页和包含百分号的字面搜索。"""
    path = f"/api/projects/{project}/tasks"
    client.post(path, json={"title": "进度 50%"})
    assert client.get(path, params={"q": "%"}).json()["total"] == 1
    assert client.get(path + "?page=2&size=1").json()["items"][0]["id"] == task


def test_private(client, task, account):
    """猜到任务 ID 也无法读取其他项目。"""
    account("outsider")
    assert client.get(f"/api/tasks/{task}").status_code == 403


def test_rollback(db, project, client):
    """模拟历史写入失败，确认已经 flush 的任务不会残留。"""
    def fail(mapper, connection, target):
        """在写操作历史前模拟故障。"""
        raise RuntimeError("模拟历史写入失败")

    uid = client.get("/api/users/me").json()["id"]
    event.listen(TaskLog, "before_insert", fail)
    try:
        with pytest.raises(RuntimeError):
            create_task(db, project, TaskCreate(title="未提交"), uid)
        db.rollback()
    finally:
        event.remove(TaskLog, "before_insert", fail)
    assert db.scalar(select(func.count(Task.id)).where(Task.project_id == project)) == 0

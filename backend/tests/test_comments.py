"""评论测试，依赖任务用例和 MySQL 外键，由 pytest 执行。"""

from app.models import Comment


def test_comment(client, task, db):
    """发表与删除评论，再核实删任务时的级联删除。"""
    path = f"/api/tasks/{task}/comments"
    first = client.post(path, json={"content": "第一条"}).json()
    assert len(client.get(path).json()) == 1
    assert client.delete(f"/api/comments/{first['id']}").status_code == 204
    last = client.post(path, json={"content": "第二条"}).json()
    assert client.delete(f"/api/tasks/{task}").status_code == 204
    db.expire_all()  # 外键在数据库内删除记录，刷新会话的对象缓存后再查。
    assert db.get(Comment, last["id"]) is None


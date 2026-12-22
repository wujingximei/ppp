"""统计测试，依赖项目接口和 MySQL 分组查询，由 pytest 执行。"""


def test_stats(client, project):
    """已完成的任务不再计入逾期。"""
    path = f"/api/projects/{project}"
    task = client.post(path + "/tasks", json={"title": "旧任务", "due_date": "2000-01-01"}).json()
    assert client.get(path + "/statistics").json()["overdue"] == 1
    client.patch(f"/api/tasks/{task['id']}", json={"status": "done"})
    stats = client.get(path + "/statistics").json()
    assert stats["overdue"] == 0 and stats["states"]["done"] == 1

"""组合权限测试。依赖三个虚拟用户、任务和项目夹具，由 pytest 在测试库执行。"""


def login(client, username):
    """切回已经注册的用户。"""
    data = {"username": username, "password": "Practice123!"}
    assert client.post("/api/auth/login", json=data).status_code == 200


def test_assignee_is_not_owner(client, project, task, account):
    """任务执行者可以编辑但不能删除，未参与任务的项目成员只能查看和评论。"""
    bob = account("bob")
    account("claire")
    login(client, "alice")
    members = f"/api/projects/{project}/members"
    path = f"/api/tasks/{task}"
    for name in ["bob", "claire"]:
        assert client.post(members, json={"username": name}).status_code == 204
    assert client.patch(path, json={"assignee_id": bob}).status_code == 200
    assert client.delete(f"{members}/{bob}").status_code == 409
    login(client, "bob")
    assert client.patch(path, json={"status": "done"}).status_code == 200
    assert client.delete(path).status_code == 403
    comment = client.post(path + "/comments", json={"content": "完成了"}).json()
    login(client, "claire")
    assert client.get(path).status_code == 200
    assert client.patch(path, json={"title": "越权"}).status_code == 403
    assert client.delete(f"/api/comments/{comment['id']}").status_code == 403
    login(client, "alice")
    assert client.patch(path, json={"assignee_id": None}).status_code == 200
    assert client.delete(f"{members}/{bob}").status_code == 204
    login(client, "bob")
    assert client.get(path).status_code == 403

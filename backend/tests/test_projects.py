"""项目角色测试，依赖测试项目，由 pytest 执行。"""


def test_invite(client, project, account):
    """普通成员能查看项目，但不能管理成员。"""
    path = f"/api/projects/{project}"
    bob = account("bob")
    assert client.get(path).status_code == 403
    assert client.get("/api/projects").json() == []
    client.post("/api/auth/login", json={"username": "alice", "password": "Practice123!"})
    assert client.post(path + "/members", json={"username": "bob"}).status_code == 204
    assert client.post(path + "/members", json={"username": "bob"}).status_code == 409
    client.post("/api/auth/login", json={"username": "bob", "password": "Practice123!"})
    assert client.get(path).json()["role"] == "member"
    assert client.delete(f"{path}/members/{bob}").status_code == 403
    assert client.patch(path, json={"name": "改名"}).status_code == 403


def test_owner(client, project):
    """项目负责人不能移除自己。"""
    uid = client.get("/api/users/me").json()["id"]
    assert client.delete(f"/api/projects/{project}/members/{uid}").status_code == 409

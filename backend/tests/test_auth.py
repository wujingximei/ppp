"""认证测试，依赖 client 和 account，由 pytest 执行。"""


def test_login_logout(client, account):
    """退出后原会话不能继续读取资料。"""
    assert client.get("/api/users/me").status_code == 401
    account("alice")
    me = client.patch("/api/users/me", json={"nickname": "测试者"}).json()
    assert me["nickname"] == "测试者" and "password_hash" not in me
    assert client.post("/api/auth/logout").status_code == 204
    assert client.get("/api/users/me").status_code == 401


def test_bad_login(client, account):
    """区分重复账号、密码错误和参数错误。"""
    account("alice")
    data = {"username": "alice", "password": "incorrect", "nickname": "A"}
    assert client.post("/api/auth/register", json=data).status_code == 409
    assert client.post("/api/auth/login", json=data).status_code == 401
    assert client.post("/api/auth/register", json={}).status_code == 422


def test_cross_site(client):
    """浏览器跨站写请求应被拦截。"""
    assert client.post("/api/auth/logout", headers={"sec-fetch-site": "cross-site"}).status_code == 403

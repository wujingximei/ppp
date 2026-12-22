"""pytest 使用专用 MySQL 测试库，依赖 FastAPI 的依赖覆盖和 SQLAlchemy 外层事务。"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from app.config import settings
from app.database import Base, get_db
from app.main import app


@pytest.fixture(scope="session")
def engine():
    """测试专用表只建一次，不删除表或清空任何库。"""
    test_engine = create_engine(settings.url("taskflow_test"))
    Base.metadata.create_all(test_engine)
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def db(engine):
    """保存点允许业务代码正常 commit，每个用例结束统一回滚外层事务。"""
    with engine.connect() as connection:
        outer = connection.begin()
        with Session(connection, expire_on_commit=False, join_transaction_mode="create_savepoint") as session:
            yield session
        outer.rollback()


@pytest.fixture
def client(db):
    """使测试请求使用当前测试事务。"""
    def override():
        """提供绑定测试库的会话。"""
        return db

    app.dependency_overrides[get_db] = override
    with TestClient(app) as browser:
        yield browser
    app.dependency_overrides.clear()


@pytest.fixture
def account(client):
    """提供注册并登录的快捷操作。"""
    def sign_in(name):
        """切换到一个新建的测试用户。"""
        data = {"username": name, "password": "Practice123!"}
        assert client.post("/api/auth/register", json={**data, "nickname": name}).status_code == 201
        return client.post("/api/auth/login", json=data).json()["id"]

    return sign_in


@pytest.fixture
def project(client, account):
    """创建由 alice 管理的项目。"""
    account("alice")
    return client.post("/api/projects", json={"name": "测试项目"}).json()["id"]


@pytest.fixture
def task(client, project):
    """为评论和权限测试创建任务。"""
    return client.post(f"/api/projects/{project}/tasks", json={"title": "演示"}).json()["id"]

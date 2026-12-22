"""从项目 .env 读取 MySQL 与 Cookie 配置，供数据库模块、迁移和登录接口使用。"""

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict
from sqlalchemy import URL


class Settings(BaseSettings):
    """只读取应用需要的设置，不使用管理员账号。"""

    model_config = SettingsConfigDict(env_file=Path(__file__).resolve().parents[2] / ".env", extra="ignore")
    mysql_host: str = "127.0.0.1"
    mysql_port: int = 33471
    mysql_user: str = "taskflow"
    mysql_password: str
    cookie_secure: bool = False

    def url(self, database: str = "taskflow_learning") -> URL:
        """分字段创建连接地址，密码中的特殊字符不参与 URL 解析。"""
        return URL.create("mysql+pymysql", self.mysql_user, self.mysql_password,
                          self.mysql_host, self.mysql_port, database, query={"charset": "utf8mb4"})


settings = Settings()

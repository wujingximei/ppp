"""管理 Windows 教学实例。依赖本机 MySQL 8 和 PyMySQL，由 VS Code 或终端调用，数据只放 .local。"""

import secrets
import shutil
import subprocess
import sys
import time
from pathlib import Path

import pymysql
from dotenv import dotenv_values

ROOT = Path(__file__).resolve().parents[1]
HOME = ROOT / ".local"
DATA = HOME / "mysql"
PID = HOME / "mysql.pid"
ENV = ROOT / ".env"
INIT = HOME / "bootstrap.sql"


def configure():
    """生成仅本项目使用的随机密码，保留已有配置。"""
    if not ENV.exists():
        sample = (ROOT / ".env.example").read_text(encoding="utf8")
        sample = sample.replace("replace_with_random_password", secrets.token_hex(20))
        sample = sample.replace("replace_with_another_password", secrets.token_hex(24))
        ENV.write_text(sample, encoding="utf8")
    return dotenv_values(ENV)


def prepare(config):
    """在空目录初始化数据文件，首次启动时让服务器自己设置密码和授权。"""
    HOME.mkdir(exist_ok=True)
    if DATA.exists():
        return
    root = config["MYSQL_ROOT_PASSWORD"]
    password = config["MYSQL_PASSWORD"]
    if not root.isalnum() or not password.isalnum() or config["MYSQL_USER"] != "taskflow":
        sys.exit("本地助手使用 taskflow 账号和字母数字密码，请用 config 命令生成配置。")
    subprocess.run([shutil.which("mysqld"), "--no-defaults", "--initialize-insecure",
                    f"--datadir={DATA}", "--console"], check=True)
    INIT.write_text(f"""ALTER USER 'root'@'localhost' IDENTIFIED BY '{root}';
CREATE DATABASE taskflow_learning CHARACTER SET utf8mb4;
CREATE DATABASE taskflow_test CHARACTER SET utf8mb4;
CREATE USER 'taskflow'@'127.0.0.1' IDENTIFIED BY '{password}';
GRANT ALL ON `taskflow\\_learning`.* TO 'taskflow'@'127.0.0.1';
GRANT ALL ON `taskflow\\_test`.* TO 'taskflow'@'127.0.0.1';
""", encoding="ascii")


def connect(config, admin=False):
    """连接回环端口，验证服务器的数据目录确实属于本项目。"""
    connection = pymysql.connect(host="127.0.0.1", port=int(config["MYSQL_PORT"]),
                                 user="root" if admin else "taskflow", connect_timeout=2,
                                 password=config["MYSQL_ROOT_PASSWORD" if admin else "MYSQL_PASSWORD"])
    with connection.cursor() as cursor:
        cursor.execute("SELECT @@datadir")
        if Path(cursor.fetchone()[0]).resolve() != DATA.resolve():
            sys.exit("数据目录不匹配，停止操作。")
    return connection


def start(config):
    """只启动独立的 mysqld 进程，不注册服务，不载入系统 my.ini。"""
    if PID.exists():
        sys.exit("项目已有 PID 文件，请先检查 .local/mysql.log 和进程状态。")
    prepare(config)
    args = [shutil.which("mysqld"), "--no-defaults", f"--datadir={DATA}",
            "--bind-address=127.0.0.1", "--mysqlx=OFF", "--skip-log-bin",
            f"--port={config['MYSQL_PORT']}", f"--pid-file={PID}",
            f"--log-error={HOME / 'mysql.log'}", "--secure-file-priv=NULL"]
    if INIT.exists():
        args.append(f"--init-file={INIT}")
    server = subprocess.Popen(args, creationflags=subprocess.CREATE_NO_WINDOW,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    for _ in range(120):
        time.sleep(0.5)
        if server.poll() is not None:
            sys.exit("启动失败，请查看 .local/mysql.log")
        if PID.exists():
            try:
                connect(config).close()
                INIT.unlink(missing_ok=True)
                print("TaskFlow MySQL ready:", config["MYSQL_PORT"])
                return
            except pymysql.err.OperationalError:
                continue
    sys.exit("未就绪，请查看 .local/mysql.log")


def main():
    """按命令生成配置、启动或关闭本地教学实例。"""
    command = sys.argv[1]
    config = configure()
    if command == "start":
        start(config)
    elif command == "stop" and PID.exists():
        with connect(config, admin=True) as db:
            db.cursor().execute("SHUTDOWN")
    elif command != "config":
        sys.exit("请使用 config、start 或 stop；停止前须有本项目的 PID 文件。")


if __name__ == "__main__":
    main()


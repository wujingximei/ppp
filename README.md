# TaskFlow · 在 VS Code 里学会一个完整的 Web 项目

把 **taskflow_learning 整个文件夹** 用 VS Code 打开。先读本页，跑通后打开 [系统设计与开发学习指南](系统设计与开发学习指南.md)，按 `Ctrl+Shift+V` 预览。文档有 27 章、接口样例、ER 图、断点实验和练习题。推荐扩展见 [.vscode/extensions.json](.vscode/extensions.json)。

## 先体验

若服务已运行，访问 [工作区](http://127.0.0.1:5173) 和 [接口实验室](http://127.0.0.1:8000/docs)。首次进入登录页时 `GET /api/users/me` 返回一次 401 是正常的。请始终使用同一主机名，避免 Cookie 在 localhost 和 127.0.0.1 之间不共享。

|账号|演示密码|项目角色|
|---|---|---|
|zhangsan|Study123!|张三 · 负责人|
|lisi|Study123!|李四 · 成员|
|wangwu|Study123!|王五 · 成员|

演示数据仅供本机学习。进入「汽车数据采集平台 → 查看任务 → 创建任务」，用自己的标题，分配给李四。用另一个浏览器的隐私窗口登录李四，点击标题修改状态。回到张三的页面刷新，查看操作记录和统计。这个过程就能体验会话隔离、权限检查和数据持久化。

### 服务已经运行时直接调试

网页能打开、8000 上已有教学 API 时，**不要再用 F5 启动第二个后端**。在 VS Code 的「运行和调试」中选「后端 · 附加到已运行的教学 API」，然后按 F5。仅选择本项目对应、命令行含 uvicorn app.main:app 的 Python 进程。可在 PowerShell 用下面的只读命令核实监听进程编号。找不到对应进程时，不要附加到其他程序。

```powershell
Get-NetTCPConnection -LocalPort 8000 -State Listen | Select-Object LocalAddress,OwningProcess
```

附加调试需要 Python Debugger 扩展和本机允许调试该进程。断开附加调试通常不会终止原进程。服务退出后再按下一节全新启动。如果只想调试 Vue，直接选「前端 · Edge」打开新的调试窗口。

## 这台电脑再次启动

项目根目录为 `D:\pycharmproject\taskflow_learning`。已初始化的目录应含 `.venv`、`.env`、`.local/mysql` 和 `frontend/node_modules`。前两个隐藏目录可能被编辑器折叠。**已有这些文件时跳过全新安装**。


1. 用 VS Code 打开项目，按 `Ctrl+Shift+P`，选择「任务: 运行任务」，执行「启动教学 MySQL」。如果实例已就绪，不要启动第二份。
2. 再执行任务「启动 Vite」。保持终端开启。
3. 按 `Ctrl+Shift+D` 选择「后端 · FastAPI」，按 F5，看到 Uvicorn 启动后打开 [前端](http://127.0.0.1:5173)。需前端断点时追加启动「前端 · Edge」。也可以一次选择「前后端联调」，若浏览器比后端先启动，等待后端就绪再刷新。
4. 停止调试用 `Shift+F5`，Vite 终端用 `Ctrl+C`，最后执行任务「停止教学 MySQL」。数据仍保留在本项目内。重复练习无需重新导入。

**等效 PowerShell 命令**，每个终端从项目根目录开始，无需激活虚拟环境或修改脚本执行策略。

```powershell
# 终端 A，MySQL 已运行时跳过第一行
.\.venv\Scripts\python.exe tools\local_mysql.py start
Set-Location backend
..\.venv\Scripts\python.exe -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

```powershell
# 终端 B
npm.cmd --prefix frontend run dev
```

```powershell
# 结束两个应用进程后，在根目录停止专属 MySQL
.\.venv\Scripts\python.exe tools\local_mysql.py stop
```

## 全新安装（仅新副本）

推荐 Python 3.13、Node.js 24、MySQL 8.0 或 8.4 的 Windows x64 版本，确保 `mysqld --no-defaults --version` 能找到服务程序。仅有 mysql 客户端不够。下列命令不依赖已有 MySQL 服务。为避免串库，请在未设置其他项目 MYSQL_HOST、MYSQL_PORT、MYSQL_USER、MYSQL_PASSWORD 环境变量的终端执行。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-lock.txt
npm.cmd --prefix frontend ci
.\.venv\Scripts\python.exe tools\local_mysql.py start
Set-Location backend
..\.venv\Scripts\python.exe -m alembic upgrade head
..\.venv\Scripts\python.exe -m scripts.seed
Set-Location ..
```

接下来按上方步骤启动 Vite 和 API。`local_mysql.py` 使用 `--no-defaults`、独立数据目录和本机 `33471` 端口，**不用已有数据库，不占用 3306，不注册系统服务**。自动生成的 `.env` 使用随机密码，请勿提交或分享。首次运行不用复制模板，已有数据时不要重新生成密码。若更换平台，可用 `backend/requirements.txt` 安装兼容范围内的版本。

## 检查与练习

```powershell
.\.venv\Scripts\python.exe tools\check_code.py
npm.cmd --prefix frontend run build
Set-Location backend
..\.venv\Scripts\python.exe -m alembic check
..\.venv\Scripts\python.exe -m pytest -q
```

应用使用 `taskflow_learning`，测试使用 `taskflow_test`，测试用例结束回滚。`alembic check` 比较当前迁移与模型。`scripts.seed` 只给没有用户的教学库导入数据；已有账号时自动跳过。

## 独立的 Docker Compose 路径

安装 Docker Desktop 并启动 Linux 容器引擎。若新副本还没有 `.env`，复制 `.env.example` 为 `.env`，分别替换两处密码为长随机字母数字串。已有本地配置可复用。以下命令在项目根目录执行。

```powershell
docker compose config --quiet
docker compose up -d --build
docker compose exec api python -m scripts.seed
docker compose exec api python -m pytest -q
docker compose down
```

启动后、停止前访问 [容器入口](http://127.0.0.1:8080) 和 [容器接口文档](http://127.0.0.1:8080/docs)。容器 MySQL 只在内部网络开放，使用独立命名卷。两种运行方式使用不同数据，但浏览器 Cookie 不按端口隔离，请分开浏览器会话体验。不要使用 `down -v`，它会移除数据卷。

## 学习入口

|我想看什么|从这里开始|
|---|---|
|请求如何进入后端|[main.py](backend/app/main.py) → [任务接口](backend/app/api/tasks.py)|
|一笔事务如何保存两张表|[任务服务](backend/app/services/tasks.py) → [回滚实验](backend/tests/test_tasks.py)|
|Vue 点击和请求|[任务表单](frontend/src/components/TaskForm.vue) → [任务页](frontend/src/views/TaskListView.vue) → [请求](frontend/src/api/tasks.js)|
|如何调试、排错、增加功能|[学习指南](系统设计与开发学习指南.md) 第 16～27 章|

这是本地教学项目。公开部署前需更换演示账号、启用 HTTPS、补充限流、备份和监控。


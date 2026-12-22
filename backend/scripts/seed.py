"""生成虚构协作场景。依赖业务模型和密码哈希，由终端在新教学库运行一次。"""

from datetime import timedelta
from sqlalchemy import select
from app.database import SessionLocal, now
from app.models import User, Project, Member, Task, TaskLog, Comment
from app.security import hasher

TITLES = [
    "梳理各品牌门店字段差异", "编写接口联调清单", "完成移动端筛选布局", "补充导出功能测试",
    "核对泰国地区编码", "绘制数据采集流程图", "优化门店名称搜索", "补充异常日志",
    "设计数据库表关系", "修复空地址展示问题", "更新周报统计口径", "整理经销商数据字典",
    "开发门店查询接口", "评审地图标注交互", "设计项目概览页面", "核对重复门店记录",
]


def seed_tasks(db, project, users):
    """生成不同进度、负责人和截止日期的任务，并给最新任务加一条评论。"""
    for i, title in enumerate(TITLES):
        task = Task(project_id=project.id, creator_id=users[0].id, title=title,
                    assignee_id=users[i % 3].id, priority=["high", "medium", "low"][i % 3],
                    status=["todo", "doing", "done", "done"][i % 4],
                    description="请在评论区记录结果，提交前和项目成员一起复核。",
                    due_date=now().date() + timedelta(days=i - 5))
        db.add(task)
        db.flush()
        db.add(TaskLog(task_id=task.id, user_id=users[0].id, action="create"))
    db.add(Comment(task_id=task.id, user_id=users[1].id, content="已按名称和地址核对，下一步检查坐标。"))


def seed():
    """仅在没有用户时写入演示数据，重复运行不会覆盖练习。"""
    with SessionLocal() as db:
        if db.scalar(select(User.id).limit(1)):
            print("已有用户，跳过演示数据。")
            return
        users = [User(username=account, nickname=name, password_hash=hasher.hash("Study123!"))
                 for account, name in [("zhangsan", "张三"), ("lisi", "李四"), ("wangwu", "王五")]]
        project = Project(name="汽车数据采集平台", description="从经销商数据清洗到门店查询页面，跟踪本轮开发进度。")
        db.add_all([project, *users])
        db.flush()
        for index, user in enumerate(users):
            db.add(Member(project_id=project.id, user_id=user.id, role="owner" if index == 0 else "member"))
        seed_tasks(db, project, users)
        db.commit()
        print("教学数据已创建。")


if __name__ == "__main__":
    seed()

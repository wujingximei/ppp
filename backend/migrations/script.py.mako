"""${message}。依赖 Alembic 和 SQLAlchemy，由迁移命令调用。"""

from alembic import op
import sqlalchemy as sa
${imports if imports else ""}

revision = ${repr(up_revision)}
down_revision = ${repr(down_revision)}
branch_labels = ${repr(branch_labels)}
depends_on = ${repr(depends_on)}


def upgrade():
    """应用本次结构变更。"""
    ${upgrades if upgrades else "pass"}


def downgrade():
    """撤回本次结构变更。"""
    ${downgrades if downgrades else "pass"}

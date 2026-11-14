from alembic import op
import sqlalchemy as sa
from app.seed import seed
revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("recipes", sa.Column("id",sa.String(64),primary_key=True),sa.Column("name",sa.String(160),nullable=False),sa.Column("image_url",sa.String(255),nullable=False),sa.Column("prep_time_minutes",sa.Integer(),nullable=False))
    op.create_table("ingredients",sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),sa.Column("recipe_id",sa.String(64),sa.ForeignKey("recipes.id",ondelete="CASCADE"),nullable=False),sa.Column("name",sa.String(100),nullable=False),sa.Column("is_staple",sa.Boolean(),nullable=False),sa.Column("position",sa.Integer(),nullable=False))
    op.create_table("steps",sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),sa.Column("recipe_id",sa.String(64),sa.ForeignKey("recipes.id",ondelete="CASCADE"),nullable=False),sa.Column("step_number",sa.Integer(),nullable=False),sa.Column("text",sa.Text(),nullable=False),sa.Column("image_url",sa.String(255)),sa.Column("time_minutes",sa.Integer()),sa.Column("temperature",sa.String(40)))
    op.create_table("feedback",sa.Column("id",sa.Integer(),primary_key=True,autoincrement=True),sa.Column("attempt_id",sa.String(36),nullable=False),sa.Column("recipe_id",sa.String(64),sa.ForeignKey("recipes.id"),nullable=False),sa.Column("outcome",sa.String(20),nullable=False),sa.Column("variant",sa.String(1),nullable=False),sa.Column("comment",sa.Text()),sa.Column("difficulty",sa.Integer()),sa.UniqueConstraint("attempt_id",name="uq_feedback_attempt_id"))
    seed(op.get_bind())
def downgrade():
    op.drop_table("feedback"); op.drop_table("steps"); op.drop_table("ingredients"); op.drop_table("recipes")

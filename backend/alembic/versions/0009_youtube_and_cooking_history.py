"""Store source YouTube videos and successful cooking history."""
from alembic import op
import sqlalchemy as sa

revision = "0009_youtube_and_cooking_history"
down_revision = "0008_guest_trial"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("recipes", sa.Column("youtube_url", sa.String(length=255), nullable=True))
    op.create_table(
        "cooking_history",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=True),
        sa.Column("guest_token_hash", sa.String(length=64), sa.ForeignKey("guest_trials.token_hash", ondelete="CASCADE"), nullable=True),
        sa.Column("recipe_id", sa.String(length=64), sa.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False),
        sa.Column("feedback_id", sa.Integer(), sa.ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False),
        sa.Column("cooked_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("feedback_id", name="uq_cooking_history_feedback"),
        sa.CheckConstraint(
            "(user_id IS NOT NULL AND guest_token_hash IS NULL) OR "
            "(user_id IS NULL AND guest_token_hash IS NOT NULL)",
            name="ck_cooking_history_owner",
        ),
    )
    op.create_index("ix_cooking_history_user_id", "cooking_history", ["user_id"])
    op.create_index("ix_cooking_history_guest_token_hash", "cooking_history", ["guest_token_hash"])
    op.create_index("ix_cooking_history_recipe_id", "cooking_history", ["recipe_id"])
    op.create_index("ix_cooking_history_user_cooked_at", "cooking_history", ["user_id", "cooked_at"])


def downgrade():
    op.drop_index("ix_cooking_history_user_cooked_at", table_name="cooking_history")
    op.drop_index("ix_cooking_history_recipe_id", table_name="cooking_history")
    op.drop_index("ix_cooking_history_guest_token_hash", table_name="cooking_history")
    op.drop_index("ix_cooking_history_user_id", table_name="cooking_history")
    op.drop_table("cooking_history")
    op.drop_column("recipes", "youtube_url")

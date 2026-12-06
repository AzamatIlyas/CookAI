"""Store shopping list items per account."""
from alembic import op
import sqlalchemy as sa


revision = "0010_account_shopping_list"
down_revision = "0009_youtube_and_cooking_history"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "shopping_list_items",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(length=36), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=160), nullable=False),
        sa.Column("normalized_name", sa.String(length=480), nullable=False),
        sa.Column("quantity", sa.String(length=80), nullable=False, server_default=""),
        sa.Column("checked", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("position", sa.Integer(), nullable=False, server_default="0"),
        sa.UniqueConstraint("user_id", "normalized_name", name="uq_shopping_item_user_name"),
    )
    op.create_index("ix_shopping_list_items_user_id", "shopping_list_items", ["user_id"])


def downgrade():
    op.drop_index("ix_shopping_list_items_user_id", table_name="shopping_list_items")
    op.drop_table("shopping_list_items")

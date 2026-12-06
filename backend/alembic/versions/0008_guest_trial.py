"""Add persisted guest trial limits and recipe access for trial sessions."""
from alembic import op
import sqlalchemy as sa

revision = "0008_guest_trial"
down_revision = "0007_accounts_email_verification"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "guest_trials",
        sa.Column("token_hash", sa.String(length=64), primary_key=True),
        sa.Column("search_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("help_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "guest_trial_recipes",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("guest_token_hash", sa.String(length=64), sa.ForeignKey("guest_trials.token_hash", ondelete="CASCADE"), nullable=False),
        sa.Column("recipe_id", sa.String(length=64), sa.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False),
        sa.UniqueConstraint("guest_token_hash", "recipe_id", name="uq_guest_trial_recipe"),
    )
    op.create_index("ix_guest_trial_recipes_guest_token_hash", "guest_trial_recipes", ["guest_token_hash"])


def downgrade():
    op.drop_index("ix_guest_trial_recipes_guest_token_hash", table_name="guest_trial_recipes")
    op.drop_table("guest_trial_recipes")
    op.drop_table("guest_trials")

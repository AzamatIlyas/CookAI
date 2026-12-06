"""Add source metadata and nullable prep time for imported recipes."""
from alembic import op
import sqlalchemy as sa

revision = "0006_meal_catalog_metadata"
down_revision = "0005_discovery_favorites"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("recipes", sa.Column("cuisine", sa.String(length=80), nullable=True))
    op.add_column("recipes", sa.Column("source_name", sa.String(length=80), nullable=True))
    op.add_column("recipes", sa.Column("source_url", sa.String(length=255), nullable=True))
    op.add_column("recipes", sa.Column("equipment_known", sa.Boolean(), nullable=False, server_default=sa.true()))
    op.add_column("recipes", sa.Column("servings_is_estimated", sa.Boolean(), nullable=False, server_default=sa.false()))
    op.alter_column("recipes", "prep_time_minutes", existing_type=sa.Integer(), nullable=True)


def downgrade():
    op.alter_column("recipes", "prep_time_minutes", existing_type=sa.Integer(), nullable=False)
    op.drop_column("recipes", "servings_is_estimated")
    op.drop_column("recipes", "equipment_known")
    op.drop_column("recipes", "source_url")
    op.drop_column("recipes", "source_name")
    op.drop_column("recipes", "cuisine")

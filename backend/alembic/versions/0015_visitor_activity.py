"""Hourly browser activity for the live audience dashboard."""
import sqlalchemy as sa
from alembic import op

revision = "0015_visitor_activity"
down_revision = "0014_email_code_fields"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "visitor_activity",
        sa.Column("hour", sa.DateTime(timezone=True), primary_key=True),
        sa.Column("browser_hash", sa.String(64), primary_key=True),
        sa.Column("variant", sa.String(1), primary_key=True),
        sa.Column("last_seen", sa.DateTime(timezone=True), nullable=False),
        sa.Column("views", sa.Integer(), nullable=False),
        sa.Column("searches", sa.Integer(), nullable=False),
        sa.Column("ai_requests", sa.Integer(), nullable=False),
    )


def downgrade():
    op.drop_table("visitor_activity")

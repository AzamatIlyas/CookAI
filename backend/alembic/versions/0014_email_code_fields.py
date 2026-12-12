"""Track email verification code attempts and send time."""
from alembic import op
import sqlalchemy as sa


revision = "0014_email_code_fields"
down_revision = "0013_quantities_categories"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("email_verification_tokens", sa.Column(
        "attempts", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("email_verification_tokens", sa.Column(
        "sent_at", sa.DateTime(timezone=True), nullable=True))


def downgrade():
    op.drop_column("email_verification_tokens", "sent_at")
    op.drop_column("email_verification_tokens", "attempts")

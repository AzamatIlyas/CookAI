from alembic import op

revision = "0002_pattie_water"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    # Recipe data is populated by 0003 after all current columns and tables exist.
    pass

def downgrade():
    pass

from alembic import op
import sqlalchemy as sa

revision = "0002_pattie_water"
down_revision = "0001_initial"
branch_labels = None
depends_on = None

def upgrade():
    ingredients = sa.table(
        "ingredients",
        sa.column("recipe_id", sa.String),
        sa.column("name", sa.String),
        sa.column("is_staple", sa.Boolean),
        sa.column("position", sa.Integer),
    )
    op.bulk_insert(ingredients, [{"recipe_id": "cheese-potato-patties", "name": "water", "is_staple": True, "position": 7}])

def downgrade():
    op.execute("DELETE FROM ingredients WHERE recipe_id = 'cheese-potato-patties' AND name = 'water'")

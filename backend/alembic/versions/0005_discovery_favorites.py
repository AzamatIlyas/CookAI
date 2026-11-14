"""Add recipe categories and anonymous saved favorites."""
from alembic import op
import sqlalchemy as sa

revision = "0005_discovery_favorites"
down_revision = "0004_cookware_requirements"
branch_labels = None
depends_on = None

CATEGORIES = {
    "cheesy-scramble": "breakfast", "potato-egg-hash": "breakfast", "tomato-egg-rice": "breakfast",
    "chicken-rice": "lunch", "chicken-veg-stir-fry": "lunch", "garlic-fried-rice": "lunch",
    "tomato-chicken-rice": "dinner", "garlic-cheese-pasta": "dinner", "potato-cheese-bake": "dinner",
    "chicken-pasta": "dinner", "cheese-potato-patties": "snack", "tomato-cheese-pasta": "dinner",
}


def upgrade():
    connection = op.get_bind()
    if "category" not in {column["name"] for column in sa.inspect(connection).get_columns("recipes")}:
        op.add_column("recipes", sa.Column("category", sa.String(length=40), nullable=False, server_default="dinner"))
    for recipe_id, category in CATEGORIES.items():
        connection.execute(sa.text("UPDATE recipes SET category = :category WHERE id = :recipe_id"),
                           {"category": category, "recipe_id": recipe_id})
    op.create_table(
        "favorites",
        sa.Column("id", sa.Integer(), primary_key=True, autoincrement=True),
        sa.Column("user_id", sa.String(length=36), nullable=False),
        sa.Column("recipe_id", sa.String(length=64), sa.ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False),
        sa.UniqueConstraint("user_id", "recipe_id", name="uq_favorite_user_recipe"),
    )
    op.create_index("ix_favorites_user_id", "favorites", ["user_id"])


def downgrade():
    op.drop_index("ix_favorites_user_id", table_name="favorites")
    op.drop_table("favorites")

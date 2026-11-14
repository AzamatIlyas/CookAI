"""Refine seeded stove recipes to include their cookware."""
from alembic import op
import sqlalchemy as sa

from app.seed import EQUIPMENT_BY_RECIPE

revision = "0004_cookware_requirements"
down_revision = "0003_recipe_preferences"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    for recipe_id, equipment_list in EQUIPMENT_BY_RECIPE.items():
        connection.execute(sa.text("DELETE FROM recipe_equipment WHERE recipe_id = :recipe_id"), {"recipe_id": recipe_id})
        for name in equipment_list:
            connection.execute(sa.text(
                "INSERT INTO recipe_equipment (recipe_id, name) VALUES (:recipe_id, :name)"
            ), {"recipe_id": recipe_id, "name": name})


def downgrade():
    connection = op.get_bind()
    for recipe_id, equipment_list in EQUIPMENT_BY_RECIPE.items():
        connection.execute(sa.text("DELETE FROM recipe_equipment WHERE recipe_id = :recipe_id"), {"recipe_id": recipe_id})
        for name in ["stove"] if recipe_id in {"chicken-rice", "tomato-chicken-rice", "chicken-veg-stir-fry"} else equipment_list:
            connection.execute(sa.text(
                "INSERT INTO recipe_equipment (recipe_id, name) VALUES (:recipe_id, :name)"
            ), {"recipe_id": recipe_id, "name": name})

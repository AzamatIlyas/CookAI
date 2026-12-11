"""Correct equipment metadata for seeded recipes."""
from alembic import op
import sqlalchemy as sa


revision = "0011_correct_seed_equipment"
down_revision = "0010_account_shopping_list"
branch_labels = None
depends_on = None


EQUIPMENT = {
    "chicken-rice": ["stove", "pot"],
    "tomato-chicken-rice": ["stove", "pot"],
    "chicken-veg-stir-fry": ["stove", "frying pan"],
    "cheesy-scramble": ["stove", "frying pan"],
    "potato-egg-hash": ["stove", "frying pan"],
    "garlic-cheese-pasta": ["stove", "pot"],
    "tomato-egg-rice": ["stove", "frying pan"],
    "potato-cheese-bake": ["oven"],
    "chicken-pasta": ["stove", "frying pan"],
    "garlic-fried-rice": ["stove", "frying pan"],
    "cheese-potato-patties": ["stove", "pot", "frying pan"],
    "tomato-cheese-pasta": ["stove", "pot", "frying pan"],
}


def upgrade():
    connection = op.get_bind()
    equipment = sa.table("recipe_equipment",
        sa.column("recipe_id", sa.String()), sa.column("name", sa.String()))
    for recipe_id, names in EQUIPMENT.items():
        connection.execute(equipment.delete().where(equipment.c.recipe_id == recipe_id))
        connection.execute(equipment.insert(), [{"recipe_id": recipe_id, "name": name} for name in names])


def downgrade():
    # The previous values were incorrect; leave corrected metadata in place.
    pass

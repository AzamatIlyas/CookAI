"""Include recipe quantities in the cooking steps and normalize categories."""
from alembic import op
import sqlalchemy as sa


revision = "0013_recipe_quantities_category_case"
down_revision = "0012_recipe_step_equipment"
branch_labels = None
depends_on = None


def upgrade():
    connection = op.get_bind()
    steps = sa.table("steps", sa.column("recipe_id", sa.String()),
                     sa.column("step_number", sa.Integer()), sa.column("text", sa.Text()))
    connection.execute(steps.update().where(
        sa.and_(steps.c.recipe_id == "tomato-egg-rice", steps.c.step_number == 1)
    ).values(text=(
        "For two servings, set out 150 g cooked rice, 2 eggs, 2 tomatoes, 1 small onion, "
        "¼ tsp salt, a pinch of pepper, and 1 tbsp vegetable oil. Dice the tomatoes and onion."
    )))
    recipes = sa.table("recipes", sa.column("category", sa.String()))
    connection.execute(recipes.update().values(category=sa.func.lower(sa.func.trim(recipes.c.category))))


def downgrade():
    # The cooking step includes the same ingredients; category case is canonicalized.
    pass

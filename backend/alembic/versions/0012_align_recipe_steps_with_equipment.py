"""Align seeded cooking instructions with their actual equipment."""
from alembic import op
import sqlalchemy as sa


revision = "0012_recipe_step_equipment"
down_revision = "0011_correct_seed_equipment"
branch_labels = None
depends_on = None


STEPS = {
    "tomato-egg-rice": [
        "For two servings, set out 150 g cooked rice, 2 eggs, 2 tomatoes, 1 small onion, ¼ tsp salt, a pinch of pepper, and 1 tbsp vegetable oil. Dice the tomatoes and onion.",
        "Heat vegetable oil in a pan over medium heat. Add onion and cook until soft, about 3 minutes.",
        "Add tomato, salt, and pepper. Cook until juicy, about 4 minutes.",
        "Push tomato to one side. Scramble the egg in the empty side until just set, then mix gently.",
        "Serve the tomato and egg over warm rice.",
    ],
    "garlic-fried-rice": [
        "Use cold cooked rice. Dice carrot, mince garlic, and set out egg, soy sauce, vegetable oil, salt, and pepper.",
        "Heat vegetable oil in a pan. Add carrot and cook for 3 minutes until beginning to soften. Add garlic and stir for 30 seconds.",
        "Move the vegetables to the side and scramble the egg in the pan until fully cooked.",
        "Add rice, soy sauce, salt, and pepper. Stir-fry for 4 minutes until hot throughout.",
        "Taste and adjust the seasoning. Serve the garlic egg fried rice immediately.",
    ],
    "cheese-potato-patties": [
        "Set out 400 g potato, 60 g cheese, 1 egg, 60 g flour, ¼ tsp salt, a pinch of pepper, 1 tbsp vegetable oil, and 2 tbsp water. Scrub the potato and grate the cheese.",
        "Boil potato in salted water until soft, about 12 minutes. Drain and mash until smooth.",
        "Mix potato with grated cheese, egg, flour, salt, pepper, and water until combined. Shape into small flat patties with clean hands.",
        "Warm the remaining vegetable oil in a pan over medium heat. Cook patties for 3 to 4 minutes per side until golden.",
        "Rest the cheese potato patties on a plate for 2 minutes and serve warm.",
    ],
}


def upgrade():
    steps = sa.table("steps", sa.column("recipe_id", sa.String()),
                     sa.column("step_number", sa.Integer()), sa.column("text", sa.Text()))
    connection = op.get_bind()
    for recipe_id, texts in STEPS.items():
        for number, text in enumerate(texts, start=1):
            connection.execute(steps.update().where(
                sa.and_(steps.c.recipe_id == recipe_id, steps.c.step_number == number)
            ).values(text=text))


def downgrade():
    # Previous instructions named equipment that was not required by the recipe.
    pass

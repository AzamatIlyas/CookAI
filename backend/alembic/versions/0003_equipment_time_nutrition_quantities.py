"""Add recipe quantities, equipment requirements and estimated nutrition."""
from alembic import op
import sqlalchemy as sa

from app.seed import RECIPES, seed

revision = "0003_recipe_preferences"
down_revision = "0002_pattie_water"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("recipes", sa.Column("servings", sa.Integer(), nullable=True))
    op.add_column("recipes", sa.Column("calories_per_serving", sa.Integer(), nullable=True))
    op.add_column("recipes", sa.Column("category", sa.String(length=40), nullable=False, server_default="dinner"))
    op.add_column("ingredients", sa.Column("quantity", sa.String(length=80), nullable=True))
    op.create_table(
        "recipe_equipment",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("recipe_id", sa.String(length=64), nullable=False),
        sa.Column("name", sa.String(length=40), nullable=False),
        sa.ForeignKeyConstraint(["recipe_id"], ["recipes.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("recipe_id", "name", name="uq_recipe_equipment"),
    )
    connection = op.get_bind()
    # Seed only after the new columns exist, so a clean install uses the current model shape.
    seed(connection)
    for recipe in RECIPES:
        recipe_id = recipe["id"]
        connection.execute(sa.text(
            "UPDATE recipes SET prep_time_minutes = :prep, servings = :servings, calories_per_serving = :calories, category = :category WHERE id = :recipe_id"
        ), {"recipe_id": recipe_id, "prep": recipe["prep_time_minutes"], "servings": recipe["servings"], "calories": recipe["calories_per_serving"], "category": recipe["category"]})
        names = []
        for position, ingredient in enumerate(recipe["ingredients"]):
            names.append(ingredient["name"])
            found = connection.execute(sa.text(
                "SELECT id FROM ingredients WHERE recipe_id = :recipe_id AND name = :name ORDER BY id"
            ), {"recipe_id": recipe_id, "name": ingredient["name"]}).first()
            if found:
                connection.execute(sa.text(
                    "UPDATE ingredients SET quantity = :quantity, is_staple = :is_staple, position = :position WHERE id = :id"
                ), {"quantity": ingredient["quantity"], "is_staple": ingredient["is_staple"], "position": position, "id": found.id})
                connection.execute(sa.text(
                    "DELETE FROM ingredients WHERE recipe_id = :recipe_id AND name = :name AND id <> :id"
                ), {"recipe_id": recipe_id, "name": ingredient["name"], "id": found.id})
            else:
                connection.execute(sa.text(
                    "INSERT INTO ingredients (recipe_id, name, quantity, is_staple, position) VALUES (:recipe_id, :name, :quantity, :is_staple, :position)"
                ), {"recipe_id": recipe_id, "name": ingredient["name"], "quantity": ingredient["quantity"], "is_staple": ingredient["is_staple"], "position": position})
        if names:
            connection.execute(sa.text("DELETE FROM ingredients WHERE recipe_id = :recipe_id AND name NOT IN :names".replace("IN :names", "IN (" + ",".join(f":n{i}" for i in range(len(names))) + ")")),
                {"recipe_id": recipe_id, **{f"n{i}": name for i, name in enumerate(names)}})
        for step in recipe["steps"]:
            updated = connection.execute(sa.text(
                "UPDATE steps SET text = :text, image_url = :image_url, time_minutes = :time_minutes, temperature = :temperature WHERE recipe_id = :recipe_id AND step_number = :step_number"
            ), {**step, "recipe_id": recipe_id})
            if updated.rowcount == 0:
                connection.execute(sa.text(
                    "INSERT INTO steps (recipe_id, step_number, text, image_url, time_minutes, temperature) VALUES (:recipe_id, :step_number, :text, :image_url, :time_minutes, :temperature)"
                ), {**step, "recipe_id": recipe_id})
        for equipment in recipe["equipment_required"]:
            found = connection.execute(sa.text(
                "SELECT id FROM recipe_equipment WHERE recipe_id = :recipe_id AND name = :name"
            ), {"recipe_id": recipe_id, "name": equipment}).first()
            if not found:
                connection.execute(sa.text(
                    "INSERT INTO recipe_equipment (recipe_id, name) VALUES (:recipe_id, :name)"
                ), {"recipe_id": recipe_id, "name": equipment})
    with op.batch_alter_table("recipes") as batch:
        batch.alter_column("servings", existing_type=sa.Integer(), nullable=False)
    with op.batch_alter_table("ingredients") as batch:
        batch.alter_column("quantity", existing_type=sa.String(length=80), nullable=False)


def downgrade():
    op.drop_table("recipe_equipment")
    op.drop_column("ingredients", "quantity")
    op.drop_column("recipes", "category")
    op.drop_column("recipes", "calories_per_serving")
    op.drop_column("recipes", "servings")

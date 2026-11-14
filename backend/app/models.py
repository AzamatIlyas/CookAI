from sqlalchemy import Boolean, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase): pass
class Recipe(Base):
    __tablename__ = "recipes"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    category: Mapped[str] = mapped_column(String(40), default="dinner", nullable=False)
    image_url: Mapped[str] = mapped_column(String(255))
    prep_time_minutes: Mapped[int] = mapped_column(Integer)
    servings: Mapped[int] = mapped_column(Integer, default=2)
    calories_per_serving: Mapped[int | None] = mapped_column(Integer, nullable=True)
    ingredients: Mapped[list["Ingredient"]] = relationship(back_populates="recipe", cascade="all, delete-orphan", order_by="Ingredient.position")
    steps: Mapped[list["Step"]] = relationship(back_populates="recipe", cascade="all, delete-orphan", order_by="Step.step_number")
    equipment: Mapped[list["RecipeEquipment"]] = relationship(back_populates="recipe", cascade="all, delete-orphan", order_by="RecipeEquipment.name")
    favorites: Mapped[list["Favorite"]] = relationship(back_populates="recipe", cascade="all, delete-orphan")
class Ingredient(Base):
    __tablename__ = "ingredients"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(100))
    quantity: Mapped[str] = mapped_column(String(80), nullable=False, default="to taste")
    is_staple: Mapped[bool] = mapped_column(Boolean, default=False)
    position: Mapped[int] = mapped_column(Integer)
    recipe: Mapped[Recipe] = relationship(back_populates="ingredients")
class RecipeEquipment(Base):
    __tablename__ = "recipe_equipment"
    __table_args__ = (UniqueConstraint("recipe_id", "name", name="uq_recipe_equipment"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"))
    name: Mapped[str] = mapped_column(String(40))
    recipe: Mapped[Recipe] = relationship(back_populates="equipment")
class Step(Base):
    __tablename__ = "steps"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"))
    step_number: Mapped[int] = mapped_column(Integer)
    text: Mapped[str] = mapped_column(Text)
    image_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    time_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    temperature: Mapped[str | None] = mapped_column(String(40), nullable=True)
    recipe: Mapped[Recipe] = relationship(back_populates="steps")
class Feedback(Base):
    __tablename__ = "feedback"
    __table_args__ = (UniqueConstraint("attempt_id", name="uq_feedback_attempt_id"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    attempt_id: Mapped[str] = mapped_column(String(36), nullable=False)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id"))
    outcome: Mapped[str] = mapped_column(String(20))
    variant: Mapped[str] = mapped_column(String(1))
    comment: Mapped[str | None] = mapped_column(Text, nullable=True)
    difficulty: Mapped[int | None] = mapped_column(Integer, nullable=True)

class Favorite(Base):
    __tablename__ = "favorites"
    __table_args__ = (UniqueConstraint("user_id", "recipe_id", name="uq_favorite_user_recipe"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    recipe: Mapped[Recipe] = relationship(back_populates="favorites")

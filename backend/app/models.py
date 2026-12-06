from datetime import datetime
from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

class Base(DeclarativeBase): pass
class Recipe(Base):
    __tablename__ = "recipes"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    name: Mapped[str] = mapped_column(String(160))
    category: Mapped[str] = mapped_column(String(40), default="dinner", nullable=False)
    cuisine: Mapped[str | None] = mapped_column(String(80), nullable=True)
    source_name: Mapped[str | None] = mapped_column(String(80), nullable=True)
    source_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    youtube_url: Mapped[str | None] = mapped_column(String(255), nullable=True)
    image_url: Mapped[str] = mapped_column(String(255))
    prep_time_minutes: Mapped[int | None] = mapped_column(Integer, nullable=True)
    equipment_known: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    servings: Mapped[int] = mapped_column(Integer, default=2)
    servings_is_estimated: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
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

class User(Base):
    __tablename__ = "users"
    id: Mapped[str] = mapped_column(String(36), primary_key=True)
    email: Mapped[str] = mapped_column(String(254), unique=True, index=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    email_verified_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    verification_tokens: Mapped[list["EmailVerificationToken"]] = relationship(back_populates="user", cascade="all, delete-orphan")
    sessions: Mapped[list["UserSession"]] = relationship(back_populates="user", cascade="all, delete-orphan")

class EmailVerificationToken(Base):
    __tablename__ = "email_verification_tokens"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    used_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    user: Mapped[User] = relationship(back_populates="verification_tokens")

class UserSession(Base):
    __tablename__ = "user_sessions"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    revoked_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    user: Mapped[User] = relationship(back_populates="sessions")

class AuthAttempt(Base):
    __tablename__ = "auth_attempts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    action: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    key_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

class GuestTrial(Base):
    __tablename__ = "guest_trials"
    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    search_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    help_count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    recipe_access: Mapped[list["GuestTrialRecipe"]] = relationship(back_populates="trial", cascade="all, delete-orphan")

class GuestTrialRecipe(Base):
    __tablename__ = "guest_trial_recipes"
    __table_args__ = (UniqueConstraint("guest_token_hash", "recipe_id", name="uq_guest_trial_recipe"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    guest_token_hash: Mapped[str] = mapped_column(ForeignKey("guest_trials.token_hash", ondelete="CASCADE"), nullable=False, index=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False)
    trial: Mapped[GuestTrial] = relationship(back_populates="recipe_access")

class CookingHistory(Base):
    __tablename__ = "cooking_history"
    __table_args__ = (
        UniqueConstraint("feedback_id", name="uq_cooking_history_feedback"),
        CheckConstraint(
            "(user_id IS NOT NULL AND guest_token_hash IS NULL) OR "
            "(user_id IS NULL AND guest_token_hash IS NOT NULL)",
            name="ck_cooking_history_owner",
        ),
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str | None] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    guest_token_hash: Mapped[str | None] = mapped_column(ForeignKey("guest_trials.token_hash", ondelete="CASCADE"), nullable=True, index=True)
    recipe_id: Mapped[str] = mapped_column(ForeignKey("recipes.id", ondelete="CASCADE"), nullable=False, index=True)
    feedback_id: Mapped[int] = mapped_column(ForeignKey("feedback.id", ondelete="CASCADE"), nullable=False)
    cooked_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

class ShoppingListItem(Base):
    __tablename__ = "shopping_list_items"
    __table_args__ = (UniqueConstraint("user_id", "normalized_name", name="uq_shopping_item_user_name"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[str] = mapped_column(ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(String(160), nullable=False)
    normalized_name: Mapped[str] = mapped_column(String(480), nullable=False)
    quantity: Mapped[str] = mapped_column(String(80), nullable=False, default="")
    checked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    position: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

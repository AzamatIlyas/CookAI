from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal
from uuid import UUID
from pydantic import EmailStr
from datetime import datetime

EQUIPMENT_OPTIONS = {"stove", "oven", "microwave", "air fryer", "frying pan", "pot"}
AllergenCode = Literal["milk", "egg", "fish", "crustacean_shellfish", "tree_nuts", "peanuts", "wheat", "soy", "sesame"]
DietaryPreference = Literal["vegetarian", "vegan", "gluten_free", "dairy_free"]

class RecommendationRequest(BaseModel):
    ingredients: list[str]
    equipment_available: list[str] | None = None
    max_prep_time_minutes: int | None = Field(default=None, ge=1, le=240)
    category: str | None = Field(default=None, max_length=40)
    max_calories: int | None = Field(default=None, ge=50, le=5000)
    allergens_to_avoid: list[AllergenCode] = Field(default_factory=list, max_length=9)
    dietary_preferences: list[DietaryPreference] = Field(default_factory=list, max_length=4)
    @field_validator("ingredients")
    @classmethod
    def nonempty(cls, value):
        value = [x.strip() for x in value if x.strip()]
        if not value: raise ValueError("Add at least one ingredient to find recipes.")
        return value
    @field_validator("equipment_available")
    @classmethod
    def valid_equipment(cls, value):
        if value is None:
            return value
        normalized = [item.strip().lower() for item in value if item.strip()]
        invalid = sorted(set(normalized) - EQUIPMENT_OPTIONS)
        if invalid:
            raise ValueError(f"Unsupported equipment: {', '.join(invalid)}")
        return sorted(set(normalized))
class Recommendation(BaseModel):
    id: str; name: str; category: str; cuisine: str | None = None; source_name: str | None = None; source_url: str | None = None; youtube_url: str | None = None; image_url: str; prep_time_minutes: int | None; calories_per_serving: int | None; servings: int; servings_is_estimated: bool = False; match_percent: int
    available_ingredients: list[str]; missing_ingredients: list[str]; equipment_required: list[str]
    equipment_known: bool = True
    is_favorite: bool = False

class RecommendationSearchOut(BaseModel):
    recipes: list[Recommendation]
    ai_used: bool
    trial_remaining: int | None = None
    trial_help_remaining: int | None = None
    corrected_ingredients: list[dict[str, str]] = Field(default_factory=list)

class TrialStatusOut(BaseModel):
    trial_limit: int
    searches_remaining: int | None
    ai_help_remaining: int | None
    requires_account: bool

class CookingHelpRequest(BaseModel):
    language: Literal["ru", "en"] = "en"
    step_number: int = Field(ge=1, le=30)
    question: str = Field(default="Explain this step simply.", max_length=500)
    available_ingredients: list[str] = Field(default_factory=list, max_length=30)

    @field_validator("question")
    @classmethod
    def clean_question(cls, value: str) -> str:
        value = value.strip()
        return value or "Explain this step simply."

    @field_validator("available_ingredients")
    @classmethod
    def clean_available_ingredients(cls, value: list[str]) -> list[str]:
        return [item.strip()[:80] for item in value if item.strip()][:30]

class CookingHelpOut(BaseModel):
    answer: str
    ai_used: bool
    trial_help_remaining: int | None = None
class IngredientOut(BaseModel):
    name: str; quantity: str; is_staple: bool
    model_config = ConfigDict(from_attributes=True)
class StepOut(BaseModel):
    step_number: int; text: str; image_url: str | None; time_minutes: int | None; temperature: str | None
    model_config = ConfigDict(from_attributes=True)
class RecipeOut(BaseModel):
    id: str; name: str; category: str; cuisine: str | None = None; source_name: str | None = None; source_url: str | None = None; youtube_url: str | None = None; image_url: str; prep_time_minutes: int | None; servings: int
    servings_is_estimated: bool = False; equipment_known: bool = True
    calories_per_serving: int | None; equipment_required: list[str]
    ingredients: list[IngredientOut]; steps: list[StepOut]

class CookingHistoryOut(BaseModel):
    id: int
    recipe_id: str
    recipe_name: str
    category: str
    image_url: str
    youtube_url: str | None = None
    source_url: str | None = None
    prep_time_minutes: int | None = None
    calories_per_serving: int | None = None
    cooked_at: datetime
class FeedbackRequest(BaseModel):
    attempt_id: str = Field(min_length=36, max_length=36)
    recipe_id: str
    outcome: Literal["cooked", "didnt_work"]
    variant: Literal["A", "B"]
    comment: str | None = None
    difficulty: int | None = Field(default=None, ge=1, le=5)
    @field_validator("attempt_id")
    @classmethod
    def valid_attempt_id(cls, value: str) -> str:
        try:
            return str(UUID(value))
        except ValueError as error:
            raise ValueError("attempt_id must be a valid UUID.") from error
class FeedbackOut(BaseModel):
    id: int; attempt_id: str; recipe_id: str; outcome: str; variant: str; comment: str | None; difficulty: int | None
    model_config = ConfigDict(from_attributes=True)

class RecipeSearch(BaseModel):
    q: str | None = Field(default=None, max_length=100)
    category: str | None = Field(default=None, max_length=40)
    max_prep_time_minutes: int | None = Field(default=None, ge=1, le=240)
    max_calories: int | None = Field(default=None, ge=50, le=5000)
    sort_by: Literal["match", "time", "calories", "name"] = "match"

class FavoriteRequest(BaseModel):
    recipe_id: str

class ShoppingListItemIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    quantity: str = Field(default="", max_length=80)
    checked: bool = False

    @field_validator("name")
    @classmethod
    def clean_shopping_item_name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Shopping list item name cannot be empty.")
        return value

    @field_validator("quantity")
    @classmethod
    def clean_shopping_quantity(cls, value: str) -> str:
        return value.strip()

class ShoppingListReplace(BaseModel):
    items: list[ShoppingListItemIn] = Field(max_length=200)

class ShoppingListAdd(BaseModel):
    items: list[ShoppingListItemIn] = Field(max_length=100)

class ShoppingListItemOut(BaseModel):
    id: int
    name: str
    quantity: str
    checked: bool

class RegisterRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=12, max_length=128)

class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)

class VerifyEmailRequest(BaseModel):
    token: str = Field(min_length=32, max_length=128)

class ResendVerificationRequest(BaseModel):
    email: EmailStr

class AuthUserOut(BaseModel):
    id: UUID
    email: EmailStr

class AuthMessage(BaseModel):
    message: str
    user: AuthUserOut | None = None

class AssistantRequest(BaseModel):
    message: str = Field(min_length=1, max_length=1000)
    language: Literal["ru", "en"] = "en"
    ingredients: list[str] = Field(default_factory=list, max_length=30)
    max_prep_time_minutes: int | None = Field(default=None, ge=1, le=240)
    category: str | None = Field(default=None, max_length=40)
    allergens_to_avoid: list[AllergenCode] = Field(default_factory=list, max_length=9)
    dietary_preferences: list[DietaryPreference] = Field(default_factory=list, max_length=4)

    @field_validator("message")
    @classmethod
    def nonblank_message(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Write a question for the cooking assistant.")
        return value

    @field_validator("ingredients")
    @classmethod
    def clean_ingredients(cls, value: list[str]) -> list[str]:
        return [item.strip()[:80] for item in value if item.strip()][:30]

class AssistantResponse(BaseModel):
    reply: str
    mode: Literal["ai", "catalog"]
    recipe_ids: list[str] = Field(default_factory=list)
    trial_remaining: int | None = None

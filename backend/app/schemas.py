from pydantic import BaseModel, ConfigDict, Field, field_validator
from typing import Literal
from uuid import UUID

class RecommendationRequest(BaseModel):
    ingredients: list[str]
    @field_validator("ingredients")
    @classmethod
    def nonempty(cls, value):
        value = [x.strip() for x in value if x.strip()]
        if not value: raise ValueError("Add at least one ingredient to find recipes.")
        return value
class Recommendation(BaseModel):
    id: str; name: str; image_url: str; prep_time_minutes: int; match_percent: int
    available_ingredients: list[str]; missing_ingredients: list[str]
class IngredientOut(BaseModel):
    name: str; is_staple: bool
    model_config = ConfigDict(from_attributes=True)
class StepOut(BaseModel):
    step_number: int; text: str; image_url: str | None; time_minutes: int | None; temperature: str | None
    model_config = ConfigDict(from_attributes=True)
class RecipeOut(BaseModel):
    id: str; name: str; image_url: str; prep_time_minutes: int
    ingredients: list[IngredientOut]; steps: list[StepOut]
    model_config = ConfigDict(from_attributes=True)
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

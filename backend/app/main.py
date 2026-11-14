from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from .db import get_db
from .models import Recipe, Feedback
from .schemas import RecommendationRequest, Recommendation, RecipeOut, FeedbackRequest, FeedbackOut
from .matching import rank_recipes

app = FastAPI(title="CookAI API", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST"], allow_headers=["*"])
@app.get("/api/health")
def health(): return {"status": "ok"}
@app.post("/api/recommendations", response_model=list[Recommendation])
def recommendations(body: RecommendationRequest, db: Session = Depends(get_db)):
    recipes = db.scalars(select(Recipe).options(selectinload(Recipe.ingredients), selectinload(Recipe.equipment))).all()
    data = [{"id": r.id, "name": r.name, "image_url": r.image_url, "prep_time_minutes": r.prep_time_minutes,
        "equipment_required": [e.name for e in r.equipment],
        "ingredients": [{"name": i.name, "is_staple": i.is_staple} for i in r.ingredients]} for r in recipes]
    return rank_recipes(data, body.ingredients, body.equipment_available, body.max_prep_time_minutes)
@app.get("/api/recipes/{recipe_id}", response_model=RecipeOut)
def recipe(recipe_id: str, db: Session = Depends(get_db)):
    item = db.scalar(select(Recipe).where(Recipe.id == recipe_id).options(selectinload(Recipe.ingredients), selectinload(Recipe.steps), selectinload(Recipe.equipment)))
    if not item: raise HTTPException(404, "Recipe not found.")
    return {"id": item.id, "name": item.name, "image_url": item.image_url,
        "prep_time_minutes": item.prep_time_minutes, "servings": item.servings,
        "calories_per_serving": item.calories_per_serving,
        "equipment_required": [e.name for e in item.equipment],
        "ingredients": item.ingredients, "steps": item.steps}
@app.post("/api/feedback", response_model=FeedbackOut)
def feedback(body: FeedbackRequest, db: Session = Depends(get_db)):
    prior = db.scalar(select(Feedback).where(Feedback.attempt_id == body.attempt_id))
    if prior: return prior
    if not db.get(Recipe, body.recipe_id): raise HTTPException(404, "Recipe not found.")
    item = Feedback(**body.model_dump())
    db.add(item)
    try:
        db.commit()
        db.refresh(item)
    except IntegrityError:
        db.rollback()
        prior = db.scalar(select(Feedback).where(Feedback.attempt_id == body.attempt_id))
        if prior is not None:
            return prior
        raise
    return item

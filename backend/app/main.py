import os
from uuid import UUID

import httpx
from fastapi import FastAPI, Depends, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, or_
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from .db import get_db
from .models import Recipe, Feedback, Favorite
from .schemas import (
    RecommendationRequest, Recommendation, RecipeOut, FeedbackRequest, FeedbackOut,
    RecipeSearch, FavoriteRequest, AssistantRequest, AssistantResponse,
)
from .matching import rank_recipes
from .seed import CATEGORIES

app = FastAPI(title="CookAI API", version="1.1.0")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])


def recipe_query():
    return select(Recipe).options(
        selectinload(Recipe.ingredients), selectinload(Recipe.steps), selectinload(Recipe.equipment)
    )


def recipe_data(recipes):
    return [{
        "id": r.id, "name": r.name, "category": r.category, "image_url": r.image_url,
        "prep_time_minutes": r.prep_time_minutes, "servings": r.servings,
        "calories_per_serving": r.calories_per_serving,
        "equipment_required": [e.name for e in r.equipment],
        "ingredients": [{"name": i.name, "is_staple": i.is_staple} for i in r.ingredients],
    } for r in recipes]


@app.get("/api/health")
def health():
    return {"status": "ok", "assistant": "ai" if os.getenv("OPENAI_API_KEY") else "catalog"}


@app.get("/api/categories")
def categories():
    return CATEGORIES


@app.post("/api/recommendations", response_model=list[Recommendation])
def recommendations(body: RecommendationRequest, db: Session = Depends(get_db)):
    recipes = db.scalars(recipe_query()).all()
    data = recipe_data(recipes)
    return rank_recipes(data, body.ingredients, body.equipment_available, body.max_prep_time_minutes,
                        body.category, body.max_calories)


@app.get("/api/recipes", response_model=list[Recommendation])
def browse_recipes(
    q: str | None = Query(default=None, max_length=100),
    category: str | None = Query(default=None, max_length=40),
    max_prep_time_minutes: int | None = Query(default=None, ge=1, le=240),
    max_calories: int | None = Query(default=None, ge=50, le=5000),
    sort_by: str = Query(default="time", pattern="^(match|time|calories|name)$"),
    limit: int = Query(default=100, ge=1, le=200),
    favorites_for: UUID | None = None,
    db: Session = Depends(get_db),
):
    stmt = recipe_query()
    if category:
        if category not in CATEGORIES:
            raise HTTPException(422, "Choose a valid recipe category.")
        stmt = stmt.where(Recipe.category == category)
    if q and q.strip():
        pattern = f"%{q.strip()}%"
        stmt = stmt.where(or_(Recipe.name.ilike(pattern), Recipe.category.ilike(pattern)))
    if max_prep_time_minutes is not None:
        stmt = stmt.where(Recipe.prep_time_minutes <= max_prep_time_minutes)
    if max_calories is not None:
        stmt = stmt.where(Recipe.calories_per_serving <= max_calories)
    recipes = db.scalars(stmt).all()
    user_id = str(favorites_for) if favorites_for else None
    favorite_ids = set()
    if user_id:
        favorite_ids = set(db.scalars(select(Favorite.recipe_id).where(Favorite.user_id == user_id)).all())
    result = rank_recipes(recipe_data(recipes), [], sort_by=sort_by, limit=limit)
    return [{**item, "is_favorite": item["id"] in favorite_ids} for item in result]


@app.get("/api/recipes/{recipe_id}", response_model=RecipeOut)
def recipe(recipe_id: str, db: Session = Depends(get_db)):
    item = db.scalar(recipe_query().where(Recipe.id == recipe_id))
    if not item:
        raise HTTPException(404, "Recipe not found.")
    return {"id": item.id, "name": item.name, "category": item.category, "image_url": item.image_url,
        "prep_time_minutes": item.prep_time_minutes, "servings": item.servings,
        "calories_per_serving": item.calories_per_serving,
        "equipment_required": [e.name for e in item.equipment],
        "ingredients": item.ingredients, "steps": item.steps}


@app.get("/api/favorites/{user_id}", response_model=list[Recommendation])
def list_favorites(user_id: UUID, db: Session = Depends(get_db)):
    recipes = db.scalars(recipe_query().join(Favorite).where(Favorite.user_id == str(user_id))).all()
    return [{**item, "match_percent": 100, "available_ingredients": [], "missing_ingredients": [],
             "is_favorite": True} for item in recipe_data(recipes)]


@app.post("/api/favorites", status_code=201)
def add_favorite(body: FavoriteRequest, db: Session = Depends(get_db)):
    if not db.get(Recipe, body.recipe_id):
        raise HTTPException(404, "Recipe not found.")
    existing = db.scalar(select(Favorite).where(Favorite.user_id == str(body.user_id), Favorite.recipe_id == body.recipe_id))
    if existing:
        return {"saved": True, "recipe_id": body.recipe_id}
    db.add(Favorite(user_id=str(body.user_id), recipe_id=body.recipe_id))
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
    return {"saved": True, "recipe_id": body.recipe_id}


@app.delete("/api/favorites/{user_id}/{recipe_id}")
def remove_favorite(user_id: UUID, recipe_id: str, db: Session = Depends(get_db)):
    favorite = db.scalar(select(Favorite).where(Favorite.user_id == str(user_id), Favorite.recipe_id == recipe_id))
    if favorite:
        db.delete(favorite)
        db.commit()
    return {"saved": False, "recipe_id": recipe_id}


@app.post("/api/feedback", response_model=FeedbackOut)
def feedback(body: FeedbackRequest, db: Session = Depends(get_db)):
    prior = db.scalar(select(Feedback).where(Feedback.attempt_id == body.attempt_id))
    if prior:
        return prior
    if not db.get(Recipe, body.recipe_id):
        raise HTTPException(404, "Recipe not found.")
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


def catalog_reply(message: str, ingredients: list[str], recipes: list[dict]) -> AssistantResponse:
    if recipes:
        cards = recipes[:3]
        names = ", ".join(f"{r['name']} ({r['prep_time_minutes']} min, около {r['calories_per_serving']} ккал на порцию)" for r in cards)
        return AssistantResponse(reply=f"По вашим продуктам подойдут: {names}. Откройте каталог, чтобы посмотреть состав и шаги приготовления.", mode="catalog", recipe_ids=[r["id"] for r in cards])
    if ingredients:
        return AssistantResponse(reply=f"Пока не нашёл рецепт по списку «{', '.join(ingredients[:8])}». Попробуйте добавить ещё один продукт или выбрать категорию в каталоге.", mode="catalog")
    return AssistantResponse(reply="Я помогу подобрать блюдо, оценить время и калорийность. Напишите, какие продукты у вас есть, сколько времени есть на готовку и что хочется приготовить.", mode="catalog")


@app.post("/api/assistant", response_model=AssistantResponse)
async def assistant(body: AssistantRequest, db: Session = Depends(get_db)):
    data = recipe_data(db.scalars(recipe_query()).all())
    ranked = rank_recipes(data, body.ingredients, category=body.category, max_prep_time_minutes=body.max_prep_time_minutes)
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        return catalog_reply(body.message, body.ingredients, ranked)
    catalog = [{"id": r["id"], "name": r["name"], "category": r["category"],
                "minutes": r["prep_time_minutes"], "calories_per_serving": r["calories_per_serving"],
                "ingredients": [i["name"] for i in r["ingredients"] if not i["is_staple"]],
                "equipment": r["equipment_required"]} for r in data]
    base_url = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    model = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    payload = {"model": model, "temperature": 0.4, "max_tokens": 500, "messages": [
        {"role": "system", "content": "You are CookAI, a warm Russian-language cooking assistant. Use only the supplied recipe catalog for recipe facts. Never invent nutrition facts; calories are approximate. Give beginner-friendly practical answers, mention prep time and calories per serving when relevant, and note food-safety concerns. If the catalog has no suitable option, say so."},
        {"role": "user", "content": f"Recipe catalog: {catalog}\nAvailable ingredients: {body.ingredients}\nTime limit: {body.max_prep_time_minutes}\nCategory: {body.category}\nQuestion: {body.message}"},
    ]}
    try:
        async with httpx.AsyncClient(timeout=20) as client:
            response = await client.post(f"{base_url}/chat/completions", headers={"Authorization": f"Bearer {api_key}"}, json=payload)
            response.raise_for_status()
            reply = response.json()["choices"][0]["message"]["content"].strip()
            return AssistantResponse(reply=reply[:3000], mode="ai", recipe_ids=[r["id"] for r in ranked[:3]])
    except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError):
        fallback = catalog_reply(body.message, body.ingredients, ranked)
        fallback.reply = "AI-помощник сейчас недоступен. " + fallback.reply
        return fallback

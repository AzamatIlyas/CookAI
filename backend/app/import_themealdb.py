"""Idempotently fill CookAI's recipe catalog from TheMealDB's public API.

Run from the repository root after applying migrations:
    python -m app.import_themealdb --target 500
"""
import argparse
import asyncio
import re
import string
from urllib.parse import parse_qs, urlparse

import httpx
from sqlalchemy import func, select

from .db import SessionLocal
from .models import Ingredient, Recipe, Step

API_URL = "https://www.themealdb.com/api/json/v1/1/search.php"
SOURCE_NAME = "TheMealDB"
STAPLES = {"salt", "black pepper", "pepper", "water", "olive oil", "vegetable oil", "oil"}


def meal_ingredients(meal):
    ingredients = []
    seen = set()
    for index in range(1, 21):
        name = (meal.get(f"strIngredient{index}") or "").strip()
        if not name:
            continue
        key = " ".join(name.casefold().split())
        if key in seen:
            continue
        seen.add(key)
        quantity = (meal.get(f"strMeasure{index}") or "").strip() or "Not specified by source"
        ingredients.append((name, quantity, key in STAPLES))
    return ingredients


def meal_steps(meal):
    instructions = (meal.get("strInstructions") or "").strip()
    if not instructions:
        return []
    paragraphs = [line.strip() for line in re.split(r"\r?\n+", instructions) if line.strip()]
    # The API sometimes provides one long paragraph. Split on sentence endings
    # while retaining the source text and without inventing durations or temperatures.
    if len(paragraphs) == 1:
        paragraphs = [part.strip() for part in re.split(r"(?<=[.!?])\s+(?=[A-Z0-9])", paragraphs[0]) if part.strip()]
    return paragraphs


def valid_meal(meal):
    return all((meal.get(key) or "").strip() for key in ("idMeal", "strMeal", "strCategory", "strMealThumb")) and bool(meal_ingredients(meal)) and bool(meal_steps(meal))


def normalize_youtube_url(value):
    if not value:
        return None
    parsed = urlparse(value.strip())
    host = (parsed.hostname or "").lower()
    video_id = None
    if host in {"youtu.be", "www.youtu.be"}:
        video_id = parsed.path.strip("/").split("/")[0]
    elif host in {"youtube.com", "www.youtube.com", "m.youtube.com"}:
        video_id = (parse_qs(parsed.query).get("v") or [None])[0]
        if not video_id and parsed.path.startswith(("/embed/", "/shorts/")):
            video_id = parsed.path.split("/")[2]
    if not video_id or not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        return None
    return f"https://www.youtube.com/watch?v={video_id}"


async def fetch_catalog():
    limits = httpx.Limits(max_connections=8, max_keepalive_connections=8)
    async with httpx.AsyncClient(timeout=30, limits=limits, follow_redirects=True) as client:
        async def fetch(letter):
            response = await client.get(API_URL, params={"f": letter})
            response.raise_for_status()
            payload = response.json()
            return payload.get("meals") or []

        results = await asyncio.gather(*(fetch(letter) for letter in string.ascii_lowercase))
    unique = {meal["idMeal"]: meal for meals in results for meal in meals if valid_meal(meal)}
    return sorted(unique.values(), key=lambda meal: (meal["strMeal"].casefold(), meal["idMeal"]))


def import_to_database(meals, target):
    with SessionLocal() as session:
        existing_count = session.scalar(select(func.count()).select_from(Recipe)) or 0
        existing_ids = set(session.scalars(select(Recipe.id)).all())
        remaining = max(0, target - existing_count)
        source_ids = [f"mealdb-{meal['idMeal']}" for meal in meals]
        existing_source_recipes = {recipe.id: recipe for recipe in session.scalars(
            select(Recipe).where(Recipe.id.in_(source_ids))
        ).all()} if source_ids else {}
        pending = []
        videos_updated = 0
        for meal in meals:
            recipe_id = f"mealdb-{meal['idMeal']}"
            if recipe_id in existing_ids:
                recipe = existing_source_recipes.get(recipe_id)
                youtube_url = normalize_youtube_url(meal.get("strYoutube"))
                if recipe and recipe.youtube_url != youtube_url:
                    recipe.youtube_url = youtube_url
                    videos_updated += 1
                continue
            if len(pending) >= remaining:
                continue
            ingredients = meal_ingredients(meal)
            steps = meal_steps(meal)
            # The source does not provide reliable prep duration, calorie data,
            # servings, or required equipment. Keep unknown values explicit.
            recipe = Recipe(
                id=recipe_id,
                name=meal["strMeal"].strip()[:160],
                category=meal["strCategory"].strip().casefold()[:40],
                cuisine=(meal.get("strArea") or "").strip()[:80] or None,
                source_name=SOURCE_NAME,
                source_url=f"https://www.themealdb.com/meal/{meal['idMeal']}",
                youtube_url=normalize_youtube_url(meal.get("strYoutube")),
                image_url=meal["strMealThumb"].strip()[:255],
                prep_time_minutes=None,
                servings=2,
                servings_is_estimated=True,
                equipment_known=False,
                calories_per_serving=None,
            )
            recipe.ingredients = [Ingredient(name=name[:100], quantity=quantity[:80], is_staple=staple, position=position)
                                  for position, (name, quantity, staple) in enumerate(ingredients, start=1)]
            recipe.steps = [Step(step_number=number, text=text, image_url=recipe.image_url)
                            for number, text in enumerate(steps, start=1)]
            pending.append(recipe)
            existing_ids.add(recipe_id)
        if pending or videos_updated:
            session.add_all(pending)
            session.commit()
        total = session.scalar(select(func.count()).select_from(Recipe)) or 0
        by_category = session.execute(select(Recipe.category, func.count()).group_by(Recipe.category).order_by(Recipe.category)).all()
        imported = len(pending)
    return total, imported, videos_updated, by_category


def main():
    parser = argparse.ArgumentParser(description="Import recipe catalog records from TheMealDB")
    parser.add_argument("--target", type=int, default=500, help="Target total number of recipes in the database")
    args = parser.parse_args()
    if args.target < 1:
        parser.error("--target must be at least 1")
    meals = asyncio.run(fetch_catalog())
    total, imported, videos_updated, by_category = import_to_database(meals, args.target)
    print(f"TheMealDB records available: {len(meals)}")
    print(f"Recipes imported this run: {imported}")
    print(f"Existing recipes updated with YouTube videos: {videos_updated}")
    print(f"Total recipes in database: {total} (target: {args.target})")
    print("Recipes by category:")
    for category, count in by_category:
        print(f"  {category}: {count}")
    if total < args.target:
        raise SystemExit("Not enough valid source recipes to reach the requested target.")


if __name__ == "__main__":
    main()

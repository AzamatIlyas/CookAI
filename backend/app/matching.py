from .normalize import normalize_ingredient
from .dietary import recipe_matches_preferences

def calculate_match(available_required: int, total_required: int) -> int:
    return round(available_required / total_required * 100) if total_required else 0

def rank_recipes(
    recipes: list[dict],
    user_ingredients: list[str],
    equipment_available: list[str] | None = None,
    max_prep_time_minutes: int | None = None,
    category: str | None = None,
    max_calories: int | None = None,
    sort_by: str = "match",
    limit: int | None = 3,
    allergens_to_avoid: list[str] | None = None,
    dietary_preferences: list[str] | None = None,
) -> list[dict]:
    pantry = {normalize_ingredient(x) for x in user_ingredients}
    ranked = []
    for recipe in recipes:
        if not recipe_matches_preferences(recipe, allergens_to_avoid, dietary_preferences):
            continue
        if equipment_available is not None and (not recipe.get("equipment_known", True) or not set(recipe.get("equipment_required", [])).issubset(equipment_available)):
            continue
        prep_time = recipe.get("prep_time_minutes")
        if max_prep_time_minutes is not None and (prep_time is None or prep_time > max_prep_time_minutes):
            continue
        if category and str(recipe.get("category") or "").casefold() != category.casefold():
            continue
        if max_calories is not None and (recipe.get("calories_per_serving") is None or recipe["calories_per_serving"] > max_calories):
            continue
        required = [i for i in recipe["ingredients"] if not i["is_staple"]]
        present = [i for i in required if normalize_ingredient(i["name"]) in pantry]
        missing = [i["name"] for i in required if normalize_ingredient(i["name"]) not in pantry]
        ranked.append({**recipe, "available_ingredients": [i["name"] for i in present],
            "missing_ingredients": missing, "match_percent": calculate_match(len(present), len(required))})
    if sort_by == "time":
        ranked.sort(key=lambda r: (r.get("prep_time_minutes") or 99999, -r["match_percent"], r["name"].lower()))
    elif sort_by == "calories":
        ranked.sort(key=lambda r: (r.get("calories_per_serving") or 99999, -r["match_percent"], r["name"].lower()))
    elif sort_by == "name":
        ranked.sort(key=lambda r: r["name"].lower())
    else:
        ranked.sort(key=lambda r: (-r["match_percent"], len(r["missing_ingredients"]), r.get("prep_time_minutes") or 99999))
    return ranked if limit is None else ranked[:limit]

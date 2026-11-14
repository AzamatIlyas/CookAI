from .normalize import normalize_ingredient

def calculate_match(available_required: int, total_required: int) -> int:
    return round(available_required / total_required * 100) if total_required else 0

def rank_recipes(
    recipes: list[dict],
    user_ingredients: list[str],
    equipment_available: list[str] | None = None,
    max_prep_time_minutes: int | None = None,
) -> list[dict]:
    pantry = {normalize_ingredient(x) for x in user_ingredients}
    ranked = []
    for recipe in recipes:
        if equipment_available is not None and not set(recipe.get("equipment_required", [])).issubset(equipment_available):
            continue
        if max_prep_time_minutes is not None and recipe["prep_time_minutes"] > max_prep_time_minutes:
            continue
        required = [i for i in recipe["ingredients"] if not i["is_staple"]]
        present = [i for i in required if normalize_ingredient(i["name"]) in pantry]
        missing = [i["name"] for i in required if normalize_ingredient(i["name"]) not in pantry]
        ranked.append({**recipe, "available_ingredients": [i["name"] for i in present],
            "missing_ingredients": missing, "match_percent": calculate_match(len(present), len(required))})
    ranked.sort(key=lambda r: (-r["match_percent"], len(r["missing_ingredients"]), r["prep_time_minutes"]))
    return ranked[:3]

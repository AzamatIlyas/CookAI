import re
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker, selectinload
from sqlalchemy.pool import StaticPool
from fastapi.testclient import TestClient
from app.main import app, clean_ai_answer
from app.db import get_db
from app.models import Base, Recipe, Feedback, RecipeEquipment, Ingredient, Step
from app.seed import RECIPES
from app.matching import calculate_match, rank_recipes
from app.normalize import normalize_ingredient


def test_match_formula():
    assert calculate_match(4, 5) == 80

def test_normalization():
    assert normalize_ingredient("  TOMATOES  ") == "tomato"
    assert normalize_ingredient("potatoes") == "potato"
    assert normalize_ingredient("eggs") == "egg"
    assert normalize_ingredient("Chicken breast") == "chicken"
    assert normalize_ingredient("  КУРИЦА ") == "chicken"
    assert normalize_ingredient("Курица") == normalize_ingredient("chicken")

def test_ai_markdown_asterisks_are_removed():
    assert clean_ai_answer("**Шаг 1.** *Разогрейте* духовку.") == "Шаг 1. Разогрейте духовку."
    assert clean_ai_answer("* Первый пункт\n* Второй пункт") == "• Первый пункт\n• Второй пункт"

def test_always_three():
    ranked=rank_recipes([{ "id":str(n), "ingredients":[{"name":"x","is_staple":False}],"prep_time_minutes":n} for n in range(5)], ["unknown"])
    assert len(ranked)==3 and all(r["match_percent"]==0 for r in ranked)

def test_equipment_and_time_constraints():
    data=[{"id":r["id"],"prep_time_minutes":r["prep_time_minutes"],"equipment_required":r["equipment_required"],
        "ingredients":r["ingredients"]} for r in RECIPES]
    stove=rank_recipes(data,["rice"],["stove","pot","frying pan"])
    fast=rank_recipes(data,["egg"],max_prep_time_minutes=15)
    assert len(stove)==3 and all(set(x["equipment_required"]) <= {"stove","pot","frying pan"} for x in stove)
    assert len(fast)==3 and all(x["prep_time_minutes"]<=15 for x in fast)

def test_recipe_metadata_is_complete():
    assert len(RECIPES)==12
    for recipe in RECIPES:
        assert recipe["servings"] > 0 and recipe["calories_per_serving"] > 0
        assert recipe["equipment_required"]
        assert all(i["quantity"].strip() for i in recipe["ingredients"])
        first_step = recipe["steps"][0]["text"].lower()
        for ingredient in recipe["ingredients"]:
            amount = ingredient["quantity"].split(",")[0].lower()
            tokens = amount.split()
            if tokens[0] == "a":
                assert " ".join(tokens) in first_step, (recipe["id"], ingredient["name"], amount)
            else:
                assert tokens[0] in first_step and (len(tokens) == 1 or tokens[1] in first_step), (recipe["id"], ingredient["name"], amount)

def test_recipe_ingredients_match_steps():
    all_ingredients = {i["name"].lower() for recipe in RECIPES for i in recipe["ingredients"]}
    known_ingredients = {name for name in all_ingredients if not any(name != other and name in other.split() for other in all_ingredients)}
    for recipe in RECIPES:
        text=" ".join(step["text"].lower() for step in recipe["steps"])
        ingredients={i["name"].lower() for i in recipe["ingredients"]}
        assert all(name in text for name in ingredients), recipe["id"]
        referenced = {name for name in known_ingredients if re.search(rf"(?<![a-z]){re.escape(name)}(?![a-z])", text)}
        assert referenced <= ingredients, recipe["id"]

def test_api_validation_and_feedback_idempotency(monkeypatch):
    engine=create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    Session=sessionmaker(bind=engine,expire_on_commit=False)
    with Session() as db:
        for d in RECIPES:
            r=Recipe(id=d["id"],name=d["name"],category=d["category"],image_url=d["image_url"],prep_time_minutes=d["prep_time_minutes"])
            r.servings=d["servings"]; r.calories_per_serving=d["calories_per_serving"]
            r.ingredients=[Ingredient(name=i["name"],quantity=i["quantity"],is_staple=i["is_staple"],position=n) for n,i in enumerate(d["ingredients"])]
            r.steps=[Step(**s) for s in d["steps"]]
            r.equipment=[RecipeEquipment(name=name) for name in d["equipment_required"]]
            db.add(r)
        db.commit()
    def override():
        db=Session()
        try: yield db
        finally: db.close()
    app.dependency_overrides[get_db]=override
    try:
        client=TestClient(app)
        assert client.post("/api/recommendations",json={"ingredients":[]}).status_code==422
        assert "at least one ingredient" in client.post("/api/recommendations",json={"ingredients":[]}).text.lower()
        invalid=client.post("/api/recommendations",json={"ingredients":["asdfgh"]})
        assert invalid.status_code==422
        found=client.post("/api/recommendations",json={"ingredients":["rice"]})
        assert found.status_code==200 and len(found.json()["recipes"])==3
        assert all(item["match_percent"]>0 for item in found.json()["recipes"])
        assert found.json()["trial_remaining"]==2
        limited=client.post("/api/recommendations",json={"ingredients":["rice"],"equipment_available":["stove","pot","frying pan"],"max_prep_time_minutes":45})
        assert limited.status_code==200 and len(limited.json())==3
        recipe=client.get("/api/recipes/chicken-rice").json()
        assert recipe["calories_per_serving"] and recipe["equipment_required"]==["pot","stove"]
        assert recipe["ingredients"][0]["quantity"]
        recipes=client.get("/api/recipes?category=breakfast&max_prep_time_minutes=15&max_calories=400&sort_by=calories")
        assert recipes.status_code==200 and len(recipes.json())==3
        assert all(item["category"]=="breakfast" and item["prep_time_minutes"]<=15 for item in recipes.json())
        russian_search=client.get("/api/recipes?q=Курица")
        english_search=client.get("/api/recipes?q=chicken")
        assert russian_search.status_code==200 and russian_search.json()
        assert {r["id"] for r in russian_search.json()}=={r["id"] for r in english_search.json()}
        categories=client.get("/api/categories").json()
        assert len(categories)==len(set(categories)) and all(value==value.lower() for value in categories)
        user_id="22345678-1234-5678-1234-567812345678"
        saved=client.post("/api/favorites",json={"user_id":user_id,"recipe_id":"chicken-rice"})
        assert saved.status_code==201
        assert client.post("/api/favorites",json={"user_id":user_id,"recipe_id":"chicken-rice"}).status_code==201
        favorites=client.get(f"/api/favorites/{user_id}")
        assert favorites.status_code==200 and len(favorites.json())==1 and favorites.json()[0]["is_favorite"] is True
        assert client.delete(f"/api/favorites/{user_id}/chicken-rice").json()["saved"] is False
        monkeypatch.delenv("OPENAI_API_KEY",raising=False)
        assistant=client.post("/api/assistant",json={"message":"What can I cook?","ingredients":["egg"]})
        assert assistant.status_code==200 and assistant.json()["mode"]=="catalog" and assistant.json()["recipe_ids"]
        payload={"attempt_id":"12345678-1234-5678-1234-567812345678","recipe_id":"chicken-rice","outcome":"cooked","variant":"A","comment":"Easy to follow","difficulty":2}
        first=client.post("/api/feedback",json=payload); second=client.post("/api/feedback",json={**payload,"outcome":"didnt_work"})
        assert first.status_code==200 and second.status_code==200 and first.json()==second.json() and first.json()["comment"]=="Easy to follow"
        with Session() as db: assert len(db.scalars(select(Feedback)).all())==1
    finally:
        app.dependency_overrides.clear(); Base.metadata.drop_all(engine); engine.dispose()

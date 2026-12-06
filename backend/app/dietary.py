import re


ALLERGEN_TERMS = {
    "milk": ("milk", "dairy", "butter", "buttermilk", "cream", "cheese", "ghee", "whey", "casein", "yogurt", "yoghurt", "kefir", "ricotta", "mozzarella", "parmesan", "cheddar"),
    "egg": ("egg", "eggs", "egg white", "egg yolk", "albumin"),
    "fish": ("fish", "salmon", "tuna", "cod", "trout", "anchovy", "sardine", "mackerel", "haddock", "tilapia", "halibut", "pollock", "bass", "sole"),
    "crustacean_shellfish": ("crab", "lobster", "shrimp", "prawn", "crayfish", "crawfish", "langoustine"),
    "tree_nuts": ("almond", "walnut", "pecan", "cashew", "pistachio", "hazelnut", "macadamia", "brazil nut", "pine nut"),
    "peanuts": ("peanut", "groundnut"),
    "wheat": ("wheat", "flour", "bread", "breadcrumbs", "panko", "pasta", "couscous", "bulgur", "semolina", "durum", "seitan"),
    "soy": ("soy", "soya", "soybean", "tofu", "tempeh", "edamame", "miso", "soy sauce", "tamari"),
    "sesame": ("sesame", "tahini", "gomashio"),
}

MEAT_AND_SEAFOOD = (
    "beef", "pork", "lamb", "mutton", "bacon", "ham", "sausage", "turkey", "chicken", "duck", "goose",
    "veal", "venison", "meat", "lard", "pancetta", "salami", "pepperoni", "prosciutto", "fish", "salmon",
    "tuna", "cod", "trout", "anchovy", "sardine", "mackerel", "haddock", "tilapia", "halibut", "pollock",
    "crab", "lobster", "shrimp", "prawn", "crayfish", "crawfish", "langoustine",
)
ANIMAL_PRODUCTS = (
    "milk", "dairy", "butter", "buttermilk", "cream", "cheese", "ghee", "whey", "casein", "yogurt", "yoghurt",
    "kefir", "ricotta", "mozzarella", "parmesan", "cheddar", "egg", "eggs", "egg white", "egg yolk", "albumin",
    "honey", "gelatin", "gelatine",
)
GLUTEN_TERMS = ALLERGEN_TERMS["wheat"] + ("barley", "rye", "malt", "triticale")

DIETARY_TERMS = {
    "vegetarian": MEAT_AND_SEAFOOD,
    "vegan": MEAT_AND_SEAFOOD + ANIMAL_PRODUCTS,
    "gluten_free": GLUTEN_TERMS,
    "dairy_free": ALLERGEN_TERMS["milk"],
}
_ALL_TERMS = set().union(*ALLERGEN_TERMS.values(), *DIETARY_TERMS.values())


def _compile_term(term: str):
    escaped = re.escape(term).replace(r"\ ", r"\s+")
    return re.compile(r"(?<![a-z0-9])" + escaped + r"(?![a-z0-9])", re.IGNORECASE)


_TERM_PATTERNS = {term: _compile_term(term) for term in _ALL_TERMS}


def _contains_term(ingredient: str, term: str) -> bool:
    return _TERM_PATTERNS[term].search(ingredient) is not None


def recipe_matches_preferences(
    recipe: dict,
    allergens_to_avoid: list[str] | None = None,
    dietary_preferences: list[str] | None = None,
) -> bool:
    forbidden = set()
    for allergen in allergens_to_avoid or []:
        forbidden.update(ALLERGEN_TERMS[allergen])
    for preference in dietary_preferences or []:
        forbidden.update(DIETARY_TERMS[preference])
    if not forbidden:
        return True
    return not any(
        _contains_term(ingredient["name"], term)
        for ingredient in recipe.get("ingredients", [])
        for term in forbidden
    )

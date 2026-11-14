import re

ALIASES = {
    "курица": "chicken", "рис": "rice", "картофель": "potato", "помидор": "tomato",
    "яйцо": "egg", "сыр": "cheese", "молоко": "milk", "лук": "onion", "чеснок": "garlic",
    "chicken breast": "chicken", "chicken fillet": "chicken", "chicken breasts": "chicken",
    "chicken fillets": "chicken",
}
IRREGULAR = {"tomatoes": "tomato", "potatoes": "potato", "eggs": "egg"}

def normalize_ingredient(value: str) -> str:
    value = re.sub(r"\s+", " ", value.strip().lower())
    if value in ALIASES:
        return ALIASES[value]
    if value in IRREGULAR:
        return IRREGULAR[value]
    if value.endswith("s") and len(value) > 3 and not value.endswith("ss"):
        return value[:-1]
    return value

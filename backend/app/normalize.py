import re
from difflib import SequenceMatcher

ALIASES = {
    "курица": "chicken", "курицу": "chicken", "курицей": "chicken", "курицы": "chicken",
    "рис": "rice", "картофель": "potato", "картошка": "potato", "картошку": "potato",
    "помидор": "tomato", "помидоры": "tomato", "помидоров": "tomato",
    "яйцо": "egg", "яйца": "egg", "яйцо́": "egg", "сыр": "cheese", "сыра": "cheese",
    "молоко": "milk", "лук": "onion", "чеснок": "garlic", "фасоль": "green bean", "стручковая фасоль": "green bean",
    "говядина": "beef", "говядину": "beef", "свинина": "pork", "свинину": "pork",
    "морепродукты": "seafood", "кинза": "cilantro", "оливковое масло": "olive oil",
    "растительное масло": "vegetable oil", "зелёная фасоль": "green bean", "зеленая фасоль": "green bean",
    "креветки": "shrimp", "грибы": "mushroom", "гриб": "mushroom", "говяжий фарш": "beef mince",
    "chicken breast": "chicken", "chicken fillet": "chicken", "chicken breasts": "chicken",
    "chicken fillets": "chicken",
}
IRREGULAR = {"tomatoes": "tomato", "potatoes": "potato", "eggs": "egg", "green beans": "green bean",
             "kidney beans": "kidney bean", "black beans": "black bean", "white beans": "white bean",
             "mushrooms": "mushroom", "prawns": "prawn"}

def normalize_ingredient(value: str) -> str:
    value = re.sub(r"\s+", " ", value.strip().lower())
    if value in ALIASES:
        return ALIASES[value]
    if value in IRREGULAR:
        return IRREGULAR[value]
    if value.endswith("s") and len(value) > 3 and not value.endswith("ss"):
        return value[:-1]
    return value


def closest_known_ingredient(value: str, known: set[str]) -> str | None:
    """Return a high-confidence catalog ingredient for a likely typo."""
    term = re.sub(r"\s+", " ", value.strip().casefold())
    normalized = normalize_ingredient(term)
    known_normalized = {normalize_ingredient(item) for item in known}
    if normalized in known_normalized or len(term) < 3:
        return None

    forms: dict[str, str] = {}
    for item in known:
        forms[item.casefold()] = normalize_ingredient(item)
    for alias, target in ALIASES.items():
        canonical = normalize_ingredient(target)
        if canonical in known_normalized:
            forms[alias.casefold()] = canonical

    ranked: dict[str, float] = {}
    for form, canonical in forms.items():
        if len(form) < 3 or abs(len(form) - len(term)) > max(2, len(term) // 3):
            continue
        score = SequenceMatcher(None, term, form).ratio()
        ranked[canonical] = max(ranked.get(canonical, 0), score)
    matches = sorted(ranked.items(), key=lambda item: item[1], reverse=True)
    if not matches:
        return None
    threshold = 0.82 if len(term) <= 5 else 0.76
    if matches[0][1] < threshold:
        return None
    if len(matches) > 1 and matches[0][1] - matches[1][1] < 0.045:
        return None
    return matches[0][0]

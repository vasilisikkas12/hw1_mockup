"""Η "έξυπνη" λογική του mockup: πρόβλεψη λήξης και σύστημα προτάσεων."""
import unicodedata
from dataclasses import dataclass

from . import predictor
from .data import DEFAULT_FOOD, FOODS, FRIDGE, Food, Recipe

URGENT_DAYS = 3  # ≤ 3 μέρες = "λήγει σύντομα"


def food_info(name: str) -> Food:
    return FOODS.get(name, DEFAULT_FOOD)


# ----------------------- Predictive model (decision tree) ------------------
def base_days(name: str, location: str) -> int:
    """Τυπική διάρκεια ζωής από τον πίνακα (χρησιμοποιείται για τη μπάρα φρεσκάδας)."""
    info = food_info(name)
    return info.fridge_days if location == FRIDGE else info.counter_days


def predict_days(name: str, location: str, days_in: int, opened: bool = False,
                 temp_c: float = None) -> predictor.Prediction:
    """Πρόβλεψη του εκπαιδευμένου μοντέλου (βλ. ml/train.py)."""
    return predictor.predict(name, location, days_in, opened, temp_c)


def days_left(name: str, location: str, days_in: int, opened: bool = False,
              temp_c: float = None) -> int:
    return predict_days(name, location, days_in, opened, temp_c).days_left


def freshness(left: int, full_days: int = 10) -> float:
    """Φρεσκάδα από 0.0 (χαλασμένο) έως 1.0 (10 μέρες ή περισσότερες), για τη μπάρα προόδου."""
    return max(0.0, min(1.0, left / full_days))


def format_days(n: int) -> str:
    if n >= 15:
        return "15 μέρες ή περισσότερο"
    return "1 μέρα" if n == 1 else f"{n} μέρες"


# ------------------------- Recommender (mockup) ----------------------------
def normalize(text: str) -> str:
    """Πεζά, χωρίς τόνους, ώστε το «αυγα» να βρίσκει το «Αυγά»."""
    text = unicodedata.normalize("NFD", text.lower())
    return "".join(c for c in text if unicodedata.category(c) != "Mn").replace("ς", "σ")


@dataclass
class Match:
    recipe: Recipe
    have: list
    missing: list
    score: float
    urgent: bool


def recommend(recipes, user_ingredients, diet="Καμία", expiring=None, max_minutes=999,
              only_slugs=None, query="", require_match=True):
    """Επιστρέφει συνταγές ταξινομημένες κατά σειρά καταλληλότητας.

    score = 10 * (υλικά που έχεις) + 3 * επείγον (υλικά που λήγουν) - (υλικά που λείπουν)
    require_match=False: εμφανίζονται και συνταγές χωρίς κανένα υλικό σου (αρχική σελίδα).
    """
    expiring = expiring or {}
    q = normalize(query.strip())
    matches = []
    for r in recipes:
        if diet == "Vegan" and r.diet != "Vegan":
            continue
        if diet == "Vegetarian" and r.diet == "Καμία":
            continue
        if r.minutes > max_minutes:
            continue
        if only_slugs is not None and r.slug not in only_slugs:
            continue
        if q and q not in normalize(r.title + " " + " ".join(r.ingredients)):
            continue
        have = [i for i in r.ingredients if i in user_ingredients]
        missing = [i for i in r.ingredients if i not in user_ingredients]
        if require_match and not have:
            continue
        urgency = sum(URGENT_DAYS + 1 - expiring[i] for i in have if i in expiring)
        score = len(have) * 10 + urgency * 3 - len(missing)
        matches.append(Match(r, have, missing, score, urgency > 0))
    matches.sort(key=lambda m: (-m.score, m.recipe.minutes))
    return matches

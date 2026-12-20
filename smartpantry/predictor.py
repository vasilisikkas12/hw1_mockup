"""Σύνδεση της εφαρμογής με το εκπαιδευμένο decision tree (ml/spoilage_tree.joblib).

Η εφαρμογή ζητά πρόβλεψη με `predict(...)`. Αν το αρχείο του μοντέλου λείπει ή δεν φορτώνεται
(π.χ. άλλη έκδοση scikit-learn), το μοντέλο ξαναεκπαιδεύεται αυτόματα από το CSV. Αν και αυτό
αποτύχει, χρησιμοποιείται ο παλιός πίνακας διάρκειας ζωής (και η εφαρμογή το δηλώνει).
"""
from dataclasses import dataclass
from functools import lru_cache

from .data import COUNTER, FOODS, FRIDGE

OTHER = "Άλλο"
DEFAULT_TEMP = {FRIDGE: 4.0, COUNTER: 22.0}


@dataclass(frozen=True)
class Prediction:
    days_left: int          # 0 = χαλασμένο, 15 = 15 ή περισσότερες
    confidence: float       # πιθανότητα της προβλεπόμενης κλάσης (0..1), None αν δεν υπάρχει μοντέλο
    source: str             # "model" ή "table"


@lru_cache(maxsize=1)
def _load():
    """Επιστρέφει (pipeline, metrics) ή (None, None)."""
    try:
        import joblib
        from ml import config as C
    except Exception:
        return None, None
    try:
        bundle = joblib.load(C.MODEL_PATH)
        return bundle["pipeline"], bundle["metrics"]
    except Exception:
        pass
    try:  # λείπει ή είναι ασύμβατο: ξαναεκπαίδευση από το CSV
        from ml.train import train_and_save
        train_and_save(quiet=True, write_report=False)
        bundle = joblib.load(C.MODEL_PATH)
        return bundle["pipeline"], bundle["metrics"]
    except Exception:
        return None, None


def model_info():
    """Μετρικές του μοντέλου για το UI, ή None αν χρησιμοποιείται ο πίνακας."""
    return _load()[1]


def _table_days(food, location, days_in):
    info = FOODS.get(food)
    base = (info.fridge_days if location == FRIDGE else info.counter_days) if info else \
        (6 if location == FRIDGE else 2)
    return max(0, min(15, base - days_in))


@lru_cache(maxsize=4096)
def predict(food, location, days_in, opened=False, temp_c=None) -> Prediction:
    """Πρόβλεψη μέσω του δέντρου. Ένα τρόφιμο δεν γίνεται φρεσκότερο με τον χρόνο, οπότε το
    αποτέλεσμα περιορίζεται να μην ξεπερνά την πρόβλεψη των προηγούμενων ημερών (το δέντρο, όντας
    εκπαιδευμένο σε θορυβώδη δεδομένα, μπορεί να δώσει μικρές αντιφάσεις μεταξύ γειτονικών ημερών)."""
    raw = _predict_raw(food, location, int(days_in), opened, temp_c)
    if raw.source != "model" or days_in <= 0:
        return raw
    capped = min(_predict_raw(food, location, d, opened, temp_c).days_left
                 for d in range(int(days_in) + 1))
    return Prediction(min(raw.days_left, capped), raw.confidence, raw.source)


@lru_cache(maxsize=8192)
def _predict_raw(food, location, days_in, opened=False, temp_c=None) -> Prediction:
    if temp_c is None:
        temp_c = DEFAULT_TEMP[location]
    pipeline, _ = _load()
    if pipeline is None:
        return Prediction(_table_days(food, location, days_in), None, "table")
    import pandas as pd
    food_key = food if food in FOODS else OTHER
    from ml.features import add_features
    row = add_features(pd.DataFrame([{"food": food_key, "location": location, "days_in": int(days_in),
                                      "opened": int(bool(opened)), "temp_c": float(temp_c)}]))
    proba = pipeline.predict_proba(row)[0]
    best = int(proba.argmax())
    return Prediction(int(pipeline.classes_[best]), float(proba[best]), "model")

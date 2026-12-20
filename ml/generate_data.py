"""ΒΗΜΑ 1: δημιουργία συνθετικών δεδομένων αλλοίωσης τροφίμων.

Κάθε γραμμή είναι ένα τρόφιμο στο σπίτι: τι είναι, πού φυλάσσεται, πόσες μέρες είναι εκεί,
αν η συσκευασία είναι ανοιγμένη και τι θερμοκρασία έχει ο χώρος. Η «πραγματική» διάρκεια ζωής
προκύπτει από κανόνες (βασική διάρκεια × ανοιγμένο × θερμοκρασία) και θόρυβο.

    python -m ml.generate_data            # 60.000 γραμμές -> data/synthetic_spoilage.csv
"""
import argparse
import math

import numpy as np
import pandas as pd

from . import config as C
from smartpantry.data import COUNTER, FRIDGE


def true_days_left(food, location, days_in, opened, temp_c, rng):
    """Κανόνες του «κόσμου». Επιστρέφει πραγματικές μέρες που απομένουν (μπορεί να είναι ≤ 0)."""
    base = C.BASE_SHELF[food][0 if location == FRIDGE else 1]
    kind = "dry" if food in C.DRY_GOODS else "perishable"
    sens = C.SENSITIVITY[location][kind]
    temp_factor = min(1.3, max(0.2, 1.0 - sens * (temp_c - C.REF_TEMP[location])))
    opened_factor = C.OPENED_FACTOR[food] if opened else 1.0
    sigma = C.NOISE_OTHER if food == C.OTHER else C.NOISE
    shelf = base * opened_factor * temp_factor * rng.lognormal(0.0, sigma)
    return shelf - days_in


def sample_days_in(food, location, rng):
    """50%: ημέρες κοντά στη διάρκεια ζωής του τροφίμου (εκεί κρίνονται οι προβλέψεις).
    50%: ομοιόμορφα 0..15, όπως επιτρέπει το slider της εφαρμογής."""
    if rng.random() < 0.5:
        return int(rng.integers(0, C.MAX_DAYS_IN + 1))
    base = C.BASE_SHELF[food][0 if location == FRIDGE else 1]
    upper = C.MAX_DAYS_IN if base <= 0 else min(C.MAX_DAYS_IN, max(2, int(1.4 * base)))
    return int(rng.integers(0, upper + 1))


def generate(n=60000, seed=42):
    rng = np.random.default_rng(seed)
    rows = []
    for _ in range(n):
        food = rng.choice(C.FOOD_NAMES)
        p_fridge = 0.5 if food in C.DRY_GOODS else 0.8
        location = FRIDGE if rng.random() < p_fridge else COUNTER
        days_in = sample_days_in(food, location, rng)
        opened = int(rng.random() < 0.4)
        lo, hi = C.TEMP_RANGE[location]
        temp_c = round(float(rng.uniform(lo, hi)) * 2) / 2  # βήμα 0.5 °C
        left = true_days_left(food, location, days_in, opened, temp_c, rng)
        label = 0 if left <= 0 else int(min(max(math.floor(left), 1), C.MAX_CLASS))  # πλήρεις μέρες, συντηρητικά
        rows.append((food, location, days_in, opened, temp_c, round(left, 2), label))
    return pd.DataFrame(rows, columns=C.RAW_FEATURES + ["days_left_true", C.TARGET])


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=60000)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    df = generate(args.n, args.seed)
    C.DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(C.DATA_PATH, index=False)
    print(f"Δημιουργήθηκαν {len(df)} γραμμές -> {C.DATA_PATH}")
    print(df.head())
    print("\nΚατανομή κλάσεων (days_left_class):")
    print(df[C.TARGET].value_counts().sort_index().to_string())

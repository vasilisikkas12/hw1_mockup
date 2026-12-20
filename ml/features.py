"""Δημιουργία χαρακτηριστικών για το δέντρο (κοινό για εκπαίδευση και εφαρμογή)."""
import numpy as np

from . import config as C
from smartpantry.data import FRIDGE


def add_features(df):
    """Προσθέτει τη στήλη typical_left = τυπική διάρκεια ζωής του τροφίμου − μέρες που είναι ήδη εκεί.

    Δίνει στο δέντρο μια έτοιμη, μονότονη ποσότητα για να χαράξει τις τομές του (αντί να τη
    ξαναανακαλύπτει ξεχωριστά για κάθε τρόφιμο από λίγα δείγματα). Περιορίζεται σε [-15, 30].
    """
    out = df.copy()
    idx = np.where(out["location"] == FRIDGE, 0, 1)
    base = np.array([C.BASE_SHELF.get(f, C.BASE_SHELF[C.OTHER])[i] for f, i in zip(out["food"], idx)])
    out["typical_left"] = np.clip(base - out["days_in"], -15, 30)
    return out

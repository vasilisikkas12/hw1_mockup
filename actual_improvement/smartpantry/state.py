"""Κατάσταση συνεδρίας (st.session_state) και ενέργειες του χρήστη."""
import streamlit as st

from .data import ALL_INGREDIENTS, FRIDGE, PAGES, SAMPLE_FRIDGE, SAMPLE_RECEIPT
from .logic import days_left, food_info

ss = st.session_state

DEFAULTS = {
    "fridge": [],          # λίστα από dict: id, name, days_in, location
    "next_id": 1,
    "saved_kg": 0.0,
    "saved_eur": 0.0,
    "wasted_kg": 0.0,
    "processed_files": [],
    "page": PAGES[0],
    "goto": None,          # αίτημα αλλαγής σελίδας (εφαρμόζεται πριν το μενού)
    "ingredients": [],
    "favorites": [],
    "shopping": [],
    "flash": None,
}


def init_state():
    for key, value in DEFAULTS.items():
        if key not in ss:
            ss[key] = list(value) if isinstance(value, list) else value
    # Το Streamlit δεν επιτρέπει αλλαγή widget state αφού δημιουργηθεί το widget.
    if ss.goto:
        ss.page = ss.goto
        ss.goto = None


def reset_state():
    for key in list(DEFAULTS) + ["ingredients"]:
        ss.pop(key, None)


# ------------------------------ Ψυγείο -------------------------------------
def remaining(item) -> int:
    return days_left(item["name"], item["location"], item["days_in"])


def expiring_items(limit=3) -> dict:
    """Τρόφιμα του ψυγείου που λήγουν σύντομα: όνομα -> μέρες."""
    return {i["name"]: remaining(i) for i in ss.fridge if 0 < remaining(i) <= limit}


def add_item(name, days_in, location=FRIDGE):
    ss.fridge.append({"id": ss.next_id, "name": name, "days_in": days_in, "location": location})
    ss.next_id += 1


def go_to(page):
    ss.goto = page


def load_sample(kind):
    sample = SAMPLE_RECEIPT if kind == "receipt" else SAMPLE_FRIDGE
    for name, days in sample:
        add_item(name, days)
    ss.flash = f"✅ Προστέθηκαν {len(sample)} τρόφιμα στο ψυγείο σου."
    ss.goto = PAGES[1]


def _pop_item(item_id):
    item = next(i for i in ss.fridge if i["id"] == item_id)
    ss.fridge = [i for i in ss.fridge if i["id"] != item_id]
    return item


def use_item(item_id):
    item = _pop_item(item_id)
    info = food_info(item["name"])
    ss.saved_kg += info.kg
    ss.saved_eur += info.price
    ss.flash = f"👏 Μπράβο! Έσωσες {info.kg:.1f} kg και {info.price:.2f} € ({item['name']})."


def waste_item(item_id):
    item = _pop_item(item_id)
    info = food_info(item["name"])
    ss.wasted_kg += info.kg
    ss.flash = f"🗑️ Το '{item['name']}' καταγράφηκε ως σπατάλη ({info.kg:.1f} kg)."


# ------------------------------ Συνταγές -----------------------------------
def find_recipes_for(name):
    ss.ingredients = [name] if name in ALL_INGREDIENTS else []
    ss.goto = PAGES[2]


def use_whole_fridge():
    ss.ingredients = sorted({i["name"] for i in ss.fridge
                             if i["name"] in ALL_INGREDIENTS and remaining(i) > 0})


def toggle_favorite(slug):
    if slug in ss.favorites:
        ss.favorites.remove(slug)
    else:
        ss.favorites.append(slug)


# --------------------------- Λίστα αγορών ----------------------------------
def add_to_shopping(items):
    for name in items:
        if name not in ss.shopping:
            ss.shopping.append(name)
    ss.flash = "🛒 Προστέθηκε στη λίστα αγορών."


def remove_checked_shopping():
    done = [n for n in ss.shopping if ss.get(f"shop_{n}")]
    ss.shopping = [n for n in ss.shopping if n not in done]
    for n in done:
        ss.pop(f"shop_{n}", None)

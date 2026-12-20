"""Κατάσταση συνεδρίας (st.session_state) και ενέργειες του χρήστη."""
import streamlit as st

from .data import (ALL_INGREDIENTS, FRIDGE, PAGE_FRIDGE, PAGE_RECIPES, PAGES, SAMPLE_FRIDGE,
                   SAMPLE_RECEIPT)
from .logic import food_info, predict_days

ss = st.session_state

DEFAULTS = {
    "fridge": [],          # λίστα από dict: id, name, days_in, location, kg, price
    "next_id": 1,
    "saved_kg": 0.0,
    "saved_eur": 0.0,
    "wasted_kg": 0.0,
    "processed_files": [],
    "page": PAGE_RECIPES,  # αρχική σελίδα
    "goto": None,          # αίτημα αλλαγής σελίδας (εφαρμόζεται πριν το μενού)
    "ingredients": [],
    "favorites": [],
    "history": [],         # ιστορικό συνταγών που μαγείρεψε ο χρήστης (νεότερες πρώτα)
    "shopping": [],
    "flash": None,
    "fridge_temp": 4,      # ρυθμίσεις χώρων (°C), είσοδοι του μοντέλου
    "room_temp": 22,
}


def init_state():
    for key, value in DEFAULTS.items():
        if key not in ss:
            ss[key] = list(value) if isinstance(value, list) else value
    # Το Streamlit δεν επιτρέπει αλλαγή widget state αφού δημιουργηθεί το widget.
    if ss.goto in PAGES:
        ss.page = ss.goto
    ss.goto = None


def reset_state():
    for key in list(DEFAULTS) + ["ingredients", "recipe_search"]:
        ss.pop(key, None)


# ------------------------------ Ψυγείο -------------------------------------
def temp_for(location) -> float:
    return ss.fridge_temp if location == FRIDGE else ss.room_temp


def prediction(item):
    """Πρόβλεψη του μοντέλου για ένα τρόφιμο του ψυγείου."""
    return predict_days(item["name"], item["location"], item["days_in"],
                        item.get("opened", False), temp_for(item["location"]))


def remaining(item) -> int:
    return prediction(item).days_left


def expiring_items(limit=3) -> dict:
    """Τρόφιμα του ψυγείου που λήγουν σύντομα: όνομα -> μέρες."""
    return {i["name"]: remaining(i) for i in ss.fridge if 0 < remaining(i) <= limit}


def add_item(name, days_in, location=FRIDGE, kg=None, price=None, opened=False):
    info = food_info(name)
    ss.fridge.append({"id": ss.next_id, "name": name, "days_in": days_in, "location": location,
                      "opened": opened,
                      "kg": info.kg if kg is None else kg,
                      "price": info.price if price is None else price})
    ss.next_id += 1


def go_to(page):
    ss.goto = page


def load_sample(kind):
    sample = SAMPLE_RECEIPT if kind == "receipt" else SAMPLE_FRIDGE
    for name, days, opened in sample:
        add_item(name, days, opened=opened)
    ss.flash = f"✅ Προστέθηκαν {len(sample)} τρόφιμα στο ψυγείο σου."
    ss.goto = PAGE_FRIDGE


def _pop_item(item_id):
    item = next(i for i in ss.fridge if i["id"] == item_id)
    ss.fridge = [i for i in ss.fridge if i["id"] != item_id]
    return item


def use_item(item_id):
    item = _pop_item(item_id)
    ss.saved_kg += item["kg"]
    ss.saved_eur += item["price"]
    ss.flash = f"👏 Μπράβο! Έσωσες {item['kg']:.2f} kg και {item['price']:.2f} € ({item['name']})."


def waste_item(item_id):
    item = _pop_item(item_id)
    ss.wasted_kg += item["kg"]
    ss.flash = f"🗑️ Το '{item['name']}' καταγράφηκε ως σπατάλη ({item['kg']:.2f} kg)."


# ------------------------------ Συνταγές -----------------------------------
def find_recipes_for(name):
    ss.ingredients = [name] if name in ALL_INGREDIENTS else []
    ss.recipe_search = ""
    ss.goto = PAGE_RECIPES


def use_whole_fridge():
    ss.ingredients = sorted({i["name"] for i in ss.fridge
                             if i["name"] in ALL_INGREDIENTS and remaining(i) > 0})


def toggle_favorite(slug):
    if slug in ss.favorites:
        ss.favorites.remove(slug)
    else:
        ss.favorites.append(slug)


def cook_recipe(slug):
    ss.history.insert(0, slug)
    ss.flash = "👩‍🍳 Καλή όρεξη! Η συνταγή προστέθηκε στο ιστορικό σου."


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

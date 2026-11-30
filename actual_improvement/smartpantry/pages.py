"""Οι τέσσερις σελίδες της εφαρμογής."""
import streamlit as st

from . import state
from .data import (ALL_INGREDIENTS, COUNTER, DIETS, FOODS, FRIDGE, OTHER_FOOD, PAGES,
                   RECIPE_IMAGES_DIR, RECIPES, SAMPLES_DIR)
from .logic import (URGENT_DAYS, base_days, days_left, food_info, format_days, freshness,
                    recommend)

ss = st.session_state


# ------------------------------ Προσθήκη -----------------------------------
def page_add():
    st.header("Γρήγορη Καταχώρηση")

    mode = st.radio("Τι θα σκανάρεις;", ["🧾 Απόδειξη", "🧊 Φωτογραφία ψυγείου/ντουλαπιού"],
                    horizontal=True)
    kind = "receipt" if mode.startswith("🧾") else "fridge"
    st.write("Ανέβασε μια φωτογραφία και το AI (mockup) θα αναγνωρίσει τα τρόφιμα.")

    uploaded = st.file_uploader("Ανέβασε φωτογραφία", type=["jpg", "jpeg", "png"])
    if uploaded:
        st.image(uploaded, caption="Προεπισκόπηση εικόνας", width=200)
        file_key = f"{uploaded.name}-{uploaded.size}-{kind}"
        if file_key not in ss.processed_files:
            ss.processed_files.append(file_key)
            state.load_sample(kind)
            st.rerun()

    st.button("✨ Δεν έχεις φωτογραφία; Δοκίμασε με δείγμα", on_click=state.load_sample, args=(kind,))
    sample_file = SAMPLES_DIR / ("sample_receipt.png" if kind == "receipt" else "sample_fridge.png")
    with st.expander("🖼️ Δείγμα φωτογραφίας για δοκιμή"):
        st.image(str(sample_file), caption="Κάνε δεξί κλικ → αποθήκευση και ανέβασέ την παραπάνω.",
                 width=240)

    st.divider()
    st.subheader("✍️ Ή πρόσθεσε χειροκίνητα")
    choice = st.selectbox("Τρόφιμο", list(FOODS) + [OTHER_FOOD])
    name = choice
    if choice == OTHER_FOOD:
        name = st.text_input("Πληκτρολόγησε το τρόφιμο:").strip().capitalize()
    location = st.radio("Πού το φυλάς;", [FRIDGE, COUNTER], horizontal=True)
    days_in = st.slider("Πόσες μέρες το έχεις ήδη;", 0, 15, 0)

    if name:
        left = days_left(name, location, days_in)
        icon = food_info(name).icon
        if choice == OTHER_FOOD:
            st.caption("ℹ️ Για άγνωστα τρόφιμα η εκτίμηση είναι γενική.")
        if left > URGENT_DAYS:
            st.success(f"{icon} {name}: ασφαλές για ακόμα **{format_days(left)}**.")
        elif left > 0:
            st.warning(f"{icon} {name}: χαλάει σε **{format_days(left)}**. Μαγείρεψέ το σύντομα!")
        else:
            st.error(f"{icon} {name}: πιθανότατα έχει χαλάσει. Έλεγξέ το προσεκτικά.")

    if st.button("➕ Πρόσθεσε στο ψυγείο", type="primary"):
        if name:
            state.add_item(name, days_in, location)
            ss.flash = f"Προστέθηκε: {name}"
            ss.goto = PAGES[1]
            st.rerun()
        else:
            st.error("Παρακαλώ πληκτρολόγησε ένα τρόφιμο.")


# ------------------------------- Ψυγείο ------------------------------------
def page_fridge():
    st.header("Το Ψυγείο μου")
    st.write("Τα τρόφιμα που θα χαλάσουν πρώτα εμφανίζονται στην κορυφή.")

    if not ss.fridge:
        st.info("Το ψυγείο σου είναι άδειο. Πρόσθεσε τρόφιμα για να δεις πότε θα χαλάσουν.")
        st.button("📸 Πήγαινε στην Προσθήκη", on_click=state.go_to, args=(PAGES[0],))
        st.button("✨ Φόρτωσε δείγμα απόδειξης", on_click=state.load_sample, args=("receipt",))
        return

    for item in sorted(ss.fridge, key=state.remaining):
        icon = food_info(item["name"]).icon
        left = state.remaining(item)
        label = f"{icon} **{item['name']}** · {item['location']} · "
        with st.container(border=True):
            if left > URGENT_DAYS:
                st.success(label + f"ασφαλές για **{format_days(left)}**")
            elif left > 0:
                st.warning(label + f"χαλάει σε **{format_days(left)}** ⚠️")
            else:
                st.error(label + "πιθανότατα έχει χαλάσει")
            st.progress(freshness(item["name"], item["location"], item["days_in"]),
                        text="Φρεσκάδα")
            b1, b2, b3 = st.columns(3)
            if left > 0 and item["name"] in ALL_INGREDIENTS:
                b1.button("🍳 Συνταγές", key=f"find{item['id']}",
                          on_click=state.find_recipes_for, args=(item["name"],))
            if left > 0:
                b2.button("✅ Το χρησιμοποίησα", key=f"use{item['id']}",
                          on_click=state.use_item, args=(item["id"],))
            b3.button("🗑️ Το πέταξα", key=f"waste{item['id']}",
                      on_click=state.waste_item, args=(item["id"],))


# ------------------------------ Συνταγές -----------------------------------
def page_recipes():
    st.header("Έξυπνες Προτάσεις")
    st.write("Βρες γρήγορες και εύκολες συνταγές. Ακόμα και με 1 υλικό!")

    expiring = state.expiring_items(URGENT_DAYS)
    if expiring:
        st.info(f"⏰ Λήγουν σύντομα στο ψυγείο σου: **{', '.join(sorted(expiring))}**. "
                "Οι συνταγές που τα χρησιμοποιούν εμφανίζονται πρώτες.")

    if any(i["name"] in ALL_INGREDIENTS for i in ss.fridge):
        st.button("🧊 Χρήση όλων των υλικών του ψυγείου μου", on_click=state.use_whole_fridge)

    user_ingredients = st.multiselect("Τι υλικά έχεις διαθέσιμα;", ALL_INGREDIENTS, key="ingredients")
    c1, c2 = st.columns(2)
    diet_icons = {"Καμία": "🍽️ Καμία", "Vegetarian": "🥗 Vegetarian", "Vegan": "🌱 Vegan"}
    diet = c1.selectbox("Διατροφή", DIETS, format_func=lambda d: diet_icons.get(d, d))
    max_minutes = c2.slider("Μέγιστος χρόνος (λεπτά)", 5, 30, 30, step=5)
    only_favs = st.checkbox("⭐ Μόνο αγαπημένες")

    if not user_ingredients:
        st.caption("Επίλεξε τουλάχιστον ένα υλικό για να δεις προτάσεις.")
        return

    matches = recommend(RECIPES, user_ingredients, diet, expiring, max_minutes,
                        ss.favorites if only_favs else None)
    if diet != "Καμία":
        st.caption(f"Διατροφικό φίλτρο: {diet}")

    if not matches:
        if diet != "Καμία" or max_minutes < 30 or only_favs:
            st.info("Δεν βρέθηκε συνταγή με αυτά τα υλικά και φίλτρα. Δοκίμασε να χαλαρώσεις τα φίλτρα.")
        else:
            st.info("Δεν βρέθηκε συνταγή για αυτά τα υλικά. Δοκίμασε να προσθέσεις κι άλλα.")
        return

    for m in matches:
        r = m.recipe
        title = f"{'⏰ ' if m.urgent else ''}{r.icon} {r.title} · έχεις: {', '.join(m.have)}"
        title += f" · λείπουν: {', '.join(m.missing)}" if m.missing else " · έχεις όλα τα υλικά ✅"
        with st.expander(title):
            st.image(str(RECIPE_IMAGES_DIR / f"{r.slug}.png"), width="stretch")
            if m.urgent:
                st.markdown('<span class="tag-urgent">Αξιοποιεί υλικό που λήγει σύντομα</span>',
                            unsafe_allow_html=True)
            st.markdown(f"**Υλικά:** {', '.join(r.ingredients)}  \n**Χρόνος:** {r.minutes} λεπτά")
            st.markdown(f"**Εκτέλεση:** {r.steps}")
            b1, b2 = st.columns(2)
            is_fav = r.slug in ss.favorites
            b1.button("⭐ Αγαπημένη" if is_fav else "☆ Αγαπημένη", key=f"fav_{r.slug}",
                      on_click=state.toggle_favorite, args=(r.slug,))
            if m.missing:
                b2.button("🛒 Στη λίστα αγορών", key=f"cart_{r.slug}",
                          on_click=state.add_to_shopping, args=(m.missing,))


# ----------------------------- Λίστα αγορών --------------------------------
def page_shopping():
    st.header("Λίστα Αγορών")
    if not ss.shopping:
        st.info("Η λίστα είναι άδεια. Από μια συνταγή πάτα «🛒 Στη λίστα αγορών» για τα υλικά που σου λείπουν.")
        st.button("🍳 Πήγαινε στις Συνταγές", on_click=state.go_to, args=(PAGES[2],))
        return
    st.write("Τσέκαρε ό,τι αγόρασες.")
    for name in ss.shopping:
        st.checkbox(f"{food_info(name).icon} {name}", key=f"shop_{name}")
    st.button("✅ Αφαίρεση τσεκαρισμένων", on_click=state.remove_checked_shopping)

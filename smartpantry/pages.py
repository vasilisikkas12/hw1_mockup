"""Οι τέσσερις σελίδες της εφαρμογής."""
import streamlit as st

from . import state
from .data import (ALL_INGREDIENTS, COUNTER, DIETS, FOODS, FRIDGE, OTHER_FOOD, PAGE_ADD,
                   PAGE_FRIDGE, PAGE_RECIPES, RECIPE_IMAGES_DIR, RECIPES, SAMPLES_DIR)
from .logic import (URGENT_DAYS, food_info, format_days, freshness, predict_days,
                    recommend)

ss = st.session_state


def model_note(pred, temp_c=None):
    """Μικρή σημείωση για την προέλευση της εκτίμησης."""
    if pred.source != "model":
        return "ℹ️ Εκτίμηση από πίνακα τυπικών τιμών (το μοντέλο δεν είναι διαθέσιμο)."
    note = f"🤖 Εκτίμηση decision tree · βεβαιότητα {pred.confidence:.0%}"
    return note + (f" · {temp_c:g} °C" if temp_c is not None else "")


RECIPES_BY_SLUG = {r.slug: r for r in RECIPES}


# ------------------------- Αρχική: Συνταγές --------------------------------
def page_recipes():
    st.header("Τι θα μαγειρέψουμε σήμερα;")
    query = st.text_input("🔍 Αναζήτηση συνταγής ή υλικού", key="recipe_search",
                          placeholder="π.χ. αυγά, ομελέτα, μήλο…")

    expiring = state.expiring_items(URGENT_DAYS)
    if expiring:
        st.info(f"⏰ Λήγουν σύντομα στο ψυγείο σου: **{', '.join(sorted(expiring))}**. "
                "Οι συνταγές που τα χρησιμοποιούν εμφανίζονται πρώτες.")

    with st.expander("🧺 Φιλτράρισμα με τα υλικά που έχεις", expanded=bool(ss.ingredients)):
        if any(i["name"] in ALL_INGREDIENTS for i in ss.fridge):
            st.button("🧊 Χρήση όλων των υλικών του ψυγείου μου", on_click=state.use_whole_fridge)
        st.multiselect("Τι υλικά έχεις διαθέσιμα;", ALL_INGREDIENTS, key="ingredients")

    c1, c2 = st.columns(2)
    diet = c1.selectbox("Διατροφή", list(DIETS), format_func=DIETS.get)
    max_minutes = c2.slider("Μέγιστος χρόνος (λεπτά)", 5, 30, 30, step=5)
    only_favs = st.checkbox("⭐ Μόνο αγαπημένες")

    explicit = bool(ss.ingredients)
    fridge_names = {i["name"] for i in ss.fridge if state.remaining(i) > 0}
    pool = set(ss.ingredients) if explicit else fridge_names

    matches = recommend(RECIPES, pool, diet, expiring, max_minutes,
                        ss.favorites if only_favs else None, query, require_match=explicit)

    if explicit:
        st.subheader("Αποτελέσματα")
    elif fridge_names:
        st.subheader("Προτάσεις βάσει του ψυγείου σου")
    else:
        st.subheader("Προτεινόμενες συνταγές")
        st.caption("Πρόσθεσε τρόφιμα στο ψυγείο σου για προσωποποιημένες προτάσεις.")
        st.button("📸 Πρόσθεσε τρόφιμα", on_click=state.go_to, args=(PAGE_ADD,))

    if diet != "Καμία":
        st.caption(f"Διατροφικό φίλτρο: {DIETS[diet]}")

    if not matches:
        st.info("Δεν βρέθηκε συνταγή με αυτά τα υλικά και φίλτρα. Δοκίμασε να χαλαρώσεις τα φίλτρα.")
    for m in matches:
        _recipe_card(m)

    if ss.history:
        with st.expander(f"📖 Ιστορικό μαγειρικής ({len(ss.history)})"):
            for slug in ss.history:
                r = RECIPES_BY_SLUG[slug]
                st.markdown(f"- {r.icon} {r.title}")


def _recipe_card(m):
    r = m.recipe
    title = f"{'⏰ ' if m.urgent else ''}{r.icon} {r.title} · {r.minutes}'"
    if m.have:
        title += f" · έχεις: {', '.join(m.have)}"
    title += f" · λείπουν: {', '.join(m.missing)}" if m.missing else " · έχεις όλα τα υλικά ✅"
    with st.expander(title):
        st.image(str(RECIPE_IMAGES_DIR / f"{r.slug}.png"), width="stretch")
        if m.urgent:
            st.markdown('<span class="tag-urgent">Αξιοποιεί υλικό που λήγει σύντομα</span>',
                        unsafe_allow_html=True)
        st.markdown(f"**Υλικά:** {', '.join(r.ingredients)}  \n**Χρόνος:** {r.minutes} λεπτά")
        st.markdown("**Εκτέλεση:**  \n" + "  \n".join(f"{n}. {s}" for n, s in enumerate(r.steps, 1)))
        b1, b2, b3 = st.columns(3)
        b1.button("👩‍🍳 Το μαγείρεψα", key=f"cook_{r.slug}",
                  on_click=state.cook_recipe, args=(r.slug,))
        b2.button("⭐ Αγαπημένη" if r.slug in ss.favorites else "☆ Αγαπημένη", key=f"fav_{r.slug}",
                  on_click=state.toggle_favorite, args=(r.slug,))
        if m.missing:
            b3.button("🛒 Στη λίστα", key=f"cart_{r.slug}",
                      on_click=state.add_to_shopping, args=(m.missing,))


# ------------------------------ Προσθήκη -----------------------------------
def page_add():
    st.header("Γρήγορη Καταχώρηση")

    mode = st.radio("Τι θα σκανάρεις;", ["🧾 Απόδειξη", "🧊 Φωτογραφία ψυγείου/ντουλαπιού"],
                    horizontal=True)
    kind = "receipt" if mode.startswith("🧾") else "fridge"
    st.write("Ανέβασε μια φωτογραφία και το AI (mockup) θα αναγνωρίσει τα τρόφιμα.")

    uploaded = st.file_uploader("Ανέβασε φωτογραφία", type=["jpg", "jpeg", "png"])
    if uploaded:
        file_key = f"{uploaded.name}-{uploaded.size}-{kind}"
        if file_key not in ss.processed_files:
            ss.processed_files.append(file_key)
            state.load_sample(kind)
            st.rerun()

    st.button("✨ Δεν έχεις φωτογραφία; Δοκίμασε με δείγμα", on_click=state.load_sample, args=(kind,))
    sample_file = SAMPLES_DIR / ("sample_receipt.png" if kind == "receipt" else "sample_fridge.png")
    with st.expander("🖼️ Δείγμα φωτογραφίας για δοκιμή"):
        st.image(str(sample_file), caption="Κάνε δεξί κλικ → αποθήκευση και ανέβασέ την παραπάνω.",
                 width=200)

    st.divider()
    st.subheader("✍️ Ή πρόσθεσε χειροκίνητα")
    choice = st.selectbox("Τρόφιμο", list(FOODS) + [OTHER_FOOD])
    name = choice
    if choice == OTHER_FOOD:
        name = st.text_input("Πληκτρολόγησε το τρόφιμο:").strip().capitalize()
    location = st.radio("Πού το φυλάς;", [FRIDGE, COUNTER], horizontal=True)
    days_in = st.slider("Πόσες μέρες το έχεις ήδη;", 0, 15, 0)
    opened = st.checkbox("📭 Η συσκευασία είναι ανοιγμένη")

    info = food_info(name) if name else None
    with st.expander("⚖️ Ποσότητα και τιμή (προαιρετικά)"):
        st.caption("Χρησιμοποιούνται για τα στατιστικά «Έσωσες» και «Γλίτωσες» όταν το χρησιμοποιήσεις.")
        kg = st.number_input("Ποσότητα (kg)", 0.05, 20.0, float(info.kg if info else 0.5),
                             step=0.05, key=f"kg_{name}")
        price = st.number_input("Τιμή (€)", 0.0, 200.0, float(info.price if info else 2.0),
                                step=0.1, key=f"price_{name}")

    if name:
        temp = state.temp_for(location)
        pred = predict_days(name, location, days_in, opened, temp)
        left = pred.days_left
        if choice == OTHER_FOOD:
            st.caption("ℹ️ Για άγνωστα τρόφιμα η εκτίμηση είναι γενική.")
        if left > URGENT_DAYS:
            st.success(f"{info.icon} {name}: ασφαλές για ακόμα **{format_days(left)}**.")
        elif left > 0:
            st.warning(f"{info.icon} {name}: χαλάει σε **{format_days(left)}**. Μαγείρεψέ το σύντομα!")
            if name in ALL_INGREDIENTS:
                st.button(f"🍳 Δες συνταγές με {name}", on_click=state.find_recipes_for, args=(name,))
        else:
            st.error(f"{info.icon} {name}: πιθανότατα έχει χαλάσει. Έλεγξέ το προσεκτικά.")
        st.caption(model_note(pred, temp) + " (άλλαξε τη θερμοκρασία από το μενού ☰)")

    if st.button("➕ Πρόσθεσε στο ψυγείο", type="primary"):
        if name:
            state.add_item(name, days_in, location, kg, price, opened)
            ss.flash = f"Προστέθηκε: {name}"
            ss.goto = PAGE_FRIDGE
            st.rerun()
        else:
            st.error("Παρακαλώ πληκτρολόγησε ένα τρόφιμο.")


# ------------------------------- Ψυγείο ------------------------------------
def page_fridge():
    st.header("Το Ψυγείο μου")
    st.write("Τα τρόφιμα που θα χαλάσουν πρώτα εμφανίζονται στην κορυφή.")

    if not ss.fridge:
        st.info("Το ψυγείο σου είναι άδειο. Πρόσθεσε τρόφιμα για να δεις πότε θα χαλάσουν.")
        st.button("📸 Πήγαινε στην Προσθήκη", on_click=state.go_to, args=(PAGE_ADD,))
        st.button("✨ Φόρτωσε δείγμα απόδειξης", on_click=state.load_sample, args=("receipt",))
        return

    for item in sorted(ss.fridge, key=state.remaining):
        icon = food_info(item["name"]).icon
        pred = state.prediction(item)
        left = pred.days_left
        opened_txt = " · ανοιγμένο" if item.get("opened") else ""
        label = f"{icon} **{item['name']}** · {item['location']}{opened_txt} · {item['kg']:.2f} kg · "
        with st.container(border=True):
            if left > URGENT_DAYS:
                st.success(label + f"ασφαλές για **{format_days(left)}**")
            elif left > 0:
                st.warning(label + f"χαλάει σε **{format_days(left)}** ⚠️")
            else:
                st.error(label + "πιθανότατα έχει χαλάσει")
            st.progress(freshness(left), text="Φρεσκάδα")
            st.caption(model_note(pred))
            b1, b2, b3 = st.columns(3)
            if left > 0 and item["name"] in ALL_INGREDIENTS:
                b1.button("🍳 Συνταγές", key=f"find{item['id']}",
                          on_click=state.find_recipes_for, args=(item["name"],))
            if left > 0:
                b2.button("✅ Το χρησιμοποίησα", key=f"use{item['id']}",
                          on_click=state.use_item, args=(item["id"],))
            b3.button("🗑️ Το πέταξα", key=f"waste{item['id']}",
                      on_click=state.waste_item, args=(item["id"],))


# ----------------------------- Λίστα αγορών --------------------------------
def page_shopping():
    st.header("Λίστα Αγορών")
    if not ss.shopping:
        st.info("Η λίστα είναι άδεια. Από μια συνταγή πάτα «🛒 Στη λίστα» για τα υλικά που σου λείπουν.")
        st.button("🍳 Πήγαινε στις Συνταγές", on_click=state.go_to, args=(PAGE_RECIPES,))
        return
    st.write("Τσέκαρε ό,τι αγόρασες.")
    for name in ss.shopping:
        st.checkbox(f"{food_info(name).icon} {name}", key=f"shop_{name}")
    st.button("✅ Αφαίρεση τσεκαρισμένων", on_click=state.remove_checked_shopping)

"""SmartPantry V2 - σημείο εκκίνησης.  Εκτέλεση:  streamlit run app.py"""
import streamlit as st

st.set_page_config(
    page_title="SmartPantry",
    page_icon="🍏",
    layout="centered",
    initial_sidebar_state="collapsed",  # στο κινητό το sidebar δεν καλύπτει την οθόνη
)

from smartpantry import pages, state  # noqa: E402  (μετά το set_page_config)
from smartpantry.data import ASSETS_DIR, IMAGES_DIR, PAGES  # noqa: E402

state.init_state()
ss = st.session_state

st.markdown(f"<style>{(ASSETS_DIR / 'style.css').read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True)

# ------------------------------ Sidebar ------------------------------------
with st.sidebar:
    st.image(str(IMAGES_DIR / "logo.png"), width=80)
    st.title("Το Προφίλ μου")
    st.write("### 🏆 Αυτόν τον μήνα")
    c1, c2 = st.columns(2)
    c1.metric("Έσωσες", f"{ss.saved_kg:.1f} kg",
              help="Φαγητό που χρησιμοποίησες πριν χαλάσει (πατώντας «Το χρησιμοποίησα»).")
    c2.metric("Γλίτωσες", f"{ss.saved_eur:.2f} €",
              help="Εκτιμώμενη αξία του φαγητού που έσωσες, με βάση μέσες τιμές super market.")
    st.caption(f"🗑️ Σπατάλη: {ss.wasted_kg:.1f} kg")
    st.caption("Τα στατιστικά ξεκινούν από 0 και ενημερώνονται όταν σημειώνεις τι έκανες με κάθε τρόφιμο.")
    st.divider()
    with st.expander("ℹ️ Πώς δουλεύει"):
        st.markdown("1. **Πρόσθεσε** τρόφιμα (φωτογραφία ή χειροκίνητα).\n"
                    "2. Δες στο **Ψυγείο** πότε θα χαλάσει το καθένα.\n"
                    "3. Πάτα **Συνταγές** και μαγείρεψε πριν χαλάσει.")
    if st.button("🔄 Επαναφορά demo"):
        state.reset_state()
        st.rerun()

# ------------------------------- Header ------------------------------------
st.image(str(IMAGES_DIR / "hero.png"), width="stretch")
st.title("SmartPantry")
st.write("**Η έξυπνη εφαρμογή που σε βοηθά να μη χαλάς φαγητό:** "
         "προβλέπει πότε θα χαλάσουν τα τρόφιμά σου και σου προτείνει συνταγές με ό,τι έχεις.")
st.caption("① Πρόσθεσε → ② Δες πότε χαλάνε → ③ Μαγείρεψε")

st.radio("Μενού", PAGES, key="page", horizontal=True, label_visibility="collapsed")

if ss.flash:
    st.toast(ss.flash)
    ss.flash = None

{PAGES[0]: pages.page_add, PAGES[1]: pages.page_fridge,
 PAGES[2]: pages.page_recipes, PAGES[3]: pages.page_shopping}[ss.page]()

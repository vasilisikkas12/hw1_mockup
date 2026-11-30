# HW2: User Feedback & Mockup V2 Report

**App Name:** SmartPantry  
**Author / Team:** Βασίλης-Θεόδωρος Ίκκας (`333/3230056`)  
**Repository:** https://github.com/vasilisikkas12/hw1_mockup  

---

## 1. Overview of the Review Process

To evaluate Version 1 (V1) of the **SmartPantry** interactive mockup, we contacted all five assigned reviewer teams from the course assignment sheet (`Reviewers.xlsx`), added their members as collaborators to the private GitHub repository, and asked them to test the Streamlit prototype locally on both desktop and mobile viewport widths prior to conducting one-on-one interviews.

* **Completed Reviews & Interviews (4 / 5 teams):**
  1. **Team 2 – Παρασκευοπούλου Ευσταθία Αικατερίνη (`333/3230158`)**
  2. **Team 3 – Κωνσταντινίδης Γρηγόριος (`314/5230076`)** *(reviewed by team member Έλενα Σιαβέλη)*
  3. **Team 4 – Παπαγεωργίου Αθανάσιος (`333/3230150`)**
  4. **Team 5 – Δούκα Ηλέκτρα-Μαρία (`314/5230034`)** *(Ομάδα 42)*
* **Unresponsive Team (1 / 5 teams):**
  * **Team 1 – Αθανασίου Ρήγας Ελευθέριος (`314/5230003`)**: Contacted via university channels with repository access instructions and a follow-up reminder, but no response was received prior to finalizing V2.

---

## 2. Interview Findings by Reviewer Team

### Team 1: Αθανασίου Ρήγας Ελευθέριος (`314/5230003`)
* **Status:** No response received after initial outreach and follow-up message.

---

### Team 2: Παρασκευοπούλου Ευσταθία Αικατερίνη (`333/3230158`)
* **Perceived Target Audience & Purpose:** Households—specifically university students, young couples, and families—who frequently discard food because they forget what is in their fridge. The team immediately understood the dual purpose (spoilage prediction + recipe suggestions to reduce waste) from the subtitle and the 3-tab structure.
* **First Actions & Setup Experience:**
  * Cloned and ran the app locally on both desktop and mobile-width viewports.
  * Identified critical setup bugs in V1: `README.md` listed the run command *before* `pip install`, had an unclosed Markdown code block at the end, and used Windows-only `py -m`. Furthermore, `requirements.txt` contained shell commands (`cd folder`, `py -m streamlit run app.py`) instead of Python package names, causing `pip install -r requirements.txt` to fail.
  * Inside the app, tested the **Spoilage Prediction** tab with raw chicken bought today and found the dropdown, slider, and color-coded warning intuitive.
* **Pain Points & Confusion:**
  1. **Disconnected Tabs & Missing "My Fridge" View:** Uploading an image claimed items were added to a "digital fridge," yet no fridge inventory existed anywhere and items did not carry over to the Prediction or Recipes tabs. Similarly, the expiry warning advised finding recipes immediately, but had no button linking to the Recipes tab, and the recommender ignored expiration urgency.
  2. **Recipe Matching & Logic Bugs:** Selecting only apples suggested *"Pancakes 2 Υλικών"* without indicating that eggs were missing; *"Αλεύρι"* (flour) could be selected even though no recipe used it; and when zero recipes matched with no dietary filter active, the app misleadingly suggested removing the diet filter.
  3. **Shelf-Life Model Simplifications:** *"Other"* foods always returned a flat 6-day estimate, and the storage slider did not differentiate between fridge and room-temperature counter storage.
  4. **Unexplained Sidebar Metrics & Mobile Layout:** The static `"4.2 kg"` and `"24 €"` sidebar metrics lacked context (saved vs. wasted, timeframe). On mobile widths, the expanded sidebar covered the entire screen and truncated the third tab title. Minor Greek grammar issues were also noted (`"1 επιλεγμένα υλικά"`).
* **Suggested Additions:**
  * A unified **"My Fridge"** inventory view sorted by urgency, with a direct *"Find recipes"* action per item.
  * Full ingredient breakdown per recipe showing **what you have** vs. **what is missing**, plus a **Shopping List** generated from missing ingredients.
  * **"I used it / I threw it away"** actions so kg/€ statistics reflect real user decisions rather than static numbers.
  * Push notifications one day before an item spoils.

---

### Team 3: Κωνσταντινίδης Γρηγόριος (`314/5230076`) – Reviewer: Έλενα Σιαβέλη
* **Perceived Target Audience:** Primarily university students and individuals living on a tight budget who have limited cooking experience and struggle to manage food shelf life before items spoil.
* **First Actions:** Uploaded a receipt photo in the Quick Add tab to test automatic item recognition.
* **Pain Points & Confusion:**
  1. **Unclear Metrics (kg & Monetary Values):** Seeing kilograms of food and euro amounts in the sidebar without explanation was confusing—it was unclear what those numbers represented, how they were calculated, or why they mattered to the user.
  2. **Basic Visual Design:** The V1 interface felt overly plain and utilitarian; a warmer, more modern and engaging visual design would motivate users to keep using the app on their phones.
* **Suggested Additions:**
  * **Fridge & Pantry Photo Scanning:** Beyond scanning paper receipts, allow users to take a photo of their open fridge or pantry so the app recognizes existing ingredients automatically without manual entry.

---

### Team 4: Παπαγεωργίου Αθανάσιος (`333/3230150`)
* **Perceived Target Audience:** People who want to organize their household groceries better, reduce food waste, and monitor their consumption habits through statistics.
* **First Actions:** Tested the **Quick Add** receipt upload feature, which worked smoothly and was easy to understand.
* **Pain Points & Confusion:**
  1. **Dated/Minimal UI & Missing Option Icons:** Overall navigation was clear, but the visual styling felt overly simple/dated, and personalization options (e.g., dietary preferences) lacked icons for quick visual scanning.
  2. **Oversized Uploaded Image Preview:** Displaying the uploaded receipt screenshot at full container width took up unnecessary vertical screen space.
* **Suggested Additions:**
  * A dedicated **"Digital Fridge"** tab displaying all available household items in one centralized place.
  * More detailed recipe execution instructions and a **cooked recipe history** view.

---

### Team 5: Δούκα Ηλέκτρα-Μαρία (`314/5230034`) – Ομάδα 42
* **Perceived Target Audience & Purpose:** Households, students, and anyone who shops at the supermarket; aims to suggest recipes based on available groceries to prevent food waste.
* **First Actions:** Spent the first few seconds figuring out what the app does, as the brand name *"SmartPantry"* alone was not immediately self-explanatory without reading the subtitle.
* **Pain Points & Confusion:**
  1. **Hardcoded Sidebar Statistics:** The pre-filled numbers (`4.2 kg`, `24 €`) in the left sidebar did not make sense initially because they appeared before the user had performed any action.
  2. **Lack of Visual Assets:** The UI was very bare and lacked images (e.g., recipe photos, branding visuals).

---

## 3. Summary of Key Recurring Themes

1. **Need for a Connected End-to-End Workflow (4/4 teams):** Reviewers wanted a central **Digital Fridge** state (`st.session_state`) connecting photo/manual input $ightarrow$ expiration tracking $ightarrow$ urgency-aware recipe recommendations $ightarrow$ consumption tracking.
2. **Confusion Around Sidebar Statistics (3/4 teams):** Pre-populated `4.2 kg` and `24 €` metrics without context confused users. Metrics needed to start at `0` and dynamically reflect user actions (`Used` vs. `Wasted`) with clear labels and tooltips.
3. **Visual Polish & Mobile Responsiveness (4/4 teams):** V1 lacked images, custom styling, and mobile-first layout defaults (expanded sidebar blocking mobile screens, oversized upload previews).
4. **Recommender Transparency & Completeness (2/4 teams):** Users needed to see which recipe ingredients they already owned vs. which were missing, and edge cases (such as flour having no recipes or misleading filter warnings) needed fixing.

---

## 4. Decisions & Changes Implemented in V2

### Summary Decision Matrix

| # | Reviewer Feedback / Suggestion | Raised By | Status | Implementation & Justification |
| :--- | :--- | :--- | :--- | :--- |
| 1 | Fix `requirements.txt` & `README.md` setup order/commands | Team 2 | **Implemented** | Replaced shell commands in `requirements.txt` with `streamlit>=1.50`; reordered `README.md` steps, closed code blocks, and added cross-platform run commands (`Windows`, `macOS`, `Linux`). |
| 2 | Add unified **"🧊 Ψυγείο" (My Fridge)** tab with `st.session_state` | Teams 2, 4 | **Implemented** | Built a stateful fridge inventory (`smartpantry/state.py`, `pages.py`) sorted by remaining days (most urgent first), complete with visual freshness progress bars. |
| 3 | Connect Upload $ightarrow$ Fridge $ightarrow$ Recipes workflow | Teams 2, 3, 4 | **Implemented** | Photo uploads and manual entries now populate the Digital Fridge; each expiring item has a **"🍳 Συνταγές"** button that jumps directly to Recipes with that ingredient pre-selected, plus a **"🧊 Χρήση όλων των υλικών του ψυγείου μου"** button. |
| 4 | Add **Fridge / Pantry photo scan mode** & sample images | Team 3 | **Implemented** | Added a mode toggle (`🧾 Απόδειξη` vs. `🧊 Φωτογραφία ψυγείου/ντουλαπιού`) with built-in sample images (`assets/samples/`) and one-click demo loading. |
| 5 | Make **Sidebar Statistics** dynamic (starting at `0`) & clearly explained | Teams 2, 3, 5 | **Implemented** | Reset initial stats to `0.0 kg` / `0.00 €`, renamed labels to **"Έσωσες"** and **"Γλίτωσες"** with `help` tooltips, added waste tracking (`🗑️ Σπατάλη`), and wired updates to **"✅ Το χρησιμοποίησα"** / **"🗑️ Το πέταξα"** buttons on each fridge item. |
| 6 | Upgrade **Recommender** with expiry priority, have/missing breakdown & flour recipe | Teams 2, 4 | **Implemented** | Updated scoring (`10 * have + 3 * urgency - missing`), displayed `έχεις: ... · λείπουν: ...` in recipe headers, added *"Τηγανίτες με Μέλι"* (using `Αλεύρι`), fixed filter warning logic, and added prep time (`minutes`) + diet icons. |
| 7 | Add **Shopping List ("🛒 Λίστα")** from missing recipe ingredients | Team 2 | **Implemented** | Added a 4th tab (`🛒 Λίστα`) and a **"🛒 Στη λίστα αγορών"** button inside each recipe card to collect and check off missing items. |
| 8 | Distinguish **Fridge vs. Counter** storage in shelf-life model | Team 2 | **Implemented** | Replaced the single slider with a storage selector (`Ψυγείο` vs. `Πάγκος`) backed by distinct shelf-life values per food in `smartpantry/data.py`. |
| 9 | Modernize **UI with custom images, CSS, icons & mobile-collapsed sidebar** | Teams 2, 3, 4, 5 | **Implemented** | Set `initial_sidebar_state="collapsed"`, added custom CSS (`assets/style.css`), app logo, hero banner, 12 custom recipe illustrations, compact upload thumbnails (`width=200`), and clearer value-proposition header copy. |
| 10 | Real Computer Vision recognition of open fridge/pantry photos | Team 3 | **Not Implemented** | Out of scope for a UI mockup; requires training/hosting a multi-object CV model prone to occlusion errors. Simulated cleanly with realistic receipt and fridge sample presets. |
| 11 | Native mobile **Push Notifications** 1 day before spoilage | Team 2 | **Not Implemented** | Streamlit web apps do not support native OS background push notifications; addressed visually via top-of-list urgency sorting and warning badges (`⚠️`). |
| 12 | Dedicated **Cooked Recipe History** tab | Team 4 | **Not Implemented** | Adding a 5th navigation tab would crowd the horizontal mobile tab bar (already flagged by Team 2). Implemented lightweight **⭐ Favorites** (`Μόνο αγαπημένες`) filtering instead. |

---

### Detailed Breakdown of V2 Architecture & Improvements

To keep the V2 codebase clean and extensible for future semester milestones, the monolithic V1 `app.py` was refactored into modular packages:
* `app.py`: Configures `initial_sidebar_state="collapsed"`, loads `assets/style.css`, renders the hero banner and self-explanatory subtitle, and manages the dynamic sidebar metrics (`Έσωσες`, `Γλίτωσες`, `Σπατάλη`) with a `🔄 Επαναφορά demo` button.
* `smartpantry/data.py`: Stores structured `Food` dataclasses (with both `fridge_days` and `counter_days`, weight `kg`, and average `price`) and 12 `Recipe` entries (including recipes utilizing `Αλεύρι` and `Ψάρι`, preparation minutes, and step-by-step instructions).
* `smartpantry/logic.py`: Implements location-aware `days_left()` / `freshness()` calculations and the urgency-weighted `recommend()` scoring algorithm (`score = 10 * have + 3 * urgency - missing`).
* `smartpantry/state.py`: Manages `st.session_state` across all four views (`📸 Προσθήκη`, `🧊 Ψυγείο`, `🍳 Συνταγές`, `🛒 Λίστα`), connecting uploaded samples, fridge item consumption/waste actions, recipe ingredient pre-selection, favorites, and shopping list items.
* `smartpantry/pages.py`: Implements the 4 user-facing pages with compact image previews (`width=200`), diet icons, recipe imagery, and accurate empty-state/filter messaging.

---

### Justification for Suggestions Not Implemented

1. **Real-Time Computer Vision Fridge/Pantry Recognition (Team 3):** Implementing an actual multi-object detection pipeline capable of identifying partially occluded groceries inside refrigerators or cabinets requires a dedicated ML backend and labeled dataset beyond the scope of an interactive mockup. Instead, V2 provides both **Receipt** and **Fridge/Pantry** scan modes with realistic sample images and instant state population so users can experience the exact intended workflow.
2. **Native Push Notifications Before Expiration (Team 2):** Because the mockup is built in Python/Streamlit and runs in a browser rather than as a compiled iOS/Android binary, OS-level background push notifications are not supported. V2 compensates within the app by automatically sorting the Digital Fridge by shortest remaining shelf life and highlighting urgent items ($\le 3$ days) with warning banners and priority recipe ranking.
3. **Separate Recipe Cooking History Tab (Team 4):** Team 2 specifically noted that tab titles get truncated on narrow mobile screens. Adding a 5th tab for cooking history would worsen horizontal congestion on mobile viewports. Instead, V2 introduces a one-click **⭐ Αγαπημένη** toggle and **⭐ Μόνο αγαπημένες** filter inside the Recipes view, allowing users to revisit preferred meals without complicating navigation.

# SmartPantry – HW2 Report (Mockup V1 → V2)

**Student:** Ikkas Vasileios-Theodoros (333/3230056)
**Repo:** https://github.com/vasilisikkas12/hw1_mockup
**App:** SmartPantry, a mobile app that reduces household food waste. It has a *predictive model* (days until a food spoils) and a *recommender system* (recipes from the ingredients you have, prioritising those that expire soon). Both are simulated in the mockup.

## 1. Method

The repo link was sent to the 5 assigned reviewer teams. Each team used the app first and then gave feedback by answering the interview questions (target audience, first action, confusing points, look and organisation, missing features). Answers were collected in writing. All five teams replied.

| # | Reviewer team | Format |
|---|---|---|
| 1 | Konstantinidis Grigorios's team (written by Elena Siaveli) | Free-text email |
| 2 | Team 42: Douka Electra-Maria | Free-text |
| 3 | Paraskevopoulou Efstathia Aikaterini (Effie Paraskevopoulou, 333/3230158) | Structured answers to the 5 questions |
| 4 | Athanasios Papageorgiou (333/3230150) | Free-text |
| 5 | Athanasiou Rigas Eleftherios (314/5230003) | Structured answers to the 5 questions, with a screenshot |

## 2. What each team told us

### Team 1 – Konstantinidis' team (Elena Siaveli)
- **Audience:** students on a low budget, with little cooking experience, who struggle to track food shelf life.
- **Confusing:** the kg and € figures after uploading a receipt. It was not clear what they mean or how they are computed.
- **Design:** looks too basic. Wants a more modern, lively, "fun" interface so people keep the app installed.
- **Missing:** scan the fridge or pantry with the camera (not only the receipt) so ingredients are recognised automatically and recipes suggested.

### Team 2 – Team 42 (Douka Electra-Maria)
- **Audience:** households, students, and anyone who shops at the supermarket.
- **First action:** tried to work out what the app does, because the name is not clear.
- **Confusing:** the sidebar statistics and money figures were pre-filled before the user did anything, and did not seem related to the app's purpose.
- **Design:** very plain; should add images.

### Team 3 – Effie Paraskevopoulou
- **Audience:** households (students, young couples, families) who throw away food because they forget what is in the fridge. The purpose was clear within seconds.
- **First action:** getting the app to run failed. README steps were in the wrong order, the last code block was never closed, `requirements.txt` contained shell commands, and `py -m` only works on Windows. The spoilage tab itself was very easy to use.
- **Confusing:**
  - the photo upload says items were "added to the digital fridge", but no fridge exists;
  - the three tabs are not connected (the recipe tab does not know that chicken is about to spoil);
  - "Pancakes" is suggested for apples but needs eggs, and nothing says so;
  - flour has no recipe, yet the app tells you to remove the diet filter even when none is active;
  - "Other" food always gives 6 days, and fridge vs counter is not distinguished;
  - the sidebar stats are unexplained.
- **Design:** clean; the add → check → cook order is good. On a phone the sidebar covers the whole screen and the third tab name is cut off. Wording: "1 επιλεγμένα υλικά", "Εφαρμογή φίλτρου: Καμία".
- **Missing:** a "My fridge" list sorted by urgency; a "Find recipes" button on an expiring item; notification the day before spoilage; shopping list of missing ingredients; "I used it / I threw it away" buttons so statistics reflect real actions.

### Team 4 – Athanasios Papageorgiou
- **Audience:** people who want to organise food better, cut waste and see their consumption in the stats.
- **First action:** Quick Add via receipt. Easy, no problems.
- **Design:** simple but a bit dated. Wants icons next to options in the personalisation settings.
- **Missing:**
  - a separate digital-fridge tab with everything the user has at home;
  - the screenshot shown after uploading a receipt is too large and should be smaller;
  - more detailed recipe instructions;
  - a recipe history.

### Team 5 – Athanasiou Rigas Eleftherios
- **Audience:** young people living alone who do not eat much and risk food rotting. A secondary audience is the family member who cooks, since cooking for more people leads to larger quantities and more waste.
- **First action:** checked how long fresh milk opened two days ago will last. Easy.
- **Confusing:** the purpose of the profile statistics. He expected to enter the product size and price and have the app compute the money and quantity saved.
- **Design:** simple and practical. Suggested the home page should start with a recipe search bar and suggested recipes, with Quick Add second (the first contact is currently an empty page); a more pleasant palette with warm, light colours; more images.
- **Missing:** the text "Find recipes now" in the spoilage warning should be a link to recipes for that food. Extra idea: a social section where users upload their own recipes.

## 3. Decisions and justification

### Implemented in V2

| Feedback | Raised by | What we did and why |
|---|---|---|
| Stats unexplained and pre-filled | 1, 2, 3, 5 | The most repeated complaint, so top priority. Stats now start at **0**, have explanatory tooltips ("Έσωσες" / "Γλίτωσες" / "Σπατάλη"), and change only when the user presses **"Το χρησιμοποίησα"** or **"Το πέταξα"** on a food. This answers Team 3's request for real-action statistics. |
| User-entered quantity and price | 5 | Manual add now has optional fields for kg and €. The saved/wasted stats use these values (typical defaults otherwise). |
| No fridge view; upload connects to nothing | 3, 4 | New **"Ψυγείο"** tab listing all foods with days left, a freshness bar, sorted by urgency. Photo upload (or the sample button) fills it. After an upload the app jumps to this tab. |
| Tabs not connected; "Find recipes now" should link | 3, 5 | Each fridge item has a **"Συνταγές"** button that opens the recipe page with that ingredient pre-selected. The spoilage preview on the Add page has the same button. The recommender ranks recipes that use soon-to-expire ingredients first (marked ⏰). |
| Home page should have search and suggestions | 5 | **Recipes is now the home page**, with a search bar (accent-insensitive, matches titles and ingredients) and suggestions, based on the fridge when it has items. Quick Add moved to second place. This slightly differs from Team 3's praise of the add → check → cook order, but the flow is kept by buttons that link the pages, and an empty first screen is a worse first impression. |
| Missing ingredients not shown; flour has no recipe; misleading filter message | 3 | Titles show "έχεις: … · λείπουν: …". Added recipes so every ingredient has at least one. The "relax filters" message appears only when filters are active. |
| "Other" food always 6 days; fridge vs counter | 3 | 13 foods with separate fridge and counter shelf life; a **Ψυγείο / Πάγκος** selector; the "Other" option says clearly that the estimate is generic. |
| Sidebar covers phone screen; tab names cut off | 3 | Sidebar starts collapsed, diet filter moved to the recipe page, tab names shortened. Checked at a 390 px phone width. |
| Design too plain; warm palette; images; icons | 1, 2, 4, 5 | Warm light theme (`.streamlit/config.toml`), banner and logo, an image for every recipe, an emoji icon for every food, icons next to the diet options (🍽️ / 🥚 / 🌱). The images are generated emoji illustrations, not photos. |
| More detailed recipe steps | 4 | Each recipe now has 2–4 numbered steps with quantities and times. |
| Recipe history | 4 | **"Το μαγείρεψα"** button adds to a "Ιστορικό μαγειρικής" list on the home page. |
| Screenshot after upload too large | 4 | The app no longer shows the uploaded image; it goes straight to the fridge list. The sample photo preview is small (200 px). |
| Unclear name and purpose | 2 | Name kept. A one-sentence description and a three-step line ("Πρόσθεσε → Δες πότε χαλάνε → Μαγείρεψε") were added at the top, plus an "ℹ️ Πώς δουλεύει" panel. |
| Shopping list of missing ingredients | 3 | New **"Λίστα"** tab. "🛒 Στη λίστα" on a recipe adds its missing ingredients; items can be checked off. |
| Wording errors | 3 | Fixed "1 επιλεγμένα υλικά" and "Εφαρμογή φίλτρου: Καμία" (now "Διατροφικό φίλτρο: …", shown only when active). |
| README and install problems | 3 | README rewritten (install first, closed code blocks, Windows / macOS / Linux commands). `requirements.txt` contains only package names. |
| Extra beyond feedback | us | Recipe time filter and favourites (⭐). Added because the recipe page now has many items to filter. |

### Not implemented, and why

| Feedback | Raised by | Reason |
|---|---|---|
| Real camera scan of fridge or pantry with automatic recognition | 1 | Real image recognition needs a trained vision model and is outside the scope of a mockup. As a middle step, upload now offers *Receipt* or *Fridge photo* modes with different simulated results, and a sample photo to try. Planned for a later version. |
| Notification the day before spoilage | 3 | Push notifications cannot be done in a Streamlit mockup. The same information is shown with ⏰ flags and a top banner on the recipe page. Future work, once there is a real mobile app. |
| Social section where users upload their own recipes | 5 | Needs accounts, storage and moderation, which is a backend feature. It also changes the app's focus from waste reduction to a recipe community. Kept as future work. |
| Audience suggestions (young people living alone; family cook as secondary) | 5 | No code change needed. This refines our personas, which we will use in the next phases. |

## 4. Summary of changes V1 → V2

- Tabs: 3 independent demos → 4 connected pages (Συνταγές, Προσθήκη, Ψυγείο, Λίστα).
- Statistics: fixed numbers → driven by user actions, with optional quantity and price.
- Recommender: ingredient matching only → also prioritises expiring ingredients, shows missing ones, supports search and time filter.
- Predictor: one fixed estimate → separate fridge / counter shelf life for 13 foods.
- Code: single file → `app.py` + `smartpantry/` package + `assets/` (images, CSS, samples).
- Docs: README rewritten, this report added.

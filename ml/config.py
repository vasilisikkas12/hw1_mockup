"""Κοινές ρυθμίσεις για τη δημιουργία δεδομένων και την εκπαίδευση του μοντέλου."""
from pathlib import Path

from smartpantry.data import COUNTER, FOODS, FRIDGE

ROOT = Path(__file__).resolve().parent.parent
DATA_PATH = ROOT / "data" / "synthetic_spoilage.csv"
MODEL_PATH = ROOT / "ml" / "spoilage_tree.joblib"
REPORT_PATH = ROOT / "docs" / "model_report.md"
TREE_PLOT_PATH = ROOT / "docs" / "decision_tree_top.png"

OTHER = "Άλλο"                      # κατηγορία για τρόφιμα που δεν υπάρχουν στη λίστα
FOOD_NAMES = list(FOODS) + [OTHER]
RAW_FEATURES = ["food", "location", "days_in", "opened", "temp_c"]   # στήλες του CSV
FEATURES = RAW_FEATURES + ["typical_left"]                            # είσοδοι του δέντρου
TARGET = "days_left_class"          # 0 = χαλασμένο, 1..14 = πλήρεις μέρες, 15 = 15 ή περισσότερες
MAX_CLASS = 15

# Βασική διάρκεια ζωής (ψυγείο, πάγκος) σε μέρες. Το «Άλλο» είναι γενική εκτίμηση.
BASE_SHELF = {name: (f.fridge_days, f.counter_days) for name, f in FOODS.items()}
BASE_SHELF[OTHER] = (6, 2)

DRY_GOODS = {"Ζυμαρικά", "Αλεύρι", "Ρύζι", "Μέλι"}  # ξηρά τρόφιμα, ελάχιστα ευαίσθητα στη θερμοκρασία

# Ανοιγμένη συσκευασία: πολλαπλασιαστής της διάρκειας ζωής
OPENED_FACTOR = {"Γάλα": 0.45, "Τυρί": 0.65, "Κοτόπουλο": 0.7, "Ψάρι": 0.7, "Αυγά": 0.85,
                 "Μέλι": 1.0, "Ζυμαρικά": 0.9, "Αλεύρι": 0.8, "Ρύζι": 0.9, "Ψωμί": 0.6,
                 "Πιπεριές": 0.7, "Ντομάτες": 0.75, "Μήλα": 0.8, OTHER: 0.8}

# Θερμοκρασία αναφοράς και ευαισθησία: ποσοστό διάρκειας που χάνεται ανά °C πάνω από την αναφορά
REF_TEMP = {FRIDGE: 4.0, COUNTER: 20.0}
SENSITIVITY = {FRIDGE: {"perishable": 0.07, "dry": 0.01},
               COUNTER: {"perishable": 0.05, "dry": 0.01}}
TEMP_RANGE = {FRIDGE: (1.0, 10.0), COUNTER: (16.0, 30.0)}

NOISE = 0.12         # σχετικός θόρυβος στη διάρκεια ζωής
NOISE_OTHER = 0.25   # μεγαλύτερη αβεβαιότητα για «Άλλο»
MAX_DAYS_IN = 15     # όπως το slider της εφαρμογής

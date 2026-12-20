"""ΒΗΜΑ 2: εκπαίδευση του decision tree (CART) στα συνθετικά δεδομένα.

Το δέντρο ταξινομεί κάθε τρόφιμο σε μία από 16 κλάσεις: 0 = χαλασμένο, 1..14 = πλήρεις μέρες που
απομένουν, 15 = 15 ή περισσότερες. Χρησιμοποιεί το Gini index, όπως στο μάθημα.

    python -m ml.train        # διαβάζει data/synthetic_spoilage.csv, γράφει ml/spoilage_tree.joblib
"""
import sys

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder
from sklearn.tree import DecisionTreeClassifier, export_text, plot_tree

from . import config as C
from .features import add_features
from .generate_data import generate

STATUS_NAMES = ["Χαλασμένο (0)", "Σύντομα (1-3)", "Ασφαλές (4+)"]


def status_of(days):
    """0 = χαλασμένο, 1 = λήγει σύντομα (1-3 μέρες), 2 = ασφαλές (4+)."""
    days = np.asarray(days)
    return np.where(days <= 0, 0, np.where(days <= 3, 1, 2))


def build_pipeline(max_depth):
    prep = ColumnTransformer(
        [("food", OneHotEncoder(handle_unknown="ignore"), ["food"]),
         ("loc", OneHotEncoder(), ["location"])],
        remainder="passthrough")  # days_in, opened, temp_c, typical_left
    tree = DecisionTreeClassifier(criterion="gini", max_depth=max_depth,
                                  min_samples_leaf=10, random_state=0)
    return Pipeline([("prep", prep), ("tree", tree)])


def choose_depth(X, y, depths=(4, 6, 8, 10, 12, 14, 16, 18, 20, 24)):
    """5-fold cross validation. Επιλέγει το μικρότερο βάθος που είναι σχεδόν τόσο καλό όσο το καλύτερο."""
    scores = {d: cross_val_score(build_pipeline(d), X, y, cv=5).mean() for d in depths}
    best = max(scores.values())
    chosen = min(d for d, s in scores.items() if s >= best - 0.005)
    return chosen, scores


def train_and_save(quiet=False, write_report=True):
    if not C.DATA_PATH.exists():
        C.DATA_PATH.parent.mkdir(parents=True, exist_ok=True)
        generate().to_csv(C.DATA_PATH, index=False)
    df = pd.read_csv(C.DATA_PATH)
    df = add_features(df)
    X, y = df[C.FEATURES], df[C.TARGET]
    X_tr, X_te, y_tr, y_te = train_test_split(X, y, test_size=0.2, random_state=0)

    depth, cv_scores = choose_depth(X_tr, y_tr)
    model = build_pipeline(depth).fit(X_tr, y_tr)
    pred = model.predict(X_te)

    metrics = {
        "n_train": len(X_tr), "n_test": len(X_te), "max_depth": depth,
        "n_leaves": int(model.named_steps["tree"].get_n_leaves()),
        "exact_accuracy": float(accuracy_score(y_te, pred)),
        "within_1_day": float(np.mean(np.abs(pred - y_te) <= 1)),
        "mae_days": float(np.mean(np.abs(pred - y_te))),
        "status_accuracy": float(accuracy_score(status_of(y_te), status_of(pred))),
        "cv_scores": {int(k): float(v) for k, v in cv_scores.items()},
        "sklearn_version": sklearn.__version__,
    }
    cm = confusion_matrix(status_of(y_te), status_of(pred), labels=[0, 1, 2])
    # Σημασία κάθε αρχικής στήλης (αθροίζοντας τα one-hot)
    names = model.named_steps["prep"].get_feature_names_out()
    imp = model.named_steps["tree"].feature_importances_
    importances = {f: 0.0 for f in C.FEATURES}
    for n, v in zip(names, imp):
        raw = n.split("__", 1)[1]
        key = next((f for f in C.FEATURES if raw == f or raw.startswith(f + "_")), raw)
        importances[key] += float(v)
    metrics["importances"] = importances

    joblib.dump({"pipeline": model, "metrics": metrics}, C.MODEL_PATH)
    if write_report:
        _write_report(model, metrics, cm, X.columns.tolist())
    if not quiet:
        print(f"Βάθος δέντρου: {depth} ({metrics['n_leaves']} φύλλα)")
        print(f"Ακρίβεια ακριβώς σωστής μέρας: {metrics['exact_accuracy']:.1%}")
        print(f"Σφάλμα το πολύ 1 μέρα:         {metrics['within_1_day']:.1%}")
        print(f"Μέσο απόλυτο σφάλμα:           {metrics['mae_days']:.2f} μέρες")
        print(f"Ακρίβεια κατάστασης (3 τάξεις): {metrics['status_accuracy']:.1%}")
        print(f"Αποθηκεύτηκε: {C.MODEL_PATH}")
    return metrics


def _write_report(model, m, cm, columns):
    tree = model.named_steps["tree"]
    feat_names = model.named_steps["prep"].get_feature_names_out()
    text = export_text(tree, feature_names=[n.split("__", 1)[1] for n in feat_names], max_depth=3)
    lines = [
        "# Αναφορά μοντέλου: πρόβλεψη λήξης (Decision Tree)", "",
        f"Δεδομένα: `data/synthetic_spoilage.csv` ({m['n_train'] + m['n_test']} συνθετικές γραμμές), "
        f"{m['n_train']} για εκπαίδευση και {m['n_test']} για έλεγχο.", "",
        "## Αποτελέσματα στο test set", "",
        "| Μέτρο | Τιμή |", "|---|---|",
        f"| Ακριβώς σωστή πρόβλεψη μέρας | {m['exact_accuracy']:.1%} |",
        f"| Σφάλμα το πολύ 1 μέρα | {m['within_1_day']:.1%} |",
        f"| Μέσο απόλυτο σφάλμα | {m['mae_days']:.2f} μέρες |",
        f"| Σωστή κατάσταση (χαλασμένο / σύντομα / ασφαλές) | {m['status_accuracy']:.1%} |",
        f"| Βάθος δέντρου / φύλλα | {m['max_depth']} / {m['n_leaves']} |", "",
        "## Επιλογή βάθους (5-fold cross validation, ακρίβεια)", "",
        "| max_depth | cv accuracy |", "|---|---|",
        *[f"| {d} | {s:.3f} |" for d, s in m["cv_scores"].items()], "",
        "## Πίνακας σύγχυσης κατάστασης (γραμμές: πραγματικό, στήλες: πρόβλεψη)", "",
        "| | " + " | ".join(STATUS_NAMES) + " |", "|---|---|---|---|",
        *[f"| {STATUS_NAMES[i]} | " + " | ".join(str(int(v)) for v in cm[i]) + " |" for i in range(3)], "",
        "## Σημασία χαρακτηριστικών", "",
        "| Χαρακτηριστικό | Σημασία |", "|---|---|",
        *[f"| {k} | {v:.1%} |" for k, v in sorted(m["importances"].items(), key=lambda kv: -kv[1])], "",
        "## Τα πρώτα επίπεδα του δέντρου", "", "```", text.rstrip(), "```", "",
    ]
    C.REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    C.REPORT_PATH.write_text("\n".join(lines), encoding="utf-8")
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(18, 8))
        plot_tree(tree, max_depth=3, feature_names=[n.split("__", 1)[1] for n in feat_names],
                  filled=True, fontsize=7, ax=ax, class_names=[str(c) for c in tree.classes_])
        fig.savefig(C.TREE_PLOT_PATH, dpi=110, bbox_inches="tight")
        plt.close(fig)
    except ImportError:
        pass  # το γράφημα είναι προαιρετικό


if __name__ == "__main__":
    train_and_save()
    sys.exit(0)

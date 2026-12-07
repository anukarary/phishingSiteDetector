#test.csv өгөгдөл дээр гурван model-оо шалгана.

from pathlib import Path

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    ConfusionMatrixDisplay
)

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "models"
RESULT_DIR = BASE_DIR / "results"

RESULT_DIR.mkdir(exist_ok=True)

# 1. Load ensemble model

bundle = joblib.load(
    MODEL_DIR / "ensemble.pkl"
)

rf_model = bundle["random_forest"]
xgb_model = bundle["xgboost"]

FEATURES = bundle["features"]

RF_WEIGHT = bundle["rf_weight"]
XGB_WEIGHT = bundle["xgb_weight"]
THRESHOLD = bundle["threshold"]

# 2. Load unseen test dataset

test_df = pd.read_csv(
    DATA_DIR / "test.csv"
)

X_test = test_df[FEATURES]
y_test = test_df["label"]

print("Test samples:", len(X_test))
print("Total features:", len(FEATURES))

# 3. Check domain leakage

train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")

train_domains = set(train_df["domain_group"])
val_domains = set(val_df["domain_group"])
test_domains = set(test_df["domain_group"])

assert not train_domains & test_domains
assert not val_domains & test_domains
assert not train_domains & val_domains

print("Domain overlap: 0")

# 4. Model predictions

rf_prob = rf_model.predict_proba(X_test)[:, 1]

xgb_prob = xgb_model.predict_proba(X_test)[:, 1]

ensemble_prob = (
    RF_WEIGHT * rf_prob
    + XGB_WEIGHT * xgb_prob
)

# 5. Evaluate models

def evaluate(name, probabilities):

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_test,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "Model": name,
        "Accuracy": accuracy_score(
            y_test, predictions
        ),
        "Precision": precision_score(
            y_test, predictions, zero_division=0
        ),
        "Recall": recall_score(
            y_test, predictions, zero_division=0
        ),
        "F1-score": f1_score(
            y_test, predictions, zero_division=0
        ),
        "ROC-AUC": roc_auc_score(
            y_test, probabilities
        ),
        "TN": tn,
        "FP": fp,
        "FN": fn,
        "TP": tp,
        "Total Errors": fp + fn
    }

results = [
    evaluate("Random Forest", rf_prob),
    evaluate("XGBoost", xgb_prob),
    evaluate("Ensemble", ensemble_prob)
]

results_df = pd.DataFrame(results)

print("\nFINAL TEST RESULTS")

print(results_df.to_string(
    index=False,
    float_format=lambda x: f"{x:.6f}"
))

# 6. Save final results

results_df.to_csv(
    RESULT_DIR / "final_test_results.csv",
    index=False
)

# 7. Save confusion matrices

models = {
    "Random Forest": rf_prob,
    "XGBoost": xgb_prob,
    "Ensemble": ensemble_prob
}

for name, probabilities in models.items():

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    ConfusionMatrixDisplay.from_predictions(
        y_test,
        predictions,
        labels=[0, 1],
        display_labels=["Legitimate", "Phishing"],
        cmap="Blues"
    )

    plt.title(f"{name} - Test Set")
    plt.tight_layout()

    filename = name.lower().replace(" ", "_")

    plt.savefig(
        RESULT_DIR / f"{filename}_test_matrix.png",
        dpi=200
    )

    plt.close()

# 8. Compare total errors

plt.figure(figsize=(8, 5))

plt.bar(
    results_df["Model"],
    results_df["Total Errors"]
)

plt.ylabel("Number of Errors")
plt.title("Final Test - Model Error Comparison")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "final_error_comparison.png",
    dpi=200
)

plt.close()

print("\nFinal evaluation completed!")
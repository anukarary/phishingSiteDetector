#soft ensemble буюу random forest болон xgboost-г нэгтгэж таамаглалын дунджийг авна.
from pathlib import Path

import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report,
    ConfusionMatrixDisplay
)

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "models"
RESULT_DIR = BASE_DIR / "results"

RESULT_DIR.mkdir(exist_ok=True)

# 1. Load trained models

rf_model = joblib.load(
    MODEL_DIR / "random_forest.pkl"
)

xgb_model = joblib.load(
    MODEL_DIR / "xgboost.pkl"
)

FEATURES = joblib.load(
    MODEL_DIR / "feature_names.pkl"
)

assert len(FEATURES) == 26

assert list(rf_model.classes_) == [0, 1]
assert list(xgb_model.classes_) == [0, 1]

# 2. Load validation dataset

val_df = pd.read_csv(
    DATA_DIR / "validation.csv"
)

X_val = val_df[FEATURES]
y_val = val_df["label"]

# 3. Get probabilities

rf_prob = rf_model.predict_proba(X_val)[:, 1]

xgb_prob = xgb_model.predict_proba(X_val)[:, 1]

# 4. Soft Voting Ensemble

RF_WEIGHT = 0.5
XGB_WEIGHT = 0.5
THRESHOLD = 0.5

ensemble_prob = (
    RF_WEIGHT * rf_prob
    + XGB_WEIGHT * xgb_prob
)

ensemble_pred = (
    ensemble_prob >= THRESHOLD
).astype(int)

# 5. Evaluation function

def evaluate(name, y_true, probabilities):

    predictions = (
        probabilities >= THRESHOLD
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y_true,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "Model": name,
        "Accuracy": accuracy_score(
            y_true, predictions
        ),
        "Precision": precision_score(
            y_true, predictions,
            zero_division=0
        ),
        "Recall": recall_score(
            y_true, predictions,
            zero_division=0
        ),
        "F1-score": f1_score(
            y_true, predictions,
            zero_division=0
        ),
        "ROC-AUC": roc_auc_score(
            y_true, probabilities
        ),
        "False Positives": fp,
        "False Negatives": fn
    }

# 6. Compare all three models

results = [
    evaluate("Random Forest", y_val, rf_prob),
    evaluate("XGBoost", y_val, xgb_prob),
    evaluate("Ensemble", y_val, ensemble_prob)
]

results_df = pd.DataFrame(results)

print("\nMODEL COMPARISON")

print(
    results_df.to_string(
        index=False,
        float_format=lambda x: f"{x:.6f}"
    )
)

results_df.to_csv(
    RESULT_DIR / "model_comparison.csv",
    index=False
)

# 7. Ensemble classification report

print("\nENSEMBLE CLASSIFICATION REPORT")

print(classification_report(
    y_val,
    ensemble_pred,
    labels=[0, 1],
    target_names=["Legitimate", "Phishing"],
    digits=6,
    zero_division=0
))

# 8. Confusion matrix

ConfusionMatrixDisplay.from_predictions(
    y_val,
    ensemble_pred,
    labels=[0, 1],
    display_labels=["Legitimate", "Phishing"],
    cmap="Blues"
)

plt.title("Ensemble - Validation")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "ensemble_confusion_matrix.png",
    dpi=200
)

plt.close()

# 9. Model comparison chart

metrics = [
    "Accuracy",
    "Precision",
    "Recall",
    "F1-score",
    "ROC-AUC"
]

results_df.set_index("Model")[metrics].plot(
    kind="bar",
    figsize=(12, 6),
    rot=0
)

plt.ylim(0, 1.05)
plt.ylabel("Score")
plt.title("Model Performance Comparison")
plt.legend(loc="lower right")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "model_comparison.png",
    dpi=200
)

plt.close()

# 10. Save ensemble bundle

ensemble = {
    "random_forest": rf_model,
    "xgboost": xgb_model,
    "features": FEATURES,
    "rf_weight": RF_WEIGHT,
    "xgb_weight": XGB_WEIGHT,
    "threshold": THRESHOLD
}

joblib.dump(
    ensemble,
    MODEL_DIR / "ensemble.pkl"
)

print("\nEnsemble saved successfully!")

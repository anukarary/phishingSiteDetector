
from pathlib import Path
import time

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from xgboost import XGBClassifier

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    classification_report,
    ConfusionMatrixDisplay
)

BASE_DIR = Path(__file__).resolve().parent

DATA_DIR = BASE_DIR / "dataset"
MODEL_DIR = BASE_DIR / "models"
RESULT_DIR = BASE_DIR / "results"

MODEL_DIR.mkdir(exist_ok=True)
RESULT_DIR.mkdir(exist_ok=True)

# 1. Load datasets

train_df = pd.read_csv(DATA_DIR / "train.csv")
val_df = pd.read_csv(DATA_DIR / "validation.csv")

# 2. Load the same features as Random Forest

FEATURES = joblib.load(
    MODEL_DIR / "feature_names.pkl"
)

assert len(FEATURES) == 26

X_train = train_df[FEATURES]
y_train = train_df["label"]

X_val = val_df[FEATURES]
y_val = val_df["label"]

print("Training samples:", len(X_train))
print("Validation samples:", len(X_val))
print("Total features:", len(FEATURES))

# 3. Create XGBoost model

model = XGBClassifier(
    n_estimators=200,
    max_depth=6,
    learning_rate=0.1,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="binary:logistic",
    eval_metric="logloss",
    tree_method="hist",
    random_state=42,
    n_jobs=-1
)

# 4. Train model

print("\nTraining XGBoost...")

start_time = time.time()

model.fit(X_train, y_train)

training_time = time.time() - start_time

print("Training completed!")
print(f"Training time: {training_time:.2f} seconds")

# 5. Validation predictions

y_pred = model.predict(X_val)
y_prob = model.predict_proba(X_val)[:, 1]

# 6. Evaluation

metrics = {
    "Accuracy": accuracy_score(y_val, y_pred),
    "Precision": precision_score(
        y_val, y_pred, zero_division=0
    ),
    "Recall": recall_score(
        y_val, y_pred, zero_division=0
    ),
    "F1-score": f1_score(
        y_val, y_pred, zero_division=0
    ),
    "ROC-AUC": roc_auc_score(y_val, y_prob)
}

print("\nXGBOOST RESULTS")

for name, value in metrics.items():
    print(f"{name}: {value:.6f}")

print("\nClassification Report:")

print(classification_report(
    y_val,
    y_pred,
    labels=[0, 1],
    target_names=["Legitimate", "Phishing"],
    digits=6,
    zero_division=0
))

# 7. Save metrics

pd.DataFrame([metrics]).to_csv(
    RESULT_DIR / "xgb_metrics.csv",
    index=False
)

# 8. Confusion matrix

ConfusionMatrixDisplay.from_predictions(
    y_val,
    y_pred,
    labels=[0, 1],
    display_labels=["Legitimate", "Phishing"],
    cmap="Blues"
)

plt.title("XGBoost - Validation")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "xgb_confusion_matrix.png",
    dpi=200
)

plt.close()

# 9. Feature importance

importance = pd.DataFrame({
    "Feature": FEATURES,
    "Importance": model.feature_importances_
})

importance = importance.sort_values(
    "Importance",
    ascending=False
)

importance.to_csv(
    RESULT_DIR / "xgb_feature_importance.csv",
    index=False
)

print("\nTop 10 Features:")
print(importance.head(10).to_string(index=False))

plt.figure(figsize=(10, 8))

top_features = importance.head(15)

plt.barh(
    top_features["Feature"],
    top_features["Importance"]
)

plt.gca().invert_yaxis()
plt.xlabel("Importance")
plt.title("XGBoost Feature Importance")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "xgb_feature_importance.png",
    dpi=200
)

plt.close()

# 10. Save model

joblib.dump(
    model,
    MODEL_DIR / "xgboost.pkl"
)

print("\nModel saved successfully!")
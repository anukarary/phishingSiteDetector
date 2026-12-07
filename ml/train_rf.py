# Random Forest train хийх
from pathlib import Path
import time

import pandas as pd
import joblib
import matplotlib.pyplot as plt

from sklearn.ensemble import RandomForestClassifier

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

# 2. Select features and labels

exclude = ["URL", "domain_group", "label"]

FEATURES = [
    col for col in train_df.columns
    if col not in exclude
]

assert len(FEATURES) == 26

X_train = train_df[FEATURES]
y_train = train_df["label"]

X_val = val_df[FEATURES]
y_val = val_df["label"]

print("Training samples:", len(X_train))
print("Validation samples:", len(X_val))
print("Total features:", len(FEATURES))

# 3. Create Random Forest model

model = RandomForestClassifier(
    n_estimators=200,
    max_depth=20,
    min_samples_leaf=2,
    random_state=42,
    n_jobs=-1
)

# 4. Train model

print("\nTraining Random Forest...")

start_time = time.time()

model.fit(X_train, y_train)

training_time = time.time() - start_time

print("Training completed!")
print(f"Training time: {training_time:.2f} seconds")

# 5. Prediction on validation set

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

print("\nRANDOM FOREST RESULTS")

for name, value in metrics.items():
    print(f"{name}: {value:.4f}")

print("\nClassification Report:")

print(classification_report(
    y_val,
    y_pred,
    labels=[0, 1],
    target_names=["Legitimate", "Phishing"],
    zero_division=0
))

# 7. Save evaluation results

pd.DataFrame([metrics]).to_csv(
    RESULT_DIR / "rf_metrics.csv",
    index=False
)

# 8. Save confusion matrix

ConfusionMatrixDisplay.from_predictions(
    y_val,
    y_pred,
    labels=[0, 1],
    display_labels=["Legitimate", "Phishing"],
    cmap="Blues"
)

plt.title("Random Forest - Validation")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "rf_confusion_matrix.png",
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
    RESULT_DIR / "rf_feature_importance.csv",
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
plt.title("Random Forest Feature Importance")
plt.tight_layout()

plt.savefig(
    RESULT_DIR / "rf_feature_importance.png",
    dpi=200
)

plt.close()

# 10. Save trained model

joblib.dump(
    model,
    MODEL_DIR / "random_forest.pkl"
)

joblib.dump(
    FEATURES,
    MODEL_DIR / "feature_names.pkl"
)

print("\nModel saved successfully!")

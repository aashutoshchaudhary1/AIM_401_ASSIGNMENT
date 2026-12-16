"""
PulseCare Health Systems - Lesson 8: Baseline Predictive Models
================================================================
Two scikit-learn baselines built from 60,000 synthetic patient records.

    Classification : predict an ABNORMAL Heart Rate Alert (LogisticRegression)
    Regression     : predict Systolic Blood Pressure     (LinearRegression)

Pipeline
    load_data -> Part 1 (target, X/y, 80/20 split) -> Task 2 (StandardScaler)
              -> Task 3 (logistic regression + evaluation)
              -> Task 4 (linear regression + evaluation)

Usage:  python pulsecare_ml_models.py
"""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")                      # save charts without opening windows
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression, LogisticRegression
from sklearn.metrics import (accuracy_score, confusion_matrix,
                             mean_squared_error, r2_score)
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

DATA_PATH = Path("data/Synthetic_patient-HealthCare-Monitoring_dataset.csv")
FIG_DIR = Path("figures")
RANDOM_STATE = 42                           # reproducible splits

CLASS_FEATURES = ["SpO2 Level (%)", "Body Temperature (°C)",
                  "Systolic Blood Pressure (mmHg)", "Diastolic Blood Pressure (mmHg)"]
REG_FEATURES = ["Heart Rate (bpm)", "Diastolic Blood Pressure (mmHg)",
                "Body Temperature (°C)"]
REG_TARGET = "Systolic Blood Pressure (mmHg)"


# ------------------------------------------------------------------ Part 1
def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Load the CSV into a DataFrame (keep_default_na=False keeps 'None' labels)."""
    df = pd.read_csv(path, keep_default_na=False)
    print(f"Loaded {df.shape[0]:,} rows x {df.shape[1]} columns; "
          f"missing values: {int(df.isna().sum().sum())}")
    return df


def prepare_classification_data(df: pd.DataFrame):
    """Encode Target_Alert, build X / y and make the 80/20 split."""
    df["Target_Alert"] = (df["Heart Rate Alert"] == "ABNORMAL").astype(int)
    X = df[CLASS_FEATURES]
    y = df["Target_Alert"]
    return train_test_split(X, y, test_size=0.2, random_state=RANDOM_STATE)


# ------------------------------------------------------------------ Task 2
def scale_features(X_train, X_test):
    """Fit the scaler on training data ONLY, then transform both sets."""
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)   # learns mean/std from train
    X_test_scaled = scaler.transform(X_test)         # re-uses the train statistics
    return scaler, X_train_scaled, X_test_scaled


# ------------------------------------------------------------------ Task 3
def run_classification(X_train_scaled, X_test_scaled, y_train, y_test):
    """Train logistic regression, predict, print accuracy and confusion matrix."""
    model = LogisticRegression()
    model.fit(X_train_scaled, y_train)
    y_pred_class = model.predict(X_test_scaled)

    acc = accuracy_score(y_test, y_pred_class)
    cm = confusion_matrix(y_test, y_pred_class)
    baseline = 1 - y_test.mean()                      # always predict NORMAL
    print(f"Accuracy: {acc:.4f}   (majority-class baseline: {baseline:.4f})")
    print("Confusion matrix [[TN FP] [FN TP]]:\n", cm)
    return model, y_pred_class, acc, cm


def plot_confusion_matrix(cm) -> None:
    """Save the confusion matrix as an annotated heatmap."""
    FIG_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.imshow(cm, cmap="Blues")
    labels = ["NORMAL (0)", "ABNORMAL (1)"]
    ax.set_xticks([0, 1], labels)
    ax.set_yticks([0, 1], labels)
    ax.set_xlabel("Predicted")
    ax.set_ylabel("Actual")
    ax.set_title("Confusion Matrix: Heart Rate Alert")
    for i in range(2):
        for j in range(2):
            ax.text(j, i, f"{cm[i, j]:,}", ha="center", va="center",
                    color="white" if cm[i, j] > cm.max() / 2 else "black", fontsize=13)
    plt.tight_layout()
    plt.savefig(FIG_DIR / "task3_confusion_matrix.png", dpi=150)
    plt.close()


# ------------------------------------------------------------------ Task 4
def run_regression(df: pd.DataFrame):
    """Predict systolic BP with linear regression; print R2 and MSE."""
    Xreg = df[REG_FEATURES]
    yreg = df[REG_TARGET]
    X_tr, X_te, y_tr, y_te = train_test_split(
        Xreg, yreg, test_size=0.2, random_state=RANDOM_STATE)

    reg = LinearRegression()
    reg.fit(X_tr, y_tr)
    y_pred_reg = reg.predict(X_te)

    r2 = r2_score(y_te, y_pred_reg)
    mse = mean_squared_error(y_te, y_pred_reg)
    print(f"R2 score: {r2:.4f}")
    print(f"Mean Squared Error: {mse:.2f}  (RMSE = {np.sqrt(mse):.2f} mmHg)")
    print("Coefficients:", {k: round(float(v), 3) for k, v in zip(REG_FEATURES, reg.coef_)},
          "| intercept:", round(reg.intercept_, 2))
    return reg, y_te, y_pred_reg, r2, mse


def plot_actual_vs_predicted(y_te, y_pred_reg) -> None:
    """Save actual-vs-predicted systolic BP (dashed line = perfect prediction)."""
    FIG_DIR.mkdir(exist_ok=True)
    fig, ax = plt.subplots(figsize=(5, 4))
    ax.scatter(y_te, y_pred_reg, alpha=0.2, s=8, color="teal")
    lims = [y_te.min(), y_te.max()]
    ax.plot(lims, lims, "--", color="crimson", label="Perfect prediction")
    ax.set_xlabel("Actual Systolic BP (mmHg)")
    ax.set_ylabel("Predicted Systolic BP (mmHg)")
    ax.set_title("Linear Regression: Actual vs. Predicted")
    ax.legend()
    plt.tight_layout()
    plt.savefig(FIG_DIR / "task4_actual_vs_predicted.png", dpi=150)
    plt.close()


# ------------------------------------------------------------------ main
def main() -> None:
    df = load_data()

    print("\n--- Part 1: split ---")
    X_train, X_test, y_train, y_test = prepare_classification_data(df)
    print(f"Train: {X_train.shape}, Test: {X_test.shape}")

    print("\n--- Task 2: scaling ---")
    _, X_train_scaled, X_test_scaled = scale_features(X_train, X_test)
    print("Scaled train means ~0:", X_train_scaled.mean(axis=0).round(3))

    print("\n--- Task 3: logistic regression ---")
    _, _, _, cm = run_classification(X_train_scaled, X_test_scaled, y_train, y_test)
    plot_confusion_matrix(cm)

    print("\n--- Task 4: linear regression ---")
    _, y_te, y_pred_reg, _, _ = run_regression(df)
    plot_actual_vs_predicted(y_te, y_pred_reg)


if __name__ == "__main__":
    main()

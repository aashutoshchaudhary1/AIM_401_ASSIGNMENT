"""PulseCare Health Systems - Remote Patient Monitoring Analysis (Lesson 6)

Pipeline:
  Task 1: load the data, preview it, report its shape and missing values.
  Task 2: filter falls, low oxygen (SpO2 < 90) and ABNORMAL heart-rate alerts.
  Task 3: group by Predicted Disease, create Fever_Status, count patients.

Usage:
    python patient_monitoring_analysis.py [path_to_csv]
"""

import sys

import numpy as np
import pandas as pd

# ---------------------------------------------------------------------------
# Configuration: column names exactly as given in the assignment brief.
# If your CSV spells a column differently, change it here only.
# ---------------------------------------------------------------------------
CSV_PATH = "Synthetic_patient-HealthCare-Monitoring_dataset.csv"
COL_FALL = "Fall Detection"
COL_SPO2 = "SpO2 Level (%)"
COL_HR_ALERT = "Heart Rate Alert"
COL_DISEASE = "Predicted Disease"
COL_HEART_RATE = "Heart Rate (bpm)"
COL_TEMP = "Body Temperature (°C)"

pd.set_option("display.width", 105)          # keep wide tables on one block
pd.set_option("display.max_columns", None)

SPO2_THRESHOLD = 90      # below this value oxygen is considered low
FEVER_THRESHOLD = 37.5   # above this value (Celsius) a patient has a fever


def load_data(path):
    """Load the CSV file into a DataFrame.

    keep_default_na=False stops pandas from turning the text "None" or "NA"
    (possible disease labels) into missing values; only truly empty cells and
    the listed markers are treated as missing.
    """
    return pd.read_csv(path, keep_default_na=False,
                       na_values=["", "NaN", "nan", "NULL", "null"])


def check_columns(df):
    """Stop early with a clear message if an expected column is missing."""
    required = [COL_FALL, COL_SPO2, COL_HR_ALERT, COL_DISEASE, COL_HEART_RATE, COL_TEMP]
    missing = [c for c in required if c not in df.columns]
    if missing:
        raise KeyError(f"Missing columns {missing}. Available columns: {list(df.columns)}")


def clean_label(series):
    """Standardise text labels (strip spaces, upper case) before comparing."""
    return series.astype(str).str.strip().str.upper()


# ---------------------------- Task 1 ---------------------------------------
def inspect_data(df):
    """Show the first 5 rows, the shape and the missing-value counts."""
    print("First 5 records:")
    print(df.head())
    rows, cols = df.shape
    print(f"\nTotal rows: {rows:,}")
    print(f"Total columns: {cols}")
    missing = df.isna().sum()           # NaN / empty cells per column
    print("\nMissing values per column:")
    print(missing.to_string())
    print(f"\nTotal missing values in dataset: {int(missing.sum()):,}")
    return missing


# ---------------------------- Task 2 ---------------------------------------
def count_falls(df):
    """Patients whose Fall Detection value is 'Yes'."""
    falls = df[clean_label(df[COL_FALL]) == "YES"]
    return falls, len(falls)


def count_low_oxygen(df):
    """Records where SpO2 dropped below 90%."""
    low = df[df[COL_SPO2] < SPO2_THRESHOLD]
    return low, len(low)


def count_abnormal_heart_rate(df):
    """Patients flagged with an ABNORMAL heart-rate alert."""
    abnormal = df[clean_label(df[COL_HR_ALERT]) == "ABNORMAL"]
    return abnormal, len(abnormal)


# ---------------------------- Task 3 ---------------------------------------
def disease_averages(df):
    """Average heart rate and body temperature for each predicted disease."""
    return (df.groupby(COL_DISEASE)[[COL_HEART_RATE, COL_TEMP]]
              .mean()
              .round(2))


def add_fever_status(df):
    """Add Fever_Status: 'Fever' if temperature > 37.5 C, otherwise 'Normal'."""
    df["Fever_Status"] = np.where(df[COL_TEMP] > FEVER_THRESHOLD, "Fever", "Normal")
    return df


def patients_per_disease(df):
    """Total number of patients in each Predicted Disease category."""
    return df[COL_DISEASE].value_counts()


def fever_by_disease(df):
    """Extra check: how many fever cases fall in each disease group."""
    return pd.crosstab(df[COL_DISEASE], df["Fever_Status"])


def main(path=CSV_PATH):
    df = load_data(path)
    check_columns(df)

    print("=" * 60, "\nTASK 1: DATA INSPECTION\n" + "=" * 60)
    inspect_data(df)

    print("\n" + "=" * 60, "\nTASK 2: FILTERING HIGH-RISK PATIENTS\n" + "=" * 60)
    _, n_falls = count_falls(df)
    _, n_low_spo2 = count_low_oxygen(df)
    _, n_abnormal = count_abnormal_heart_rate(df)
    total = len(df)
    print(f"Fall cases (Fall Detection = 'Yes'): {n_falls:,} ({n_falls / total:.2%})")
    print(f"Records with SpO2 below {SPO2_THRESHOLD}%: {n_low_spo2:,} ({n_low_spo2 / total:.2%})")
    print(f"Patients with ABNORMAL heart-rate alert: {n_abnormal:,} ({n_abnormal / total:.2%})")

    print("\n" + "=" * 60, "\nTASK 3: GROUPING AND TRANSFORMATION\n" + "=" * 60)
    print("Average Heart Rate and Body Temperature by Predicted Disease:")
    print(disease_averages(df))

    df = add_fever_status(df)
    n_fever = (df["Fever_Status"] == "Fever").sum()
    print(f"\nPatients with Fever (temperature > {FEVER_THRESHOLD} C): {n_fever:,} ({n_fever / len(df):.2%})")
    print("\nFever_Status distribution:")
    print(df["Fever_Status"].value_counts())

    print("\nPatients per Predicted Disease:")
    print(patients_per_disease(df))

    print("\nExtra check - Fever_Status within each disease group:")
    print(fever_by_disease(df))
    return df


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else CSV_PATH)

"""
PulseCare Health Systems - Lesson 7: Visual Health Report
=========================================================
Builds the Matplotlib / Seaborn charts requested by the Chief Medical Officer
from 60,000 synthetic patient-monitoring records.

Pipeline
    load_data()  ->  Task 1 (histogram, bar chart)
                 ->  Task 2 (2-panel scatter subplot)
                 ->  Task 3 (Seaborn theme, KDE histogram, box plot + outliers)
                 ->  Task 4 (alert-encoded scatter, grouped bar plot)

Usage
    python pulsecare_visual_report.py            # saves PNGs to ./figures
    python pulsecare_visual_report.py --show     # also opens the chart windows
"""

import argparse
from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ---------------------------------------------------------------- constants
DATA_PATH = Path("data/Synthetic_patient-HealthCare-Monitoring_dataset.csv")
FIG_DIR = Path("figures")

HR = "Heart Rate (bpm)"
SPO2 = "SpO2 Level (%)"
SYS = "Systolic Blood Pressure (mmHg)"
DIA = "Diastolic Blood Pressure (mmHg)"
TEMP = "Body Temperature (°C)"
DISEASE = "Predicted Disease"
BP_ALERT = "Blood Pressure Alert"
HR_ALERT = "Heart Rate Alert"


# ---------------------------------------------------------------- helpers
def load_data(path: Path = DATA_PATH) -> pd.DataFrame:
    """Load the CSV and run quick sanity checks (shape, missing values)."""
    # keep_default_na=False so text labels such as "None" are not read as NaN
    df = pd.read_csv(path, keep_default_na=False)
    print(f"Loaded {df.shape[0]:,} rows x {df.shape[1]} columns")
    print(f"Missing values: {int(df.isna().sum().sum())}")
    return df


def finish(fig_name: str, show: bool) -> None:
    """Tidy the layout, save the current figure to ./figures and close it."""
    FIG_DIR.mkdir(exist_ok=True)
    plt.tight_layout()
    plt.savefig(FIG_DIR / f"{fig_name}.png", dpi=150, bbox_inches="tight")
    if show:
        plt.show()
    plt.close()


# ---------------------------------------------------------------- Task 1
def plot_heart_rate_hist(df: pd.DataFrame, show: bool = False) -> None:
    """Histogram of heart rate with 20 bins, black edges and gridlines."""
    plt.figure(figsize=(8, 5))
    plt.hist(df[HR], bins=20, edgecolor="black", color="steelblue")
    plt.xlabel("Heart Rate (bpm)")
    plt.ylabel("Patient Count")
    plt.title("Distribution of Patient Heart Rates")
    plt.grid(True)
    finish("task1_heart_rate_histogram", show)


def plot_disease_prevalence(df: pd.DataFrame, show: bool = False) -> pd.Series:
    """Bar chart of patient counts per Predicted Disease category."""
    counts = df[DISEASE].value_counts()
    colors = ["#4c72b0", "#dd8452", "#55a868", "#c44e52", "#8172b3"]

    plt.figure(figsize=(8, 5))
    bars = plt.bar(counts.index, counts.values, color=colors[: len(counts)],
                   edgecolor="black")
    plt.bar_label(bars, fmt="{:,.0f}", padding=3)   # print the count on each bar
    plt.xlabel("Predicted Disease")
    plt.ylabel("Number of Patients")
    plt.title("Disease Prevalence Breakdown")
    plt.xticks(rotation=20)                          # rotate for readability
    finish("task1_disease_prevalence_bar", show)
    return counts


# ---------------------------------------------------------------- Task 2
def plot_scatter_panels(df: pd.DataFrame, show: bool = False) -> None:
    """Two side-by-side scatter plots: BP (sys vs dia) and HR vs SpO2."""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    ax1.scatter(df[SYS], df[DIA], alpha=0.3, color="crimson")
    ax1.set_xlabel(SYS)
    ax1.set_ylabel(DIA)
    ax1.set_title("Systolic vs. Diastolic BP")

    ax2.scatter(df[HR], df[SPO2], alpha=0.3, color="teal")
    ax2.set_xlabel(HR)
    ax2.set_ylabel(SPO2)
    ax2.set_title("Heart Rate vs. Oxygen Saturation")

    finish("task2_scatter_subplots", show)   # finish() calls plt.tight_layout()


# ---------------------------------------------------------------- Task 3
def apply_seaborn_theme() -> None:
    """Global Seaborn theme used from Task 3 onward."""
    sns.set_theme(style="whitegrid")


def plot_temperature_kde(df: pd.DataFrame, show: bool = False) -> None:
    """Histogram + KDE curve for body temperature."""
    plt.figure(figsize=(8, 5))
    sns.histplot(df[TEMP], kde=True, color="darkorange", edgecolor="black")
    plt.title("Body Temperature Density & Distribution")
    plt.xlabel(TEMP)
    plt.ylabel("Patient Count")
    finish("task3_temperature_kde", show)


def iqr_outlier_summary(df: pd.DataFrame, col: str = SYS) -> pd.DataFrame:
    """Count points beyond the 1.5 x IQR whiskers for every disease group."""
    rows = []
    for name, grp in df.groupby(DISEASE):
        q1, q3 = grp[col].quantile([0.25, 0.75])
        iqr = q3 - q1
        low, high = q1 - 1.5 * iqr, q3 + 1.5 * iqr
        out = grp[(grp[col] < low) | (grp[col] > high)]
        rows.append({DISEASE: name, "Q1": q1, "Q3": q3, "Lower whisker limit": low,
                     "Upper whisker limit": high, "Outliers": len(out)})
    return pd.DataFrame(rows).set_index(DISEASE)


def plot_bp_boxplot(df: pd.DataFrame, show: bool = False) -> pd.DataFrame:
    """Box plot of systolic BP by disease, outliers drawn as red diamonds."""
    summary = iqr_outlier_summary(df)

    plt.figure(figsize=(9, 5.5))
    ax = sns.boxplot(
        data=df, x=DISEASE, y=SYS, hue=DISEASE, palette="Set2", legend=False,
        order=list(summary.index),   # same order as the outlier summary
        flierprops=dict(marker="D", markerfacecolor="red",       # highlight outliers
                        markeredgecolor="darkred", markersize=5),
    )
    # annotate every group that has outliers
    for i, name in enumerate(summary.index):
        n = int(summary.loc[name, "Outliers"])
        if n:
            ax.annotate(f"{n} outliers", xy=(i, summary.loc[name, "Upper whisker limit"]),
                        xytext=(i, 205), ha="center", color="darkred", fontsize=9,
                        arrowprops=dict(arrowstyle="->", color="darkred"))
    ax.set_ylim(80, 215)
    plt.title("Systolic Blood Pressure by Predicted Disease (outliers in red)")
    plt.xticks(rotation=15)
    finish("task3_bp_boxplot", show)
    return summary


# ---------------------------------------------------------------- Task 4
def plot_bp_alert_scatter(df: pd.DataFrame, show: bool = False) -> None:
    """Systolic vs diastolic BP coloured by the Blood Pressure Alert flag."""
    plt.figure(figsize=(8, 6))
    sns.scatterplot(
        data=df, x=SYS, y=DIA, hue=BP_ALERT, hue_order=["NORMAL", "ABNORMAL"],
        palette={"NORMAL": "#2a7fb8", "ABNORMAL": "#d95f02"},
        alpha=0.35, s=14, edgecolor=None,
    )
    plt.title("Systolic vs. Diastolic BP by Blood Pressure Alert")
    plt.legend(title=BP_ALERT, loc="upper left")
    finish("task4_bp_alert_scatter", show)


def plot_hr_by_disease_alert(df: pd.DataFrame, show: bool = False) -> pd.DataFrame:
    """Average heart rate per disease, split by Heart Rate Alert."""
    plt.figure(figsize=(9, 5.5))
    ax = sns.barplot(
        data=df, x=DISEASE, y=HR, hue=HR_ALERT, hue_order=["NORMAL", "ABNORMAL"],
        palette={"NORMAL": "#2a7fb8", "ABNORMAL": "#d95f02"}, errorbar=None,
    )
    for container in ax.containers:
        ax.bar_label(container, fmt="%.1f", padding=2, fontsize=9)
    plt.ylabel("Average Heart Rate (bpm)")
    plt.title("Average Heart Rate by Disease and Heart Rate Alert")
    plt.xticks(rotation=15)
    finish("task4_hr_barplot", show)
    return df.groupby([DISEASE, HR_ALERT])[HR].mean().round(2).unstack()


# ---------------------------------------------------------------- main
def main(show: bool = False) -> None:
    matplotlib.use("Agg") if not show else None
    df = load_data()

    # Task 1 - default Matplotlib style
    plot_heart_rate_hist(df, show)
    print(plot_disease_prevalence(df, show), "\n")

    # Task 2
    plot_scatter_panels(df, show)

    # Task 3 - switch to the Seaborn theme
    apply_seaborn_theme()
    plot_temperature_kde(df, show)
    print(plot_bp_boxplot(df, show), "\n")

    # Task 4
    plot_bp_alert_scatter(df, show)
    print(plot_hr_by_disease_alert(df, show))
    print(f"\nFigures saved in: {FIG_DIR.resolve()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="PulseCare visual health report")
    parser.add_argument("--show", action="store_true", help="display charts")
    main(parser.parse_args().show)

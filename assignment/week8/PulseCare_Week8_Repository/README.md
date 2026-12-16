# PulseCare Baseline Predictive Models (Lesson 8)

AIM 401 – Python Programming for Data Science. scikit-learn baselines on 60,000 synthetic patient-monitoring records.

* **Classification:** LogisticRegression predicts an ABNORMAL Heart Rate Alert (accuracy 0.595, below the 0.619 majority baseline).
* **Regression:** LinearRegression predicts Systolic Blood Pressure (R² 0.455, MSE 395.25).

| File | Purpose |
|---|---|
| `pulsecare_ml_models.py` | Modular script: Part 1 and Tasks 2–4, saves charts to `figures/` |
| `PulseCare_ML_Models.ipynb` | Fully executed notebook with inline outputs and charts |
| `PulseCare_Week8_ML_Report.docx` | 3-page Word report (APA 7) |
| `data/`, `figures/` | Dataset CSV and saved charts |

```bash
pip install -r requirements.txt
python pulsecare_ml_models.py
```

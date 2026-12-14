# Clinical Trial Early-Stoppage Risk & Intelligence Dashboard

**CS 6220 — Data Mining Techniques**
Northeastern University | Fall 2026

**Team:** Harshit Satishkumar · Kunal Juvvala · Nishnath Kandarpa

---

## Project Overview

This project analyzes historical clinical trials to predict early-stoppage risk, identify unusual trial characteristics, and discover clinical trial design archetypes.

Three machine learning models are integrated into an interactive Streamlit dashboard, using Google BigQuery for historical analytics and pretrained models for live inference.

| Task | Model |
| --- | --- |
| Early-Stoppage Prediction | CatBoost |
| Outlier Detection | Isolation Forest |
| Clinical Trial Clustering | K-means |

> The prediction target is **early stoppage** (termination or withdrawal), not specifically recruitment failure.

## Key Results

| Metric | Result |
| --- | --- |
| Analytical Cohort | 216,324 trials |
| Overall Stop Rate | 15.44% |
| Prediction PR-AUC | 0.484 |
| Prediction ROC-AUC | 0.793 |
| Prediction Lift | 2.90× baseline |
| Triage Effectiveness | Top 20% capture 52% of stopped trials |
| Outlier Detection | 5,410 anomalous trials |
| Clustering | 5 design archetypes |
| Cluster Stop Rates | 10.9%–20.2% |
| Clustering Stability | 0.91 |

## Team Contributions

| Member | Contributions |
| --- | --- |
| Harshit Satishkumar | AACT extraction and dataset creation, outlier detection, Streamlit dashboard |
| Kunal Juvvala | BigQuery setup and data loading, clustering analysis, final report and README |
| Nishnath Kandarpa | Exploratory data analysis, prediction model, CI/CD |

## Dataset

**Source:** [AACT — Aggregate Analysis of ClinicalTrials.gov](https://aact.ctti-clinicaltrials.org/)

Eight relational tables were integrated to construct an analytical mart of 305,753 clinical trials. Temporal filtering produced the final cohort of 216,324 trials.

| Split | Registration Years | Trials | Stop Rate |
| --- | --- | --- | --- |
| Training | 1999–2015 | 147,453 | 15.04% |
| Validation | 2017–2018 | 34,270 | 15.96% |
| Testing | 2020–2021 | 34,601 | 16.67% |

**Target variable:** `at_risk = 0` for completed trials and `at_risk = 1` for terminated or withdrawn trials.

## Repository Structure

```
├── .streamlit/      # Dashboard theme configuration
├── dashboard/       # Streamlit application and inference services
├── exploration/     # Dataset creation and SQL exploration
├── notebooks/       # EDA and model development
├── scripts/         # Data export and loading scripts
├── config/          # Feature definitions
├── parquet/         # Analytical datasets
├── models/          # Trained models and preprocessors
├── reports/         # Evaluation metrics and figures
├── results/         # Outlier detection results
└── README.md
```

## Installation

### 1. Prerequisites

- Python 3.11+ with compatible model dependencies
- Git and [Git LFS](https://git-lfs.com/)
- [Google Cloud CLI](https://cloud.google.com/sdk/docs/install) for dashboard analytics

### 2. Clone the Repository

```bash
git lfs install
git clone --branch main https://github.com/HarshitSatish/Clinical_trial_recruitment_assessment.git
cd Clinical_trial_recruitment_assessment
git lfs pull
```

Git LFS is required to download the trained models and analytical datasets.

### 3. Set Up the Python Environment

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell:**

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Install dependencies:**

```bash
python -m pip install --upgrade pip
python -m pip install -r dashboard/requirements.txt
```

## Option A — Run the Dashboard

The dashboard uses pretrained models. Retraining and a local DuckDB database are not required.

### 1. Configure Google BigQuery

| Configuration | Value |
| --- | --- |
| Project | `clinical-trail-analysis` |
| Dataset | `Clinical_trail_dashboard` |
| Location | `US` |
| Analytical View | `vw_trial_analytics` |

> **Access requirement:** The evaluator's Google account must be granted **BigQuery Data Viewer** access to the dataset and **BigQuery Job User** access to the query project. Contact the project team if access is unavailable.

Authenticate using Google Cloud:

```bash
gcloud auth login
gcloud config set project clinical-trail-analysis
gcloud auth application-default login
gcloud auth application-default set-quota-project clinical-trail-analysis
```

The database configuration is maintained in `dashboard/config/settings.py`.

### 2. Verify Model Artifacts

```bash
python dashboard/smoke_models.py
```

### 3. Launch the Application

From the repository root:

```bash
python dashboard/run.py
```

Open [http://localhost:8501](http://localhost:8501).

For the intended interface appearance, select the **custom** or **light** theme in Streamlit settings.

### Dashboard Modules

| Module | Functionality |
| --- | --- |
| Executive Overview | Historical KPIs and trends |
| Trial Explorer | Search, filter and export trial records |
| Outlier Analysis | Historical anomaly analysis |
| Anomaly Scoring | Live Isolation Forest inference |
| Risk Prediction | Historical and live CatBoost predictions |
| Cluster Analysis | Cluster profiles, PCA and live cluster assignment |

Historical analytics are retrieved from BigQuery, while live inference uses the trained models stored in `models/`.

## Option B — Reproduce the Experiments

BigQuery access is not required for notebook-based experiments using local datasets.

Install notebook dependencies:

```bash
python -m pip install jupyter ipykernel
```

Install any additional dependencies specified in the notebooks.

Prepare the analytical dataset from the repository root:

```bash
mkdir -p data/parquet
cp parquet/mart_trial_analysis.parquet data/parquet/
```

On Windows, create the equivalent directory and copy the Parquet file using PowerShell or File Explorer.

Launch Jupyter:

```bash
python -m jupyter notebook
```

Run the notebooks in the following order:

| Order | Notebook / Workflow |
| --- | --- |
| 1 | Exploratory Data Analysis (`02_eda`) |
| 2 | Risk Prediction (`03_prediction`) |
| 3 | Clustering (`04_clustering`) |
| 4 | Final Outlier Detection Notebook |

The EDA workflow generates `mart_split.parquet`, which is required by the model-development notebooks. Verify that each notebook references the generated dataset location.

Trained models, evaluation metrics and experimental results are available in `models/`, `reports/` and `results/`.

To rebuild the analytical mart from scratch, restore the AACT PostgreSQL database, use the export scripts in `scripts/`, and execute the dataset-creation notebook in `exploration/`.

## Data Leakage and Limitations

- Post-outcome fields are excluded from model inputs.
- Preprocessing is fitted using training data only.
- Temporal splitting is used for model evaluation.
- Site-count features are evaluated through leakage sensitivity experiments because they may not be available at registration.
- Anomaly scores do not directly represent early-stoppage risk.
- Cluster-level outcome differences represent historical associations, not causal relationships.

This project is intended for academic research and exploratory analytics.

## Troubleshooting

| Issue | Solution |
| --- | --- |
| Missing model or dataset files | Run `git lfs pull` |
| Missing Python dependencies | Reinstall `dashboard/requirements.txt` |
| Model loading errors | Check compatibility with training library versions |
| Google Cloud authentication error | Run `gcloud auth application-default login` |
| BigQuery access denied | Contact the project team for permissions |
| Dashboard theme mismatch | Select the custom or light theme |
| Notebook dataset not found | Run EDA and verify the dataset path |

## Technology Stack

Python, SQL, Pandas, NumPy, Scikit-learn, CatBoost, SHAP, PostgreSQL, DuckDB, Apache Parquet, Google BigQuery, Streamlit, Plotly, Jupyter and Git LFS.

## References

- [ClinicalTrials.gov](https://clinicaltrials.gov/)
- [AACT Database](https://aact.ctti-clinicaltrials.org/)

## License

See [LICENSE](LICENSE).

# Clinical Trial Early-Stoppage Risk & Intelligence Dashboard

**CS 6220 — Data Mining Techniques**  
Northeastern University | Fall 2026

**Team:** Harshit Satishkumar · Kunal Juvvala · Nishnath Kandarpa

## 1. Project Overview

This project investigates clinical trial early-stoppage risk using historical data from ClinicalTrials.gov. It combines supervised learning, anomaly detection, and clustering to identify risk patterns, unusual trial characteristics, and clinical trial design archetypes.

An interactive Streamlit dashboard integrates the three trained machine learning models with Google BigQuery, enabling historical data exploration and live model inference.

### Project Objectives

- **Prediction:** Estimate the probability of a clinical trial being terminated or withdrawn using CatBoost.
- **Outlier Detection:** Identify unusual clinical trial characteristics using Isolation Forest.
- **Clustering:** Discover clinical trial design archetypes using K-means.
- **Historical Analytics:** Explore clinical trial outcomes and model results using Google BigQuery.
- **Live Inference:** Evaluate user-defined clinical trial configurations using pretrained models.

The prediction target is **early stoppage**, not specifically recruitment failure. Only approximately one-third of stopped trials cite enrollment or recruitment as the reason.

## 2. Results at a Glance

| Component | Result |
| --- | --- |
| Prediction — CatBoost | Test PR-AUC **0.484** |
| Prediction ROC-AUC | **0.793** |
| Prediction Lift | **2.90×** the 16.7% test base rate |
| Triage Effectiveness | Riskiest 20% of trials contain 52% of stopped trials |
| Temporal Robustness | 2.70× in 2020 and 3.15× in 2021 |
| Shuffled-Label Control | 0.92× |
| Leakage Sensitivity | 1.94× without site counts to 2.45× with site counts on validation data |
| Clustering — K-means | 5 clinical trial design archetypes |
| Cluster Stop Rates | 10.9%–20.2% |
| Clustering Stability | 0.91 |
| Clustering Structure | 3.33× stronger than shuffled data |
| Outlier Detection — Isolation Forest | 5,410 anomalous trials |
| Predicted High-Risk Trials | 43,999 |
| Total Analytical Cohort | 216,324 clinical trials |

## 3. Data Source and Dataset

The project uses [AACT — Aggregate Analysis of ClinicalTrials.gov](https://aact.ctti-clinicaltrials.org/), a PostgreSQL representation of ClinicalTrials.gov.

### Dataset Overview

| Dataset | Records |
| --- | ---: |
| Original AACT Dataset | 610,749 |
| Clinical Trial Analytical Mart | 305,753 |
| Final Analytical Cohort | 216,324 |
| Completed Trials | 182,913 |
| Terminated Trials | 23,595 |
| Withdrawn Trials | 9,816 |
| Overall Early-Stoppage Rate | 15.44% |

### Source Tables

- `studies`
- `calculated_values`
- `designs`
- `eligibilities`
- `sponsors`
- `browse_conditions`
- `interventions`
- `countries`

### Target Variable

| Final Status | Target (`at_risk`) |
| --- | ---: |
| Completed | 0 |
| Terminated | 1 |
| Withdrawn | 1 |

### Temporal Data Split

| Split | Registration Years | Trials | Stop Rate |
| --- | --- | ---: | ---: |
| Training | 1999–2015 | 147,453 | 15.04% |
| Validation | 2017–2018 | 34,270 | 15.96% |
| Testing | 2020–2021 | 34,601 | 16.67% |
| **Total** | **Selected years, 1999–2021** | **216,324** | **15.44%** |

The years 2016 and 2019 are excluded as temporal gaps between the splits. Trials registered after 2021 are excluded to reduce the impact of incomplete outcome reporting.

## 4. System Architecture

```
AACT / ClinicalTrials.gov
           |
           v
    PostgreSQL Database
           |
           v
      Raw Parquet Files
           |
           v
     Analytical Mart
           |
           v
 Exploratory Data Analysis
           |
           v
     Temporal Data Split
           |
    +------+------+ 
    |      |      |
    v      v      v
CatBoost   IF   K-means
    |      |      |
    +------+------+
           |
           v
      Model Outputs
           |
     +-----+------+
     |            |
     v            v
Saved Models   Google BigQuery
     |            |
     |      Unified SQL View
     |            |
     +-----+------+
           |
           v
   Streamlit Dashboard
           |
    +------+------+
    |             |
Historical      Live Model
Analytics       Inference
```

The dashboard retrieves historical analytical results from Google BigQuery and performs live inference using locally stored trained models.

DuckDB is used for local data preparation and exploration but is not required to run the dashboard.

## 5. Machine Learning Methodology

### 5.1 Early-Stoppage Prediction — CatBoost

A supervised classification model estimates the probability that a clinical trial will be terminated or withdrawn.

The prediction pipeline includes:

- Feature preparation and missing-value handling.
- CatBoost classification and hyperparameter tuning.
- Probability calibration.
- Classification threshold selection.
- Precision-recall and ROC analysis.
- SHAP-based feature interpretation.
- Temporal robustness evaluation.
- Shuffled-label control experiments.
- Feature leakage sensitivity analysis.

### 5.2 Outlier Detection — Isolation Forest

An unsupervised anomaly detection model identifies clinical trials with unusual characteristics relative to the training population.

The outlier detection pipeline includes:

- Numerical feature preprocessing.
- Categorical encoding and rare-category handling.
- Isolation Forest training.
- Anomaly score generation.
- Training-based anomaly threshold selection.
- Threshold sensitivity analysis.
- Random seed stability analysis.
- Shuffled-data control experiments.
- Numerical and categorical outlier profiling.
- Temporal drift analysis.

The dashboard-integrated model identifies **5,410 anomalous trials**, representing approximately **2.50%** of the analytical cohort.

An anomaly score measures how unusual a trial is and does not directly represent its probability of early stoppage.

### 5.3 Clinical Trial Clustering — K-means

An unsupervised clustering model groups clinical trials into five design archetypes.

The clustering pipeline includes:

- Trial design feature selection.
- Numerical and categorical preprocessing.
- Clustering algorithm comparison.
- Selection of the number of clusters.
- K-means model training.
- Cluster stability evaluation.
- Centroid and cluster profile analysis.
- Principal Component Analysis (PCA).
- Cluster-level early-stoppage rate comparison.

## 6. Repository Structure

```
Clinical_trial_recruitment_assessment/
│
├── .streamlit/
│   └── config.toml
│
├── dashboard/
│   ├── app.py
│   ├── run.py
│   ├── requirements.txt
│   ├── smoke_models.py
│   │
│   ├── assets/
│   │   └── styles.css
│   │
│   ├── components/
│   │   ├── filters.py
│   │   └── layout.py
│   │
│   ├── config/
│   │   └── settings.py
│   │
│   ├── pages/
│   │   ├── 01_Overview.py
│   │   ├── 02_Explorer.py
│   │   ├── 03_Outliers.py
│   │   ├── 04_Live.py
│   │   ├── 05_Prediction.py
│   │   └── 06_Clustering.py
│   │
│   ├── queries/
│   │   ├── common.py
│   │   └── overview.py
│   │
│   └── services/
│       ├── bigquery_service.py
│       ├── inference.py
│       └── models.py
│
├── exploration/       # Dataset creation and SQL exploration
├── notebooks/         # EDA and model development notebooks
├── scripts/           # Data export and loading scripts
├── config/            # Model feature definitions
├── parquet/           # Analytical datasets
├── models/            # Trained models and preprocessing artifacts
├── reports/           # Evaluation reports and figures
├── results/
│   └── outlier/       # Outlier detection results
│
├── .gitattributes     # Git LFS tracking configuration
├── .gitignore
├── LICENSE
└── README.md
```

## 7. Installation and Execution

The repository supports two execution workflows:

| Workflow | Purpose | BigQuery Required |
| --- | --- | --- |
| Dashboard Execution | Run the interactive dashboard using pretrained models and historical results | Yes, for historical analytics |
| Notebook Execution | Reproduce data mining experiments and model training | No, when using the supplied local analytical datasets |

The models do not need to be retrained to run the dashboard.

### Step 1 — Prerequisites

Install the following:

- Python 3.11 or later, compatible with the saved model artifacts.
- Git.
- [Git LFS](https://git-lfs.com/).
- [Google Cloud CLI](https://cloud.google.com/sdk/docs/install), for dashboard authentication.

### Step 2 — Clone the Repository

```
git lfs install

git clone --branch main https://github.com/HarshitSatish/Clinical_trial_recruitment_assessment.git

cd Clinical_trial_recruitment_assessment

git lfs pull
```

Git LFS is required to download the actual trained models and Parquet datasets rather than their pointer files.

Verify the downloaded LFS files:

```
git lfs ls-files
```

### Step 3 — Create a Python Virtual Environment

**macOS / Linux**

```
python3 -m venv .venv

source .venv/bin/activate
```

**Windows PowerShell**

```
python -m venv .venv

.\.venv\Scripts\Activate.ps1
```

Upgrade pip:

```
python -m pip install --upgrade pip
```

### Step 4 — Install Dependencies

Install the dashboard dependencies:

```
python -m pip install -r dashboard/requirements.txt
```

For notebook execution, install the notebook-development dependencies:

```
python -m pip install jupyter ipykernel
```

Install any additional dependencies specified by the model-development notebooks.

### Step 5 — Verify the Saved Models

Run the model smoke test from the repository root:

```
python dashboard/smoke_models.py
```

This verifies that the saved model bundles can be loaded.

The primary model artifacts are:

| Model | Artifact |
| --- | --- |
| CatBoost Prediction | `models/prediction_catboost.joblib` |
| Isolation Forest | `models/outlier_bundle.pkl` |
| K-means Clustering | `models/clustering_kmeans.joblib` |
| PCA Transformation | `models/pca_model.pkl` |

If model loading fails, ensure that Git LFS files have been downloaded and that the installed library versions are compatible with the model-training environment.

## 8. Google BigQuery Configuration

The dashboard uses Google BigQuery as its historical analytical data source.

### Dataset Configuration

| Parameter | Value |
| --- | --- |
| Google Cloud Project | `clinical-trail-analysis` |
| BigQuery Dataset | `Clinical_trail_dashboard` |
| Dataset Location | `US` |
| Unified Analytical View | `vw_trial_analytics` |

### Step 1 — Authenticate with Google Cloud

```
gcloud auth login

gcloud config set project clinical-trail-analysis

gcloud auth application-default login

gcloud auth application-default set-quota-project clinical-trail-analysis
```

### Step 2 — Verify Access Permissions

The Google account used to run the dashboard must have permission to execute BigQuery queries and read the analytical dataset.

The required roles typically include:

| Role | Purpose |
| --- | --- |
| BigQuery Data Viewer | Read analytical tables and views |
| BigQuery Job User | Execute BigQuery queries |

These permissions must be granted by the Google Cloud project administrator.

**For project evaluation:** Access to the existing BigQuery project and dataset must be provided to the evaluator's Google account before running the historical dashboard modules.

Authentication alone does not grant access to the dataset.

### Step 3 — Dashboard Configuration

The BigQuery configuration is maintained in:

```
dashboard/config/settings.py
```

To use a different Google Cloud project or dataset, update the corresponding configuration values and ensure the required tables and views exist.

### BigQuery Tables

| Table | Description |
| --- | --- |
| `mart_split` | Historical clinical trial records |
| `outlier_score` | Anomaly scores and outlier flags |
| `prediction_scores` | Early-stoppage probabilities and risk flags |
| `prediction_feature_importance` | Global feature importance |
| `prediction_shap_values` | Trial-level SHAP values |
| `cluster_assignments` | Cluster assignments and centroid distances |
| `cluster_centroids` | Cluster centroid feature values |
| `cluster_profile` | Aggregated cluster characteristics |
| `pca_cordinates` | Two-dimensional PCA coordinates |
| `peer_groups` | Clinical trial peer-group statistics |

### Unified Analytical View

The `vw_trial_analytics` view combines the analytical mart with anomaly scores, prediction scores, and cluster assignments using `nct_id` and `split` as join keys.

The view provides a centralized historical data source without requiring a separate physical merged dataset.

### Data Integration Validation

| Metric | Result |
| --- | ---: |
| Total Historical Trials | 216,324 |
| Unique Trial IDs | 216,324 |
| Trials with Prediction Scores | 216,324 |
| Trials with Anomaly Scores | 216,324 |
| Trials with Cluster Assignments | 216,324 |
| Flagged High-Risk Trials | 43,999 |
| Flagged Outliers | 5,410 |
| Missing Prediction Scores | 0 |
| Missing Anomaly Scores | 0 |
| Missing Cluster Assignments | 0 |

## 9. Running the Dashboard

After installing the dependencies and configuring Google Cloud authentication, execute the following command from the repository root:

```
python dashboard/run.py
```

Alternatively:

```
python -m streamlit run dashboard/app.py
```

Open the following address in a web browser:

```
http://localhost:8501
```

The Streamlit theme is automatically loaded from `.streamlit/config.toml`.

### Dashboard Modules

| Module | Functionality |
| --- | --- |
| Executive Overview | Clinical trial KPIs, outcome distributions, historical trends, and risk statistics |
| Trial Explorer | Search, filter, inspect, and export historical clinical trial records |
| Outlier Analysis | Explore anomaly scores, flagged trials, and historical anomaly distributions |
| Anomaly Scoring | Generate live anomaly scores using Isolation Forest |
| Risk Prediction | Explore historical risk scores and generate live CatBoost predictions |
| Cluster Analysis | Explore cluster profiles, PCA visualizations, and live cluster assignments |

### Live Model Inference

The dashboard provides input forms for evaluating proposed clinical trial configurations.

Users can:

1. Navigate to the desired model page.
2. Enter clinical trial characteristics.
3. Select the relevant categorical and numerical features.
4. Submit the configuration.
5. View the generated model output.

Live inference uses pretrained models and their corresponding preprocessing artifacts. Historical analytics use BigQuery.

## 10. Reproducing the Data Mining Experiments

The notebooks provide the complete experimental workflow for dataset preparation, exploratory analysis, model development, and evaluation.

### Step 1 — Prepare the Analytical Dataset

From the repository root:

```
mkdir -p data/parquet

cp parquet/mart_trial_analysis.parquet data/parquet/
```

The analytical mart is distributed using Git LFS.

### Step 2 — Launch Jupyter Notebook

```
python -m jupyter notebook
```

### Step 3 — Execute the Notebooks

Run the notebooks in the following dependency order:

| Order | Notebook / Workflow | Purpose |
| ---: | --- | --- |
| 1 | Dataset Creation | Construct the analytical clinical trial mart; optional when using the supplied mart |
| 2 | Exploratory Data Analysis (`02_eda`) | Data analysis, feature preparation, and temporal splitting |
| 3 | Prediction (`03_prediction`) | CatBoost training, validation, and evaluation |
| 4 | Clustering (`04_clustering`) | Clustering experiments, PCA, and design archetype identification |
| 5 | Final Outlier Detection Notebook | Isolation Forest training, anomaly scoring, and robustness analysis |

The EDA workflow generates `mart_split.parquet`, which is used by the model-development notebooks.

Ensure that notebook input paths reference the generated analytical dataset before execution.

Prediction, clustering, and outlier detection can be executed independently after the required EDA outputs are generated.

### Step 4 — Review Generated Outputs

| Directory | Contents |
| --- | --- |
| `models/` | Trained models, preprocessors, and configuration files |
| `reports/` | Model evaluation metrics, analytical reports, and figures |
| `results/outlier/` | Outlier detection scores, sensitivity analyses, and profiles |
| `parquet/` | Analytical datasets |

Precomputed model artifacts and evaluation results are included in the repository to support evaluation without retraining.

## 11. Rebuilding the Dataset from Scratch

This section is optional and is not required to run the dashboard using the existing analytical datasets.

Rebuilding the original analytical mart requires a local PostgreSQL restore of the AACT database.

### Export Raw Tables

```
PGUSER=your_user python scripts/export_from_postgres.py
```

### Load Local DuckDB Database

Use the SQL statements provided in:

```
scripts/load_duckdb.sql
```

### Load Raw Data into BigQuery — Optional

```
BQ_PROJECT=your_gcp_project python scripts/load_bigquery.py
```

The raw-data loading script is separate from the dashboard's analytical BigQuery dataset.

### Construct the Analytical Mart

Execute the dataset-creation notebook located in the `exploration/` directory.

The resulting analytical mart is subsequently used by the EDA and model-development workflows.

## 12. Technology Stack

| Category | Technologies |
| --- | --- |
| Programming | Python, SQL |
| Data Processing | Pandas, NumPy, PyArrow |
| Databases | PostgreSQL, DuckDB |
| Data Storage | Apache Parquet |
| Cloud Analytics | Google BigQuery |
| Supervised Learning | CatBoost |
| Anomaly Detection | Isolation Forest |
| Clustering | K-means |
| Dimensionality Reduction | PCA |
| Machine Learning | Scikit-learn |
| Model Interpretation | SHAP |
| Model Serialization | Joblib, Pickle |
| Dashboard | Streamlit |
| Visualization | Plotly, Matplotlib |
| Development | Jupyter Notebook |
| Version Control | Git, GitHub, Git LFS |

## 13. Model Evaluation

### Prediction

- Precision-Recall AUC and ROC-AUC.
- Precision, recall, and confusion matrix.
- Probability calibration.
- Temporal robustness.
- Risk concentration and triage effectiveness.
- Shuffled-label control.
- Feature leakage sensitivity.

### Outlier Detection

- Anomaly threshold sensitivity.
- Random seed stability.
- Shuffled-data control.
- Design-only feature sensitivity.
- Numerical and categorical outlier profiling.
- Anomaly score decile analysis.
- Temporal drift.
- Historical stop-rate comparison.

### Clustering

- Clustering algorithm comparison.
- Cluster stability.
- Cluster composition and centroid profiles.
- Shuffled-data control.
- Feature-set sensitivity.
- Cluster-level stop-rate comparison.
- PCA visualization.

Detailed evaluation outputs are available in the `reports/` and `results/` directories.

## 14. Data Leakage Prevention

The project implements the following measures to reduce data leakage:

- Final trial status, stop reason, duration, and other post-registration reporting fields are excluded from model inputs.
- Trial identifiers, target labels, and split identifiers are excluded from model features.
- Imputers, scalers, encoders, and category lists are fitted using training data only.
- Training and validation data are used for model development and hyperparameter selection.
- The test split is reserved for final evaluation.
- Temporal splitting is used instead of random splitting.
- Site-count features are evaluated through sensitivity analyses because they may not be available at registration.
- Dashboard reporting fields are separated from model-specific inference features.

## 15. Troubleshooting

| Issue | Resolution |
| --- | --- |
| Model file contains an LFS pointer | Run `git lfs install` and `git lfs pull` |
| Missing Python package | Run `python -m pip install -r dashboard/requirements.txt` |
| Model deserialization error | Check the model-training library versions and installed dependencies |
| Google Cloud credentials not found | Run `gcloud auth application-default login` |
| BigQuery access denied | Request the required project and dataset permissions |
| BigQuery table not found | Verify the project, dataset, table names, and dataset availability |
| Streamlit theme not applied | Launch the dashboard from the repository root |
| Notebook dataset not found | Verify the notebook input paths and execute the EDA workflow |
| Dashboard fails to start | Run `python dashboard/smoke_models.py` and inspect the terminal error |

## 16. Limitations

- The analytical cohort includes trials with selected final outcomes and does not represent every registered clinical trial.
- Early-stoppage prediction does not specifically measure recruitment failure.
- Some operational characteristics may have been updated after registration.
- Historical performance may not generalize to newer clinical trials without additional validation.
- Anomalous clinical trials are not necessarily unsuccessful or poorly designed.
- Cluster-level outcome differences describe historical associations rather than causal relationships.
- Historical dashboard analytics require BigQuery connectivity and authorized access.
- Saved model artifacts require compatible Python and machine learning library versions.

This project is intended for academic research, exploratory data analysis, and decision support rather than clinical or regulatory decision-making.

## 17. Data Sources and References

- [ClinicalTrials.gov](https://clinicaltrials.gov/)
- [AACT — Aggregate Analysis of ClinicalTrials.gov](https://aact.ctti-clinicaltrials.org/)
- [CatBoost Documentation](https://catboost.ai/docs/)
- [Scikit-learn Documentation](https://scikit-learn.org/stable/)
- [Google BigQuery Documentation](https://cloud.google.com/bigquery/docs)
- [Streamlit Documentation](https://docs.streamlit.io/)

## 18. License

See [LICENSE](LICENSE) for licensing information.

# SENTINEL
### Adaptive Financial Crime Intelligence

**Detect suspicious transactions. Investigate relationships. Monitor behavioural changes. Learn from investigator feedback.**

SENTINEL is a financial crime intelligence prototype developed for **WCE Hackathon 2027 — Problem Statement PS1: Adaptive Financial Crime Intelligence**.

It combines machine learning-based transaction detection, relationship investigation, historical monitoring and human-in-the-loop feedback in a unified intelligence workspace.

---

## 1. The Problem

Financial institutions process large volumes of transactions, making it difficult to identify suspicious activity, investigate connected entities and recognise changes in transaction behaviour.

A useful financial crime intelligence system must do more than flag transactions. It should help investigators understand why an alert was generated, examine relevant relationships, monitor changes over time and record investigation decisions.

## 2. Our Solution

SENTINEL provides an integrated workflow:

**DETECT → CONNECT → MONITOR → REVIEW → FEEDBACK**

| Capability | Implementation |
|---|---|
| DETECT | Logistic Regression baseline model generates transaction risk scores and alerts. |
| CONNECT | Interactive 3D customer–merchant relationship graph and chronological transaction timelines. |
| MONITOR | Retrospective comparison of transaction behaviour, alert rates and model performance across two time windows. |
| FEEDBACK | Investigators record outcomes and notes through the application. |
| CASE MANAGEMENT | Investigation cases and complete review histories are persisted in SQLite. |

The application provides a unified interface for exploring alerts, investigating transactions, monitoring changes and reviewing previous decisions.

## 3. Application Architecture

```mermaid
flowchart TD
    A["BankSim Transaction Dataset"] --> B["Data Audit & Preprocessing"]
    B --> C["Feature Engineering"]
    C --> D["Logistic Regression Model"]
    D --> E["Risk Scores & Predictions"]
    E --> F["FastAPI Backend"]

    F --> G["Streamlit Intelligence Workspace"]

    G --> H["Intelligence Dashboard"]
    G --> I["Investigation Centre"]
    G --> J["Drift Intelligence"]
    G --> K["Case Management"]

    I --> L["Customer–Merchant Graph"]
    I --> M["Transaction Timeline"]
    I --> N["Investigator Feedback"]

    N --> O["SQLite Case Database"]
    O --> K

    F --> P["Monitoring Service"]
    P --> J
```

### Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| Visualisation | Plotly, Plotly 3D |
| Backend | Python, FastAPI |
| Data processing | Pandas, NumPy |
| Machine Learning | Scikit-learn |
| Database | SQLite |
| Frontend–backend communication | Requests, REST API |
| Data format | CSV |
| Language | Python 3.12 |

## 4. Core Modules

### A. Intelligence Dashboard

Provides a consolidated view of model-generated activity.

Features:
- Transactions evaluated.
- Flagged transactions.
- Alert rate.
- Selected detection threshold.
- Transaction volume trend across simulation steps.
- Flagged versus unflagged transaction distribution.
- Detection centre with model-generated alerts.

All dashboard metrics and charts are retrieved or calculated from actual backend prediction data.

### B. Investigation Centre

Allows investigators to examine flagged transactions.

Features:
- Transaction details and model risk score.
- Customer and merchant information.
- Customer and merchant activity summaries.
- Interactive 3D relationship graph.
- Highlighted selected transaction.
- Chronological transaction timeline.
- Investigator assessment and feedback submission.

The current relationship graph focuses on customer–merchant relationships. It does not claim to model accounts, devices or beneficiaries that are unavailable in the selected dataset.

### C. Drift Intelligence

Compares transaction behaviour and model performance across two historical windows.

| Window | Simulation steps |
|---|---|
| Earlier | 125–151 |
| Later | 152–179 |

Monitored metrics include:
- Transaction volume and average transactions per step.
- Average, median and 90th-percentile transaction amount.
- Alert rate and benchmark fraud prevalence.
- Model precision, recall and F1 score.
- Confusion matrices.

The module provides interpretation notes and explicitly communicates monitoring limitations.

### D. Case Management

Provides a persistent workspace for investigator decisions.

Features:
- Investigation case register.
- Outcome-based filtering.
- Transaction and customer search.
- Individual case details.
- Latest investigator notes.
- Case creation and update timestamps.
- Complete investigator review history.

Investigator feedback is stored in SQLite. Previous decisions are preserved rather than overwritten.

Supported outcomes:
- Suspicious
- Likely Legitimate
- Needs Further Review

## 5. Dataset

SENTINEL uses the **BankSim synthetic financial transaction dataset**.

The primary transaction dataset contains:

| Attribute | Description |
|---|---|
| Step | Simulation time step |
| Customer | Customer identifier |
| Merchant | Merchant identifier |
| Category | Transaction category |
| Amount | Transaction amount |
| Fraud | Original benchmark fraud label |

Dataset characteristics:
- 594,643 transactions.
- 7,200 benchmark fraudulent transactions.
- 587,443 legitimate transactions.
- 1.21% overall fraud prevalence.
- 180 simulation steps.

The held-out evaluation period used by SENTINEL covers simulation steps 125–179.

The original benchmark fraud labels are used for retrospective model evaluation and monitoring. They are deliberately excluded from investigator-facing prediction services.

## 6. Machine Learning Approach

SENTINEL implements a Logistic Regression baseline model using transaction amount and transaction category.

### Temporal Evaluation

The dataset is divided chronologically:

| Dataset partition | Simulation steps | Purpose |
|---|---|---|
| Training | 0–104 | Model training |
| Validation | 105–124 | Detection-threshold selection |
| Testing | 125–179 | Final held-out evaluation |

Class imbalance is addressed through balanced class weights.

The decision threshold is selected using validation data to target approximately 95% fraud recall.

### Held-out Test Results

| Metric | Result |
|---|---:|
| Accuracy | 95.29% |
| Precision | 18.15% |
| Recall | 94.59% |
| F1 Score | 30.46% |
| PR-AUC | 76.70% |
| Selected threshold | 0.593 |

**Confusion Matrix**

| | Predicted Legitimate | Predicted Fraud |
|---|---:|---:|
| Actual Legitimate | 190,327 | 9,383 |
| Actual Fraud | 119 | 2,081 |

### Evaluation Interpretation

The model achieves high fraud recall, identifying approximately 94.59% of fraudulent transactions in the held-out benchmark period.

However, its precision is approximately 18.15%, meaning that a substantial proportion of generated alerts are false positives.

This trade-off demonstrates why model-generated alerts should support human investigation rather than automatically establish financial crime.

## 7. Monitoring Methodology

SENTINEL compares two historical windows to identify potential changes in transaction behaviour and observed model performance.

The comparison is retrospective and uses original BankSim benchmark labels for performance calculations.

**Important limitations:**
- Only two historical windows are compared.
- BankSim is synthetic benchmark data.
- Observed statistical changes do not independently establish concept drift.
- Changes may reflect legitimate behavioural variation or seasonality.
- Benchmark labels are not available as live investigator feedback.
- The current implementation is not a formal statistical drift-detection algorithm.

Monitoring results are intended to support human review, not automatically trigger model replacement or retraining.

## 8. Backend API

The FastAPI backend exposes the following endpoints:

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/health` | Backend health |
| GET | `/api/overview` | Dashboard metrics and analytics |
| GET | `/api/alerts` | Retrieve flagged transactions |
| GET | `/api/investigations/{transaction_id}` | Investigate a transaction |
| GET | `/api/monitoring/summary` | Retrieve monitoring comparisons |
| POST | `/api/cases/transactions/{transaction_id}/feedback` | Submit investigator feedback |
| GET | `/api/cases` | List investigation cases |
| GET | `/api/cases/{case_id}` | Retrieve case details and review history |

Interactive API documentation is available through Swagger UI.

## 9. Project Structure

```text
sentinel-financial-crime-intelligence-prototype/
│
├── backend/
│   └── app/
│       ├── main.py
│       ├── schemas/
│       │   └── feedback.py
│       └── services/
│           ├── investigation_service.py
│           ├── monitoring_service.py
│           └── feedback_service.py
│
├── frontend/
│   ├── app.py
│   ├── api_client.py
│   ├── theme.py
│   ├── components/
│   │   └── relationship_graph.py
│   └── ui_pages/
│       ├── dashboard.py
│       ├── investigation.py
│       ├── monitoring.py
│       └── cases.py
│
├── ml/
│   ├── dataset_audit.py
│   ├── preprocessing/
│   │   └── prepare_banksim.py
│   └── training/
│       └── train_baseline.py
│
├── data/
│   ├── raw/
│   └── processed/
│
├── .streamlit/
│   └── config.toml
│
├── README.md
├── requirements.txt
└── .gitignore
```

Generated datasets, prediction files, model artifacts and the local SQLite database are maintained locally and should not be committed unless explicitly required.

## 10. Installation and Execution

### Prerequisites

- Python 3.12
- pip
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/Itssonia7/sentinel-financial-crime-intelligence-prototype.git

cd sentinel-financial-crime-intelligence-prototype
```

### Step 2: Create a Virtual Environment

```bash
python3.12 -m venv .venv

source .venv/bin/activate
```

### Step 3: Install Dependencies

```bash
python -m pip install --upgrade pip

pip install -r requirements.txt
```

### Step 4: Prepare the Dataset

Obtain the BankSim transaction dataset and place the primary transaction CSV here:

```text
data/raw/bs140513_032310.csv
```

Run the dataset audit:

```bash
python ml/dataset_audit.py
```

Preprocess the transactions:

```bash
python ml/preprocessing/prepare_banksim.py
```

Train and evaluate the baseline model:

```bash
python ml/training/train_baseline.py
```

These steps generate the cleaned transaction data, predictions and model artifacts required by the backend.

### Step 5: Start the Backend

Open Terminal 1:

```bash
cd sentinel-financial-crime-intelligence-prototype

source .venv/bin/activate

uvicorn app.main:app --app-dir backend --reload --port 8080
```

Backend:

`http://127.0.0.1:8080`

Swagger documentation:

`http://127.0.0.1:8080/docs`

### Step 6: Start the Frontend

Open Terminal 2:

```bash
cd sentinel-financial-crime-intelligence-prototype

source .venv/bin/activate

python -m streamlit run frontend/app.py --server.port 8501
```

Open:

`http://localhost:8501`

Both the backend and frontend must be running for the complete application to work.

## 11. Feedback and Data Persistence

Investigator feedback is stored in a local SQLite database:

```text
data/sentinel_cases.sqlite3
```

The database contains:
- Investigation cases.
- Current investigation outcomes.
- Latest investigator notes.
- Case creation and update timestamps.
- Individual feedback-history records.

Every review is retained independently of the original BankSim benchmark labels.

The current prototype does not implement user authentication or role-based access control. Reviewer identifiers are demonstration metadata.

## 12. Current Limitations

SENTINEL is a hackathon prototype, not a production banking system.

Known limitations include:

1. The baseline model uses a limited feature set.
2. Precision remains relatively low because of false-positive alerts.
3. Relationship investigation currently focuses on customers and merchants.
4. Monitoring uses two retrospective windows rather than a formal drift detector.
5. Benchmark performance calculations rely on synthetic dataset labels.
6. SQLite is used for local demonstration rather than production-scale case storage.
7. Authentication, authorisation and production security controls are not implemented.
8. Investigator feedback does not automatically retrain or modify the model.

## 13. Future Enhancements

Potential future development includes:

- Advanced entity resolution and multi-hop relationship analysis.
- Account, device and beneficiary relationship modelling.
- Statistical data-drift and concept-drift detection.
- Delayed-label handling and feedback-aware model evaluation.
- Model calibration and precision improvement.
- Human-reviewed model updates.
- Role-based access control and audit logging.
- Scalable database deployment.

These enhancements are future scope and are not represented as completed features.

*Built as a focused financial crime intelligence prototype combining machine learning, relationship investigation, behavioural monitoring and human oversight.*

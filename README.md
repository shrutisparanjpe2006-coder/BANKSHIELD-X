# BANKSHIELD X

**AI-Assisted Banking Security Monitoring and Threat Intelligence Platform**

BANKSHIELD X is a Python-based banking security monitoring prototype combining explainable risk scoring, machine-learning anomaly detection, incident management, application integrity monitoring, and Databricks-based data engineering.

> **Project status:** Student/Open-Source MVP. Uses synthetic banking security events only. It is not a production banking security product, antivirus, firewall, or replacement for a bank Security Operations Center (SOC).

## Key Features

## Project Screenshots

### 1. Desktop Security Operations
![BANKSHIELD X Desktop SOC](screenshots/desktop-soc.png)

### 2. Executive Overview Dashboard
![Executive Overview](screenshots/executive-overview.png)

### 3. Risk Analysis
![Risk Analysis](screenshots/executive-risk-events.png)

### 4. Threat Intelligence Center
![Threat Intelligence](screenshots/threat-intelligence.png)

### 5. Databricks Gold Threat Events
![Databricks Gold](screenshots/databricks-gold.png)

- **Desktop Security Operations Center:** Windows-friendly Tkinter application for monitoring security events.
- **Web Security Dashboard:** Interactive Streamlit and Plotly dashboard with executive analytics and threat intelligence.
- **Synthetic Event Generation:** Generates sample banking security events for demonstration.
- **Risk Detection:** Combines rule-based risk scoring with Isolation Forest anomaly detection.
- **Explainable Alerts:** Provides reasons behind suspicious activity classifications.
- **Incident Management:** Tracks incidents through Open, Investigating, and Resolved states.
- **Integrity Monitoring:** Uses SHA-256 hashing to identify changes to monitored application files.
- **Simulated Incident Response:** Demonstrates containment workflows without performing real infrastructure changes.
- **Databricks Lakehouse Pipeline:** PySpark Bronze, Silver, and Gold data processing.

## Technology Stack

| Component | Technology |
|---|---|
| Programming | Python |
| Desktop Application | Tkinter |
| Web Dashboard | Streamlit |
| Visualization | Plotly |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, Isolation Forest |
| Big Data Engineering | Databricks, PySpark |
| Data Storage | Delta Lake, CSV |
| Integrity Monitoring | SHA-256 |
| Testing | Pytest |

## System Architecture

1. Synthetic banking security events are generated.
2. The Python detection engine evaluates events using risk rules and Isolation Forest anomaly detection.
3. Events are processed through the Databricks Bronze, Silver, and Gold pipeline.
4. Databricks Gold results are exported as CSV and copied into the local project.
5. The Streamlit Data Intelligence page reads the exported Gold dataset.
6. The desktop application and web dashboard provide monitoring and investigation interfaces.

**Note:** The current Databricks-to-dashboard integration uses an exported Gold CSV snapshot. It is not a continuously synchronized Databricks connection.

## Project Structure

```text
BANKSHIELD-X/
│
├── app.py
├── web_app.py
├── engine.py
├── generate_data.py
├── requirements.txt
├── README.md
│
├── dashboard/
│   ├── analytics.py
│   ├── executive_dashboard.py
│   └── fraud_dashboard.py
│
├── fraud_engine/
│   ├── explainability.py
│   ├── fraud_detector.py
│   └── risk_scoring.py
│
├── databricks/
│   └── bankshield_pipeline.py
│
├── data/
│   ├── synthetic/
│   ├── incidents/
│   └── databricks/
│       └── gold_export/
│
├── security/
├── tests/
└── docs/
```

## Installation and Quick Start

**Requirements:** Python 3.10 or newer.

### 1. Clone the repository

```bash
git clone https://github.com/shrutisparanjape2006-coder/BANKSHIELD-X.git
cd BANKSHIELD-X
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Generate synthetic data

```bash
python generate_data.py
```

### 5. Launch the desktop application

```bash
python app.py
```

### 6. Launch the web dashboard

Open another terminal in the project directory, activate the virtual environment, and run:

```bash
python -m streamlit run web_app.py
```

The dashboard will provide a local browser interface.

## Databricks Integration

Databricks is a core component of BANKSHIELD X.

### Pipeline workflow

**Bronze → Silver → Gold**

1. Create a Databricks workspace.
2. Configure the required compute environment.
3. Upload `databricks/bankshield_pipeline.py` as a notebook.
4. Configure the input dataset and output locations.
5. Execute the notebook cells.
6. Generate Bronze, Silver, and Gold Delta outputs.
7. Export the Gold dataset as CSV.
8. Copy the exported CSV into `data/databricks/gold_export/` for dashboard analysis.

Example Unity Catalog configuration:

```python
INPUT_PATH = "/Volumes/workspace/default/bankshield_data/banking_events.csv"

OUTPUT_BASE = "/Volumes/workspace/default/bankshield_data/bankshield_output"
```

## Running Tests

Execute the automated tests:

```bash
python -m pytest -v
```

## Demonstration Scenarios

- Normal activity: low-risk classification.
- Repeated failed logins: elevated risk alert.
- Unusually large record access: suspicious activity alert.
- Unknown device: additional risk contribution.
- Integrity change: SHA-256 integrity verification.
- Incident investigation: update incident status.
- Simulated containment: demonstrate a response workflow without real account blocking.

## Security Boundaries and Limitations

- Uses synthetic banking security data.
- Does not connect to real banking accounts.
- Does not execute real account blocking or infrastructure containment.
- Machine-learning anomaly scores are experimental and require validation.
- Production deployment would require secure identity management, encryption and key management, audit infrastructure, network segmentation, security testing, regulatory assessment, and bank-specific integrations.

## Future Enhancements

- Automated Databricks pipeline orchestration.
- Secure synchronization between Databricks and dashboard services.
- Advanced threat detection and model evaluation.
- Role-based access control.
- Persistent audit logging.
- Production-grade deployment architecture.

## Project Repository

**GitHub:** https://github.com/shrutisparanjape2006-coder/BANKSHIELD-X

---

**BANKSHIELD X — Turning banking security events into actionable threat intelligence.**
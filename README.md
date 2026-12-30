# BANKSHIELD X

AI-powered banking security monitoring and self-defence prototype.

> Student/open-source MVP. Uses synthetic data only. It is not a production banking security product, antivirus, firewall, or a substitute for a bank SOC.

## MVP capabilities
- Windows-friendly desktop SOC using Python Tkinter.
- Synthetic banking security-event generator.
- Explainable rule-based risk scoring and Isolation Forest anomaly scoring.
- Application integrity monitoring using SHA-256 hashes.
- Simulated incident response (no real account blocking or infrastructure changes).
- Databricks PySpark notebook for Bronze/Silver/Gold processing.

## Quick start (Python 3.10+)
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
python generate_data.py
python app.py
```

The app generates demo events if `data/synthetic/banking_events.csv` does not exist.

## Databricks (mandatory project component)
1. Create a Databricks workspace and a development cluster/serverless compute that supports your account.
2. Upload `databricks/bankshield_pipeline.py` as a notebook.
3. Set `INPUT_PATH` to a location containing `banking_events.csv` (for example a Unity Catalog Volume or supported cloud storage path).
4. Set `OUTPUT_BASE` to a writable location.
5. Run all cells. The notebook creates Bronze, Silver and Gold Delta outputs.
6. For the submission, capture screenshots of successful execution and the Gold summary.

The local desktop app is independently runnable. The Databricks notebook is the cloud data-engineering pipeline; the next integration sprint can connect its Gold output to the desktop API.

## Demo scenarios
- Normal activity: low risk.
- Repeated failed logins: rule-based high-risk alert.
- Large unusual record access: suspicious activity alert.
- Integrity change: change a monitored file and click **Run integrity check**.
- Response: select an incident and click **Simulate containment**. This only changes the demo incident state.

## Project structure
- `app.py` — desktop SOC
- `engine.py` — detection and integrity logic
- `generate_data.py` — synthetic event generator
- `databricks/` — Databricks PySpark pipeline
- `tests/` — unit tests
- `docs/` — architecture and threat model

## Security boundaries
The desktop client does not hold bank credentials or encryption keys. The MVP uses synthetic data and simulated responses. Production deployment would require independent identity, key management, audit storage, network segmentation, security assessment, regulatory review, and bank-specific integration.

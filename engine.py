from pathlib import Path
import hashlib
import pandas as pd
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

FEATURES = ["failed_login_count", "records_accessed", "hour_of_day", "unknown_device"]

def load_events(path="data/synthetic/banking_events.csv"):
    p = Path(path)
    if not p.exists():
        from generate_data import generate
        generate()
    df = pd.read_csv(p)
    df["unknown_device"] = (df["device_status"] == "unknown").astype(int)
    return df

def analyse(df):
    data = df.copy()
    if "unknown_device" not in data.columns:
        data["unknown_device"] = (data["device_status"] == "unknown").astype(int) if "device_status" in data.columns else 0
    # Explainable rules are retained as a fallback if ML is unavailable.
    data["rule_score"] = (
        (data["failed_login_count"] >= 5).astype(int) * 35
        + (data["records_accessed"] >= 1000).astype(int) * 35
        + (data["unknown_device"] == 1).astype(int) * 20
        + ((data["hour_of_day"] <= 5).astype(int) * 10)
    ).clip(0, 100)
    X = data[FEATURES].astype(float)
    if len(data) >= 30:
        model = IsolationForest(n_estimators=120, contamination=0.09, random_state=42)
        model.fit(X)
        raw = -model.decision_function(X)
        lo, hi = float(raw.min()), float(raw.max())
        data["anomaly_score"] = ((raw - lo) / (hi - lo + 1e-9) * 100).round(1)
    else:
        data["anomaly_score"] = 0.0
    data["risk_score"] = (0.7 * data["rule_score"] + 0.3 * data["anomaly_score"]).round(1)
    data["severity"] = pd.cut(
        data["risk_score"], bins=[-1, 29, 49, 74, 101],
        labels=["LOW", "MODERATE", "HIGH", "CRITICAL"]
    ).astype(str)
    data["reason"] = data.apply(explain, axis=1)
    return data.sort_values("risk_score", ascending=False)

def explain(row):
    reasons = []
    if row["failed_login_count"] >= 5: reasons.append("repeated failed logins")
    if row["records_accessed"] >= 1000: reasons.append("unusually large data access")
    if row["unknown_device"] == 1: reasons.append("unregistered device")
    if row["hour_of_day"] <= 5: reasons.append("unusual access hour")
    return ", ".join(reasons) if reasons else "no high-risk rule triggered; anomaly score considered"

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()

def check_integrity(manifest="security/integrity_manifest.json"):
    import json
    p = Path(manifest)
    if not p.exists():
        return [{"file": "manifest", "status": "NOT_INITIALISED"}]
    items = json.loads(p.read_text())
    results = []
    for name, expected in items.items():
        target = Path(name)
        actual = sha256(target) if target.exists() else None
        results.append({"file": name, "status": "OK" if actual == expected else "CHANGED_OR_MISSING"})
    return results

def create_manifest(paths, manifest="security/integrity_manifest.json"):
    import json
    data = {str(p): sha256(p) for p in paths if Path(p).is_file()}
    Path(manifest).parent.mkdir(parents=True, exist_ok=True)
    Path(manifest).write_text(json.dumps(data, indent=2))

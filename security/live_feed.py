
from pathlib import Path
from datetime import datetime, timezone
import random
import pandas as pd

DATA_PATH = Path("data/synthetic/banking_events.csv")


def append_live_event():
    """Generate and append one synthetic banking security event."""

    if not DATA_PATH.exists():
        from generate_data import generate
        generate()

    existing = pd.read_csv(DATA_PATH, usecols=["event_id"])

    last_id = max(
        int(event_id.split("_")[1])
        for event_id in existing["event_id"]
    )

    now = datetime.now(timezone.utc)
    hour = now.hour

    suspicious = random.random() < 0.09

    failed = (
        random.randint(5, 15)
        if suspicious
        else random.choices([0, 1, 2], [0.75, 0.20, 0.05])[0]
    )

    records = (
        random.randint(1500, 9000)
        if suspicious and random.random() < 0.5
        else random.randint(1, 80)
    )

    device = (
        "unknown"
        if suspicious and random.random() < 0.6
        else "registered"
    )

    event = {
        "event_id": f"evt_{last_id + 1:06d}",
        "event_timestamp": now.isoformat(),
        "user_id": f"employee_{random.randint(1, 40):03d}",
        "event_type": random.choice([
            "LOGIN",
            "DATA_ACCESS",
            "API_REQUEST",
            "CONFIG_CHANGE"
        ]),
        "failed_login_count": failed,
        "records_accessed": records,
        "hour_of_day": hour,
        "device_status": device,
        "source_ip": f"192.0.2.{random.randint(1, 240)}",
        "is_synthetic_attack": int(suspicious)
    }

    pd.DataFrame([event]).to_csv(
        DATA_PATH,
        mode="a",
        header=False,
        index=False
    )

    return event

from pathlib import Path
import random
from datetime import datetime, timedelta, timezone
import pandas as pd

OUT = Path("data/synthetic/banking_events.csv")
random.seed(42)

def generate(n=1200):
    rows = []
    start = datetime.now(timezone.utc) - timedelta(days=7)
    users = [f"employee_{i:03d}" for i in range(1, 41)]
    for i in range(n):
        ts = start + timedelta(seconds=i * 420)
        user = random.choice(users)
        suspicious = random.random() < 0.09
        failed = random.randint(5, 15) if suspicious else random.choices([0,1,2], [0.75,0.2,0.05])[0]
        records = random.randint(1500, 9000) if suspicious and random.random() < .5 else random.randint(1, 80)
        hour = random.choice([0,1,2,3]) if suspicious else random.randint(7, 20)
        device = "unknown" if suspicious and random.random() < .6 else "registered"
        event = random.choice(["LOGIN","DATA_ACCESS","API_REQUEST","CONFIG_CHANGE"])
        rows.append({
            "event_id": f"evt_{i+1:06d}",
            "event_timestamp": (ts + timedelta(hours=hour-12)).isoformat(),
            "user_id": user,
            "event_type": event,
            "failed_login_count": failed,
            "records_accessed": records,
            "hour_of_day": hour,
            "device_status": device,
            "source_ip": f"192.0.2.{random.randint(1, 240)}",
            "is_synthetic_attack": int(suspicious)
        })
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"Generated {n} synthetic events at {OUT}")

if __name__ == "__main__":
    generate()

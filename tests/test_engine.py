import unittest
import pandas as pd
from engine import analyse

class EngineTests(unittest.TestCase):
    def test_high_risk_rules(self):
        df = pd.DataFrame([{
            "event_id":"x", "user_id":"u", "event_type":"LOGIN",
            "failed_login_count":8, "records_accessed":5000,
            "hour_of_day":2, "device_status":"unknown"
        }])
        result = analyse(df)
        self.assertGreaterEqual(float(result.iloc[0]["rule_score"]), 90)
        self.assertIn(result.iloc[0]["severity"], ["HIGH", "CRITICAL"])

if __name__ == "__main__":
    unittest.main()

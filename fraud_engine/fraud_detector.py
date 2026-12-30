
from pathlib import Path
import pandas as pd

from engine import load_events, analyse


class FraudDetectionEngine:

    def __init__(self):
        self.results = None

    def detect(self, input_path=None):

        # Load existing banking events
        if input_path:
            events = load_events(input_path)
        else:
            events = load_events()

        # Run existing ML + rule-based analysis
        results = analyse(events)

        self.results = results

        return results

    def save_results(self, output_path="data/fraud_detection_results.csv"):

        if self.results is None:
            raise ValueError("Run fraud detection before saving results.")

        output = Path(output_path)
        output.parent.mkdir(parents=True, exist_ok=True)

        self.results.to_csv(output, index=False)

        return str(output)

    def get_summary(self):

        if self.results is None:
            return {"status": "NOT_RUN"}

        return {
            "total_events": len(self.results),
            "critical": int(
                (self.results["severity"] == "CRITICAL").sum()
            ),
            "high": int(
                (self.results["severity"] == "HIGH").sum()
            ),
            "moderate": int(
                (self.results["severity"] == "MODERATE").sum()
            ),
            "low": int(
                (self.results["severity"] == "LOW").sum()
            ),
            "average_risk": round(
                float(self.results["risk_score"].mean()), 2
            )
        }


if __name__ == "__main__":

    detector = FraudDetectionEngine()

    results = detector.detect()

    saved_file = detector.save_results()

    print("\nBANKSHIELD X - FRAUD DETECTION")
    print("=" * 45)

    print(results[
        ["risk_score", "severity", "reason"]
    ].head(10).to_string(index=False))

    print("\nSUMMARY")
    print(detector.get_summary())

    print("\nResults saved:", saved_file)

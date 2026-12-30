
import pandas as pd


class RiskScoringEngine:

    SEVERITY_LEVELS = {
        "LOW": (0, 29),
        "MODERATE": (30, 49),
        "HIGH": (50, 74),
        "CRITICAL": (75, 100)
    }

    def calculate(self, data):

        results = data.copy()

        if "risk_score" not in results.columns:
            raise ValueError("Risk score missing. Run fraud detection first.")

        results["risk_score"] = (
            pd.to_numeric(results["risk_score"], errors="coerce")
            .fillna(0)
            .clip(0, 100)
        )

        results["risk_level"] = results["risk_score"].apply(
            self.classify
        )

        results["requires_investigation"] = (
            results["risk_score"] >= 50
        )

        return results

    def classify(self, score):

        for level, (minimum, maximum) in self.SEVERITY_LEVELS.items():
            if minimum <= score <= maximum:
                return level

        return "CRITICAL" if score > 100 else "LOW"

    def summary(self, data):

        if data.empty:
            return {"total": 0}

        return {
            "total": len(data),
            "critical": int((data["risk_level"] == "CRITICAL").sum()),
            "high": int((data["risk_level"] == "HIGH").sum()),
            "moderate": int((data["risk_level"] == "MODERATE").sum()),
            "low": int((data["risk_level"] == "LOW").sum()),
            "investigation_required": int(
                data["requires_investigation"].sum()
            ),
            "average_risk": round(
                float(data["risk_score"].mean()), 2
            )
        }

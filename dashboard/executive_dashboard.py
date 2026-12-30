
import tkinter as tk
from tkinter import ttk
from pathlib import Path
import json
import pandas as pd


BG = "#0b1220"
PANEL = "#172338"
HEADER = "#101d31"
TEXT = "#e8eef7"
MUTED = "#9fb0c5"
CYAN = "#62dfd1"
GREEN = "#62dfb1"
RED = "#ff647c"
ORANGE = "#f0bd64"
BLUE = "#559cff"


class ExecutiveDashboard:

    def __init__(self, parent, events):

        self.events = events.copy()

        self.window = tk.Toplevel(parent)
        self.window.title("BANKSHIELD X | Executive Dashboard")
        self.window.geometry("1180x760")
        self.window.minsize(950, 650)
        self.window.configure(bg=BG)

        self.build()

    def load_incidents(self):

        path = Path("data/incidents/incidents.json")

        if not path.exists():
            return []

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            return data if isinstance(data, list) else []

        except (OSError, json.JSONDecodeError):
            return []

    def build(self):

        # HEADER
        header = tk.Frame(
            self.window,
            bg=HEADER,
            padx=24,
            pady=18
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="⬡  BANKSHIELD X",
            bg=HEADER,
            fg=GREEN,
            font=("Segoe UI", 21, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="EXECUTIVE RISK INTELLIGENCE CENTRE",
            bg=HEADER,
            fg=MUTED,
            font=("Segoe UI", 10, "bold")
        ).pack(side="right")

        # MAIN CONTENT
        body = tk.Frame(
            self.window,
            bg=BG,
            padx=22,
            pady=18
        )
        body.pack(fill="both", expand=True)

        tk.Label(
            body,
            text="Security Overview",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 19, "bold")
        ).pack(anchor="w")

        tk.Label(
            body,
            text="Banking threat monitoring and risk intelligence",
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(3, 16))

        # CALCULATE METRICS
        total = len(self.events)

        risk = (
            pd.to_numeric(
                self.events.get(
                    "risk_score",
                    pd.Series(dtype=float)
                ),
                errors="coerce"
            ).fillna(0)
        )

        high = int((risk >= 50).sum())
        critical = int((risk >= 75).sum())

        unknown = 0

        if "device_status" in self.events.columns:
            unknown = int(
                (self.events["device_status"] == "unknown").sum()
            )

        incidents = self.load_incidents()

        open_count = sum(
            1 for item in incidents
            if item.get("status", "OPEN") == "OPEN"
        )

        investigating = sum(
            1 for item in incidents
            if item.get("status") == "INVESTIGATING"
        )

        resolved = sum(
            1 for item in incidents
            if item.get("status") == "RESOLVED"
        )

        # KPI CARDS
        cards = tk.Frame(body, bg=BG)
        cards.pack(fill="x", pady=(0, 20))

        metrics = [
            ("TOTAL EVENTS", total, BLUE),
            ("HIGH / CRITICAL", high, RED),
            ("CRITICAL EVENTS", critical, ORANGE),
            ("UNKNOWN DEVICES", unknown, CYAN),
            ("OPEN INCIDENTS", open_count, GREEN)
        ]

        for label, value, color in metrics:

            card = tk.Frame(
                cards,
                bg=PANEL,
                padx=13,
                pady=15
            )

            card.pack(
                side="left",
                fill="both",
                expand=True,
                padx=5
            )

            tk.Label(
                card,
                text=label,
                bg=PANEL,
                fg=MUTED,
                font=("Segoe UI", 8, "bold")
            ).pack(anchor="w")

            tk.Label(
                card,
                text=str(value),
                bg=PANEL,
                fg=color,
                font=("Segoe UI", 23, "bold")
            ).pack(anchor="w", pady=(7, 0))

        # TWO-COLUMN AREA
        lower = tk.Frame(body, bg=BG)
        lower.pack(fill="both", expand=True)

        left = tk.Frame(lower, bg=PANEL, padx=15, pady=15)
        left.pack(side="left", fill="both", expand=True, padx=(0, 8))

        right = tk.Frame(lower, bg=PANEL, padx=15, pady=15)
        right.pack(side="left", fill="both", expand=True, padx=(8, 0))

        # RISK DISTRIBUTION CHART
        tk.Label(
            left,
            text="RISK DISTRIBUTION",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        chart = tk.Canvas(
            left,
            bg=PANEL,
            height=260,
            highlightthickness=0
        )
        chart.pack(fill="both", expand=True, pady=12)

        severity_data = [
            ("LOW", int((risk < 30).sum()), GREEN),
            ("MODERATE", int(((risk >= 30) & (risk < 50)).sum()), BLUE),
            ("HIGH", int(((risk >= 50) & (risk < 75)).sum()), ORANGE),
            ("CRITICAL", int((risk >= 75).sum()), RED)
        ]

        chart_width = 450
        bar_start = 105
        max_bar = 280
        max_value = max([item[1] for item in severity_data] + [1])

        for index, (label, value, color) in enumerate(severity_data):

            y = 35 + index * 55

            chart.create_text(
                8, y + 10,
                text=label,
                anchor="w",
                fill=MUTED,
                font=("Segoe UI", 9, "bold")
            )

            chart.create_rectangle(
                bar_start,
                y,
                bar_start + max_bar,
                y + 23,
                fill="#22344d",
                outline=""
            )

            bar_width = (value / max_value) * max_bar

            if value > 0:
                chart.create_rectangle(
                    bar_start,
                    y,
                    bar_start + bar_width,
                    y + 23,
                    fill=color,
                    outline=""
                )

            chart.create_text(
                bar_start + max_bar + 25,
                y + 11,
                text=str(value),
                fill=TEXT,
                font=("Segoe UI", 10, "bold")
            )

        # INCIDENT SUMMARY
        tk.Label(
            right,
            text="INCIDENT MANAGEMENT",
            bg=PANEL,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w")

        for label, value, color in [
            ("Open", open_count, RED),
            ("Investigating", investigating, ORANGE),
            ("Resolved", resolved, GREEN)
        ]:

            row = tk.Frame(right, bg=PANEL)
            row.pack(fill="x", pady=15)

            tk.Label(
                row,
                text=label,
                bg=PANEL,
                fg=MUTED,
                font=("Segoe UI", 11)
            ).pack(side="left")

            tk.Label(
                row,
                text=str(value),
                bg=PANEL,
                fg=color,
                font=("Segoe UI", 15, "bold")
            ).pack(side="right")

        tk.Frame(
            right,
            bg="#2a3b53",
            height=1
        ).pack(fill="x", pady=15)

        average = float(risk.mean()) if len(risk) else 0

        tk.Label(
            right,
            text="AVERAGE RISK SCORE",
            bg=PANEL,
            fg=MUTED,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w")

        tk.Label(
            right,
            text=f"{average:.1f} / 100",
            bg=PANEL,
            fg=CYAN,
            font=("Segoe UI", 25, "bold")
        ).pack(anchor="w", pady=10)

        # RECENT HIGH-RISK EVENTS
        tk.Label(
            body,
            text="TOP RISK EVENTS",
            bg=BG,
            fg=TEXT,
            font=("Segoe UI", 12, "bold")
        ).pack(anchor="w", pady=(18, 8))

        columns = (
            "event_id",
            "user_id",
            "event_type",
            "risk_score",
            "severity"
        )

        tree = ttk.Treeview(
            body,
            columns=columns,
            show="headings",
            height=5
        )

        for column in columns:
            tree.heading(
                column,
                text=column.replace("_", " ").title()
            )
            tree.column(column, width=150, anchor="center")

        tree.pack(fill="x")

        if "risk_score" in self.events.columns:

            top_events = self.events.sort_values(
                "risk_score",
                ascending=False
            ).head(5)

            for _, event in top_events.iterrows():

                tree.insert(
                    "",
                    "end",
                    values=tuple(
                        event.get(column, "")
                        for column in columns
                    )
                )

        # FOOTER
        tk.Label(
            body,
            text=(
                "BANKSHIELD X | DEMONSTRATION ENVIRONMENT | "
                "SYNTHETIC BANKING EVENTS"
            ),
            bg=BG,
            fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(anchor="e", pady=12)

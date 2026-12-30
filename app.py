
import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime, timezone
import json

from dashboard.executive_dashboard import ExecutiveDashboard
from engine import load_events, analyse, check_integrity
from security.live_feed import append_live_event


class BankShieldApp:

    def open_dashboard(self):
        from dashboard.executive_dashboard import ExecutiveDashboard

        self.refresh()
        ExecutiveDashboard(self.root, self.df)

    def open_incident_manager(self):

        incident_file = Path("data/incidents/incidents.json")
        audit_file = Path("data/incidents/audit_log.jsonl")

        incident_file.parent.mkdir(parents=True, exist_ok=True)

        if not incident_file.exists():
            incidents = []
        else:
            try:
                with open(incident_file, "r", encoding="utf-8") as file:
                    incidents = json.load(file)
                if not isinstance(incidents, list):
                    raise ValueError("Invalid incident data.")
            except (json.JSONDecodeError, ValueError) as error:
                messagebox.showerror("Storage error", str(error))
                return

        window = tk.Toplevel(self.root)
        window.title("BANKSHIELD X | Incident Management")
        window.geometry("900x550")
        window.configure(bg="#0b1220")

        tk.Label(
            window,
            text="INCIDENT MANAGEMENT CENTRE",
            bg="#101d31",
            fg="#62dfb1",
            font=("Segoe UI", 18, "bold"),
            padx=20,
            pady=18
        ).pack(fill="x")

        columns = (
            "incident_id", "event_id", "user_id",
            "severity", "risk_score", "status"
        )

        tree = ttk.Treeview(
            window,
            columns=columns,
            show="headings",
            height=12
        )

        widths = [230, 120, 110, 100, 90, 130]

        for column, width in zip(columns, widths):
            tree.heading(
                column,
                text=column.replace("_", " ").title()
            )
            tree.column(column, width=width, anchor="center")

        tree.pack(fill="both", expand=True, padx=15, pady=15)

        def load_incidents():
            for item in tree.get_children():
                tree.delete(item)

            try:
                with open(
                    incident_file, "r", encoding="utf-8"
                ) as file:
                    current = json.load(file)
            except (json.JSONDecodeError, OSError):
                messagebox.showerror(
                    "Error", "Could not load incidents."
                )
                return

            for incident in current:
                tree.insert(
                    "",
                    "end",
                    values=(
                        incident.get("incident_id", ""),
                        incident.get("event_id", ""),
                        incident.get("user_id", ""),
                        incident.get("severity", ""),
                        incident.get("risk_score", ""),
                        incident.get("status", "OPEN")
                    )
                )

        controls = tk.Frame(window, bg="#0b1220")
        controls.pack(fill="x", padx=15, pady=10)

        tk.Label(
            controls,
            text="Update incident status:",
            bg="#0b1220",
            fg="white",
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=8)

        status_box = ttk.Combobox(
            controls,
            values=["OPEN", "INVESTIGATING", "RESOLVED"],
            state="readonly",
            width=18
        )
        status_box.set("OPEN")
        status_box.pack(side="left", padx=8)

        def update_status():

            selected = tree.selection()

            if not selected:
                messagebox.showwarning(
                    "Select incident",
                    "Please select an incident first.",
                    parent=window
                )
                return

            new_status = status_box.get()

            if not new_status:
                return

            incident_id = tree.item(
                selected[0], "values"
            )[0]

            try:
                with open(
                    incident_file, "r", encoding="utf-8"
                ) as file:
                    current = json.load(file)

                incident = next(
                    (
                        item for item in current
                        if item.get("incident_id") == incident_id
                    ),
                    None
                )

                if incident is None:
                    messagebox.showerror(
                        "Error", "Incident no longer exists."
                    )
                    return

                old_status = incident.get("status", "OPEN")

                if old_status == new_status:
                    messagebox.showinfo(
                        "No change",
                        "Incident already has this status."
                    )
                    return

                incident["status"] = new_status
                incident["updated_at"] = datetime.now(
                    timezone.utc
                ).isoformat()

                with open(
                    incident_file, "w", encoding="utf-8"
                ) as file:
                    json.dump(current, file, indent=4)

                audit_entry = {
                    "incident_id": incident_id,
                    "action": "STATUS_CHANGED",
                    "old_status": old_status,
                    "new_status": new_status,
                    "timestamp": datetime.now(
                        timezone.utc
                    ).isoformat(),
                    "actor": "demo_analyst"
                }

                with open(
                    audit_file, "a", encoding="utf-8"
                ) as file:
                    file.write(json.dumps(audit_entry) + "\n")

                load_incidents()

                self.status.config(
                    text=f"Incident {incident_id}: {new_status}"
                )

                messagebox.showinfo(
                    "Updated",
                    f"Incident status changed to {new_status}.",
                    parent=window
                )

            except (OSError, json.JSONDecodeError) as error:
                messagebox.showerror(
                    "Update failed", str(error), parent=window
                )

        ttk.Button(
            controls,
            text="Update Status",
            command=update_status
        ).pack(side="left", padx=10)

        load_incidents()


    def __init__(self, root):
        self.root = root
        self.live_running = True

        root.title("BANKSHIELD X | Security Operations")
        root.geometry("1120x720")
        root.minsize(900, 600)

        self.df = analyse(load_events())

        self.build()
        self.refresh()

        self.root.protocol("WM_DELETE_WINDOW", self.close)
        self.root.after(5000, self.live_tick)

    # ==========================================
    # MAIN DASHBOARD UI
    # ==========================================

    def build(self):

        self.root.configure(bg="#0b1220")

        style = ttk.Style()
        style.theme_use("clam")

        style.configure(
            "Treeview",
            background="#172338",
            foreground="#e8eef7",
            fieldbackground="#172338",
            rowheight=28
        )

        style.configure(
            "Treeview.Heading",
            background="#22344d",
            foreground="white"
        )

        header = tk.Frame(
            self.root,
            bg="#101d31",
            padx=20,
            pady=16
        )
        header.pack(fill="x")

        tk.Label(
            header,
            text="⬡  BANKSHIELD X",
            bg="#101d31",
            fg="#62dfb1",
            font=("Segoe UI", 20, "bold")
        ).pack(side="left")

        tk.Label(
            header,
            text="BANKING THREAT DETECTION & SELF-DEFENCE",
            bg="#101d31",
            fg="#b9c7d9",
            font=("Segoe UI", 10)
        ).pack(side="right")

        body = tk.Frame(
            self.root,
            bg="#0b1220",
            padx=18,
            pady=16
        )
        body.pack(fill="both", expand=True)

        # METRIC CARDS

        cards = tk.Frame(body, bg="#0b1220")
        cards.pack(fill="x")

        self.metrics = {}

        for key, label in [
            ("total", "Events analysed"),
            ("high", "High / critical"),
            ("unknown", "Unknown devices")
        ]:

            card = tk.Frame(
                cards,
                bg="#172338",
                padx=16,
                pady=12
            )
            card.pack(
                side="left",
                fill="x",
                expand=True,
                padx=(0, 10)
            )

            tk.Label(
                card,
                text=label,
                bg="#172338",
                fg="#9fb0c5",
                font=("Segoe UI", 10)
            ).pack(anchor="w")

            value = tk.Label(
                card,
                text="0",
                bg="#172338",
                fg="white",
                font=("Segoe UI", 22, "bold")
            )
            value.pack(anchor="w")

            self.metrics[key] = value

        # ACTION BUTTONS

        bar = tk.Frame(
            body,
            bg="#0b1220",
            pady=14
        )
        bar.pack(fill="x")

        ttk.Button(
            bar,
            text="Refresh analysis",
            command=self.refresh
        ).pack(side="left", padx=(0, 8))

        ttk.Button(
            bar,
            text="Run integrity check",
            command=self.integrity
            ).pack(side="left", padx=8)
        
        ttk.Button(
            bar,
            text="Simulate containment",
            command=self.contain
        ).pack(side="left", padx=8)

        ttk.Button(
            bar,
            text="Incident Management",
            command=self.open_incident_manager
        ).pack(side="left", padx=8)

        ttk.Button(
        bar,
        text="Executive Dashboard",
        command=self.open_dashboard
        ).pack(side="left", padx=8)

        tk.Label(
            bar,
            text="DEMO DATA ONLY — no real bank systems connected",
            bg="#0b1220",
            fg="#f0bd64",
            font=("Segoe UI", 9, "bold")
        ).pack(side="right")

        # THREAT QUEUE

        tk.Label(
            body,
            text="Threat investigation queue",
            bg="#0b1220",
            fg="white",
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w", pady=(0, 8))

        cols = (
            "event_id",
            "user_id",
            "event_type",
            "risk_score",
            "severity",
            "reason"
        )

        self.tree = ttk.Treeview(
            body,
            columns=cols,
            show="headings",
            height=13
        )

        widths = [115, 110, 120, 80, 95, 430]

        for column, width in zip(cols, widths):

            self.tree.heading(
                column,
                text=column.replace("_", " ").title()
            )

            self.tree.column(
                column,
                width=width,
                minwidth=70,
                anchor="w"
            )

        self.tree.pack(fill="both", expand=True)

        # DOUBLE CLICK TO INVESTIGATE

        self.tree.bind(
            "<Double-1>",
            self.investigate_event
        )

        # STATUS BAR

        self.status = tk.Label(
            body,
            text="Ready",
            bg="#0b1220",
            fg="#9fb0c5"
        )
        self.status.pack(anchor="w", pady=(10, 0))

    # ==========================================
    # REFRESH ANALYSIS
    # ==========================================

    def refresh(self):

        self.df = analyse(load_events())

        for item in self.tree.get_children():
            self.tree.delete(item)

        for _, row in self.df.head(100).iterrows():

            self.tree.insert(
                "",
                "end",
                values=(
                    row.event_id,
                    row.user_id,
                    row.event_type,
                    row.risk_score,
                    row.severity,
                    row.reason
                )
            )

        self.metrics["total"].config(
            text=str(len(self.df))
        )

        self.metrics["high"].config(
            text=str((self.df["risk_score"] >= 50).sum())
        )

        self.metrics["unknown"].config(
            text=str(
                (self.df["device_status"] == "unknown").sum()
            )
        )

        self.status.config(
            text="Analysis refreshed | Rule-based + Isolation Forest | Synthetic events"
        )

    # ==========================================
    # LIVE SECURITY EVENT MONITORING
    # ==========================================

    def live_tick(self):

        if not self.live_running:
            return

        try:

            event = append_live_event()

            self.refresh()

            self.status.config(
                text=(
                    f"LIVE | New event: {event['event_id']} | "
                    f"{event['event_type']} | "
                    f"Device: {event['device_status']}"
                )
            )

        except Exception as error:

            self.status.config(
                text=f"Live feed error: {error}"
            )

        if self.live_running:
            self.root.after(5000, self.live_tick)

    # ==========================================
    # THREAT INVESTIGATION CENTRE
    # ==========================================

    def investigate_event(self, event=None):

        selected = self.tree.selection()

        if not selected:
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        event_id = values[0]

        matched = self.df[
            self.df["event_id"] == event_id
        ]

        if matched.empty:

            messagebox.showerror(
                "Error",
                "Event not found."
            )
            return

        record = matched.iloc[0]

        window = tk.Toplevel(self.root)

        window.title(
            f"Investigation | {event_id}"
        )

        window.geometry("700x650")
        window.configure(bg="#0b1220")

        tk.Label(
            window,
            text="THREAT INVESTIGATION CENTRE",
            bg="#101d31",
            fg="#62dfb1",
            font=("Segoe UI", 17, "bold"),
            padx=15,
            pady=18
        ).pack(fill="x")

        tk.Label(
            window,
            text=f"Event ID: {event_id}",
            bg="#0b1220",
            fg="white",
            font=("Segoe UI", 13, "bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=15
        )

        details = tk.Text(
            window,
            bg="#172338",
            fg="#e8eef7",
            font=("Consolas", 10),
            height=19,
            wrap="word",
            padx=15,
            pady=12
        )

        details.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=5
        )

        fields = [
            ("User ID", "user_id"),
            ("Event Type", "event_type"),
            ("Timestamp", "event_timestamp"),
            ("Source IP", "source_ip"),
            ("Failed Logins", "failed_login_count"),
            ("Records Accessed", "records_accessed"),
            ("Hour of Day", "hour_of_day"),
            ("Device Status", "device_status"),
            ("Rule Score", "rule_score"),
            ("Anomaly Score", "anomaly_score"),
            ("Final Risk Score", "risk_score"),
            ("Severity", "severity"),
            ("Risk Explanation", "reason")
        ]

        for label, column in fields:

            details.insert(
                "end",
                f"{label}: {record[column]}\n\n"
            )

        details.configure(state="disabled")

        # CREATE SECURITY INCIDENT

        def create_incident():

            incident_dir = Path("data/incidents")

            incident_dir.mkdir(
                parents=True,
                exist_ok=True
            )

            incident_file = (
                incident_dir / "incidents.json"
            )

            incidents = []

            if incident_file.exists():

                try:

                    with open(
                        incident_file,
                        "r",
                        encoding="utf-8"
                    ) as file:

                        incidents = json.load(file)

                    if not isinstance(incidents, list):
                        raise ValueError(
                            "Incident file must contain a JSON list."
                        )

                except (json.JSONDecodeError, ValueError) as error:

                    messagebox.showerror(
                        "Incident storage error",
                        f"Could not read incident records: {error}",
                        parent=window
                    )
                    return

            # PREVENT DUPLICATE INCIDENTS

            if any(
                item.get("event_id") == event_id
                for item in incidents
            ):

                messagebox.showinfo(
                    "Already exists",
                    "An incident already exists for this event.",
                    parent=window
                )
                return

            incident_id = (
                f"INC-{datetime.now().strftime('%Y%m%d%H%M%S')}-"
                f"{event_id}"
            )

            incident = {
                "incident_id": incident_id,
                "event_id": event_id,
                "user_id": str(record["user_id"]),
                "severity": str(record["severity"]),
                "risk_score": float(record["risk_score"]),
                "reason": str(record["reason"]),
                "status": "OPEN",
                "created_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            incidents.append(incident)

            try:

                with open(
                    incident_file,
                    "w",
                    encoding="utf-8"
                ) as file:

                    json.dump(
                        incidents,
                        file,
                        indent=4
                    )

            except OSError as error:

                messagebox.showerror(
                    "Storage error",
                    f"Could not save incident: {error}",
                    parent=window
                )
                return

            messagebox.showinfo(
                "Incident Created",
                f"Incident {incident_id} created successfully.",
                parent=window
            )

            self.status.config(
                text=f"Incident created: {incident_id}"
            )

        ttk.Button(
            window,
            text="Create Security Incident",
            command=create_incident
        ).pack(pady=15)

    # ==========================================
    # FILE INTEGRITY CHECK
    # ==========================================

    def integrity(self):

        results = check_integrity()

        msg = "\n".join(
            f'{item["file"]}: {item["status"]}'
            for item in results
        )

        messagebox.showinfo(
            "Self-Defence | Integrity check",
            msg
        )

        self.status.config(
            text="Integrity check completed. Local prototype check."
        )

    # ==========================================
    # SIMULATED CONTAINMENT
    # ==========================================

    def contain(self):

        selected = self.tree.selection()

        if not selected:

            messagebox.showwarning(
                "Select incident",
                "Select an incident row first."
            )
            return

        values = self.tree.item(
            selected[0],
            "values"
        )

        if messagebox.askyesno(
            "Simulated response",
            f"Simulate containment for {values[0]} ({values[4]})?\n\n"
            "This only marks a demo action; no real system is changed."
        ):

            self.status.config(
                text=f"SIMULATED containment recorded for {values[0]}"
            )

            messagebox.showinfo(
                "Demo response",
                "Simulated containment recorded. No bank account "
                "or infrastructure was modified."
            )

    # ==========================================
    # CLOSE APPLICATION
    # ==========================================

    def close(self):

        self.live_running = False
        self.root.destroy()


# ==============================================
# APPLICATION ENTRY POINT
# ==============================================

if __name__ == "__main__":

    root = tk.Tk()

    app = BankShieldApp(root)

    root.mainloop()

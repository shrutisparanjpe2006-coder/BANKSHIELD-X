
from security.live_feed import append_live_event

import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
import json

from engine import load_events, analyse


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="BANKSHIELD X | Security Intelligence",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)


# --------------------------------------------------
# CUSTOM ENTERPRISE DESIGN
# --------------------------------------------------

st.markdown("""
<style>
.stApp {
    background-color: #0B1220;
    color: #E5E7EB;
}

[data-testid="stSidebar"] {
    background-color: #111C2E;
    border-right: 1px solid #263449;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #F1F5F9;
}

.metric-card {
    background: #172438;
    border: 1px solid #293B55;
    border-radius: 12px;
    padding: 18px;
    min-height: 115px;
}

.metric-label {
    color: #9CAFC5;
    font-size: 13px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 29px;
    font-weight: 700;
    margin-top: 8px;
}

.subtitle {
    color: #94A3B8;
    font-size: 14px;
}

.stButton button {
    background: #1769AA;
    color: white;
    border-radius: 8px;
    border: none;
}
</style>
""", unsafe_allow_html=True)


# --------------------------------------------------
# DATA LOADING
# --------------------------------------------------

@st.cache_data(ttl=5)
def get_data():
    events = load_events()
    return analyse(events)


def get_databricks_gold():
    folder = Path("data/databricks/gold_export")

    files = sorted(folder.glob("part-*.csv"))

    if not files:
        return pd.DataFrame()

    return pd.read_csv(files[0])


def get_incidents():
    path = Path("data/incidents/incidents.json")

    if not path.exists():
        return []

    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []

    except (json.JSONDecodeError, OSError):
        return []


# --------------------------------------------------
# SIDEBAR
# --------------------------------------------------

st.sidebar.markdown("# 🛡️ BANKSHIELD X")
st.sidebar.caption("BANKING SECURITY INTELLIGENCE")
st.sidebar.divider()

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Executive Overview",
        "Threat Intelligence",
        "Incident Management",
        "Data Intelligence"
    ]
)

st.sidebar.divider()

st.sidebar.markdown("### LIVE SECURITY OPERATIONS")

if st.sidebar.button(
    "＋ Generate Live Security Event",
    use_container_width=True
):
    try:
        event = append_live_event()

        st.session_state["last_live_event"] = event

        get_data.clear()

        st.rerun()

    except Exception as error:
        st.sidebar.error(f"Event generation failed: {error}")

st.sidebar.markdown("**SYSTEM STATUS**")
st.sidebar.success("Dashboard Online")
st.sidebar.caption("AI-assisted security monitoring")


# --------------------------------------------------
# LOAD ANALYTICS
# --------------------------------------------------

try:
    df = get_data()

except Exception as error:
    st.error(f"Unable to load security events: {error}")
    st.stop()

incidents = get_incidents()

total = len(df)

critical = int(
    (df["severity"] == "CRITICAL").sum()
)

high = int(
    (df["severity"] == "HIGH").sum()
)

unknown = int(
    (df["unknown_device"] == 1).sum()
)

average_risk = (
    float(df["risk_score"].mean()) if total else 0
)

open_incidents = sum(
    1 for item in incidents
    if str(item.get("status", "")).upper() == "OPEN"
)


# --------------------------------------------------
# HEADER
# --------------------------------------------------

st.markdown("# BANKSHIELD X")

st.markdown(
    '<p class="subtitle">AI-POWERED BANKING SECURITY & THREAT INTELLIGENCE PLATFORM</p>',
    unsafe_allow_html=True
)

st.divider()

if "last_live_event" in st.session_state:

    event = st.session_state["last_live_event"]

    st.success(
        "New synthetic security event generated successfully."
    )

    with st.expander(
        "View latest generated event",
        expanded=True
    ):
        st.json(event)


# --------------------------------------------------
# EXECUTIVE OVERVIEW
# --------------------------------------------------

if page == "Executive Overview":

    st.subheader("Security Overview")

    st.caption(
        "Current analysis of available banking security events"
    )

    columns = st.columns(5)

    metrics = [
        ("TOTAL EVENTS", total),
        ("HIGH RISK", high),
        ("CRITICAL", critical),
        ("UNKNOWN DEVICES", unknown),
        ("OPEN INCIDENTS", open_incidents)
    ]

    for col, (label, value) in zip(columns, metrics):

        with col:

            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value:,}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    left, right = st.columns(2)

    with left:

        st.subheader("Threat Severity Distribution")

        severity_order = [
            "CRITICAL",
            "HIGH",
            "MODERATE",
            "LOW"
        ]

        severity_data = (
            df["severity"]
            .value_counts()
            .reindex(severity_order, fill_value=0)
            .rename_axis("Severity")
            .reset_index(name="Events")
        )

        fig = px.pie(
            severity_data,
            names="Severity",
            values="Events",
            hole=0.65,
            color="Severity",
            color_discrete_map={
                "CRITICAL": "#EF4444",
                "HIGH": "#F97316",
                "MODERATE": "#EAB308",
                "LOW": "#22C55E"
            }
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0B1220",
            plot_bgcolor="#0B1220",
            margin=dict(
                t=20,
                b=20,
                l=10,
                r=10
            )
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:

        st.subheader("Risk Score Analysis")

        fig = px.histogram(
            df,
            x="risk_score",
            nbins=20,
            color_discrete_sequence=["#38BDF8"]
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0B1220",
            plot_bgcolor="#0B1220",
            xaxis_title="Risk Score",
            yaxis_title="Number of Events"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    st.subheader("Highest Risk Security Events")

    display_columns = [
        col for col in [
            "event_id",
            "risk_score",
            "severity",
            "reason"
        ]
        if col in df.columns
    ]

    st.dataframe(
        df[display_columns].head(10),
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Average Risk Score",
        f"{average_risk:.1f}/100"
    )

    st.divider()

    st.subheader("Recent Security Activity")

    recent_events = df.tail(10).iloc[::-1]

    recent_columns = [
        column for column in [
            "event_id",
            "event_timestamp",
            "event_type",
            "device_status",
            "risk_score",
            "severity"
        ]
        if column in recent_events.columns
    ]

    st.dataframe(
        recent_events[recent_columns],
        use_container_width=True,
        hide_index=True
    )


# --------------------------------------------------
# THREAT INTELLIGENCE
# --------------------------------------------------

elif page == "Threat Intelligence":

    st.subheader("Threat Intelligence Center")

    st.caption(
        "Investigate suspicious banking security activity"
    )

    selected_severity = st.multiselect(
        "Filter by severity",
        ["CRITICAL", "HIGH", "MODERATE", "LOW"],
        default=["CRITICAL", "HIGH"]
    )

    filtered = df[
        df["severity"].isin(selected_severity)
    ]

    st.write(f"Showing {len(filtered)} events")

    st.dataframe(
        filtered,
        use_container_width=True,
        hide_index=True
    )

    if not filtered.empty:

        st.subheader("Event Investigation")

        selected_index = st.selectbox(
            "Select an event",
            filtered.index,
            format_func=lambda i: (
                f"Event {filtered.loc[i, 'event_id']} — "
                f"{filtered.loc[i, 'severity']}"
                if "event_id" in filtered.columns
                else f"Event index {i}"
            )
        )

        event = filtered.loc[selected_index]

        st.json(event.to_dict())


# --------------------------------------------------
# INCIDENT MANAGEMENT
# --------------------------------------------------

elif page == "Incident Management":

    st.subheader("Incident Management Center")

    if not incidents:

        st.info(
            "No incident records are currently available."
        )

    else:

        incident_df = pd.DataFrame(incidents)

        st.dataframe(
            incident_df,
            use_container_width=True,
            hide_index=True
        )

        if "status" in incident_df.columns:

            st.subheader("Incident Status Distribution")

            counts = (
                incident_df["status"]
                .value_counts()
                .rename_axis("Status")
                .reset_index(name="Incidents")
            )

            fig = px.bar(
                counts,
                x="Status",
                y="Incidents",
                color="Status",
                template="plotly_dark"
            )

            fig.update_layout(
                paper_bgcolor="#0B1220",
                plot_bgcolor="#0B1220"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )


# --------------------------------------------------
# DATA INTELLIGENCE - DATABRICKS GOLD
# --------------------------------------------------

elif page == "Data Intelligence":

    st.subheader("Databricks Data Intelligence")

    st.caption(
        "Bronze → Silver → Gold | Delta Lake Analytics"
    )

    gold_df = get_databricks_gold()

    if gold_df.empty:

        st.warning(
            "Databricks Gold data not found. "
            "Run the Databricks pipeline and export its Gold CSV."
        )

    else:

        st.success(
            "Databricks Gold analytics loaded successfully."
        )

        col1, col2, col3 = st.columns(3)

        with col1:

            st.metric(
                "GOLD EVENTS",
                len(gold_df)
            )

        with col2:

            st.metric(
                "HIGH RISK",
                int(
                    (gold_df["severity"] == "HIGH").sum()
                )
            )

        with col3:

            st.metric(
                "CRITICAL",
                int(
                    (gold_df["severity"] == "CRITICAL").sum()
                )
            )

        st.divider()

        st.subheader(
            "Databricks Severity Distribution"
        )

        severity_counts = (
            gold_df["severity"]
            .value_counts()
            .rename_axis("Severity")
            .reset_index(name="Events")
        )

        fig = px.bar(
            severity_counts,
            x="Severity",
            y="Events",
            color="Severity",
            color_discrete_map={
                "CRITICAL": "#EF4444",
                "HIGH": "#F97316",
                "MODERATE": "#EAB308",
                "LOW": "#22C55E"
            },
            template="plotly_dark"
        )

        fig.update_layout(
            paper_bgcolor="#0B1220",
            plot_bgcolor="#0B1220",
            xaxis_title="Threat Severity",
            yaxis_title="Number of Events"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        st.subheader("Gold Threat Events")

        if "risk_score" in gold_df.columns:

            gold_display = gold_df.sort_values(
                "risk_score",
                ascending=False
            )

        else:

            gold_display = gold_df

        st.dataframe(
            gold_display,
            use_container_width=True,
            hide_index=True
        )

        st.download_button(
            "Download Databricks Gold CSV",
            data=gold_df.to_csv(
                index=False
            ).encode("utf-8"),
            file_name="bankshield_databricks_gold.csv",
            mime="text/csv"
        )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "BANKSHIELD X | AI-Assisted Banking Security Platform | "
    "For demonstration and research purposes"
)

"""
app.py — Streamlit SOC Dashboard
Real-time monitoring dashboard for IoT security events, anomalies, and blockchain audit trail.
"""

import sys
import os
import time
import json
import threading

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

try:
    import streamlit as st
    import plotly.graph_objects as go
    import plotly.express as px
    import pandas as pd
except ImportError:
    print("[ERROR] streamlit and plotly required: pip install streamlit plotly")
    sys.exit(1)

from dashboard.blockchain_explorer import BlockchainExplorer
from dashboard.alert_visualizer import threat_heatmap_data, severity_color

st.set_page_config(page_title="IoT Security SOC", layout="wide")
st.title("🛡️ IoT Security Operations Center")
st.markdown("**Blockchain-IoT Security Framework — UMBA Consulting Engineers**")

explorer = BlockchainExplorer()

if "events" not in st.session_state:
    st.session_state.events = []

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("On-Chain Events", explorer.get_total_events())
with col2:
    st.metric("Monitored Devices", 12)
with col3:
    st.metric("Active Alerts", len(st.session_state.events))
with col4:
    st.metric("System Status", "🟢 Online")

tab1, tab2, tab3 = st.tabs(["📡 Live Events", "⛓️ Blockchain Explorer", "📊 Analytics"])

with tab1:
    st.subheader("Recent Anomaly Alerts")
    if st.session_state.events:
        df = pd.DataFrame(st.session_state.events)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("Waiting for anomaly events from MQTT stream...")

with tab2:
    st.subheader("On-Chain Audit Trail")
    events = explorer.get_recent_events(limit=20)
    if events:
        df = pd.DataFrame(events)
        df["severity"] = df["severity"].apply(
            lambda s: f"🟢 {s}" if s == "LOW" else (f"🟠 {s}" if s == "MEDIUM" else f"🔴 {s}")
        )
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No on-chain events. Deploy contracts and run the system.")

with tab3:
    st.subheader("Alert Distribution")
    if st.session_state.events:
        data = threat_heatmap_data(st.session_state.events)
        sev_df = pd.DataFrame(
            list(data["severity_distribution"].items()),
            columns=["Severity", "Count"],
        )
        fig = px.bar(sev_df, x="Severity", y="Count", color="Severity", title="Alerts by Severity")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Analytics will appear once alerts are received.")

placeholder = st.empty()

def refresh():
    while True:
        time.sleep(5)
        st.rerun()

if not os.getenv("STREAMLIT_RUNNING"):
    os.environ["STREAMLIT_RUNNING"] = "1"
    threading.Thread(target=refresh, daemon=True).start()

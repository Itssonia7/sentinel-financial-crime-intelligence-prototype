"""
SENTINEL - Streamlit Application

Adaptive Financial Crime Intelligence Platform.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# 1. Application configuration
# --------------------------------------------------

APP_DIR = Path(__file__).resolve().parent

sys.path.insert(0, str(APP_DIR))

from api_client import (
    APIError,
    get_health,
    get_overview,
    get_alerts
)


st.set_page_config(

    page_title="SENTINEL | Financial Intelligence",

    page_icon="🛡️",

    layout="wide",

    initial_sidebar_state="expanded"

)


# --------------------------------------------------
# 2. Styling
# --------------------------------------------------

st.markdown("""

<style>

.stApp {
    background-color: #080d16;
    color: #e8edf5;
}

[data-testid="stSidebar"] {
    background-color: #0b121e;
    border-right: 1px solid #213348;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
}

h1, h2, h3 {
    color: #e8edf5;
}

.metric-card {
    background: #0e1826;
    border: 1px solid #213348;
    border-radius: 10px;
    padding: 18px;
}

.eyebrow {
    color: #59bfe8;
    font-size: 11px;
    letter-spacing: 2px;
    font-weight: 600;
}

.status-online {
    color: #36d399;
    font-weight: 600;
}

.status-offline {
    color: #ff7777;
    font-weight: 600;
}

div[data-testid="stMetric"] {
    background: #0e1826;
    border: 1px solid #213348;
    border-radius: 9px;
    padding: 17px;
}

div[data-testid="stMetricValue"] {
    color: #e8edf5;
}

</style>

""", unsafe_allow_html=True)


# --------------------------------------------------
# 3. Sidebar
# --------------------------------------------------

with st.sidebar:

    st.markdown("# 🛡️ SENTINEL")

    st.caption("FINANCIAL CRIME INTELLIGENCE")

    st.divider()

    st.markdown("### WORKSPACE")

    page = st.radio(

        "Navigation",

        [

            "Intelligence Dashboard",

            "Investigation Centre",

            "Drift Intelligence",

            "Case Management"

        ],

        label_visibility="collapsed"

    )

    st.divider()

    # Backend connectivity

    try:

        health = get_health()

        st.markdown(
            '<p class="status-online">● BACKEND ONLINE</p>',
            unsafe_allow_html=True
        )

        st.caption(
            f"API Version: {health['version']}"
        )

    except APIError:

        st.markdown(
            '<p class="status-offline">● BACKEND OFFLINE</p>',
            unsafe_allow_html=True
        )

    st.divider()

    st.caption("SENTINEL PROTOTYPE · v0.3.0")

    st.caption("WCE HACKATHON")


# --------------------------------------------------
# 4. Dashboard
# --------------------------------------------------

if page == "Intelligence Dashboard":

    st.markdown(
        '<p class="eyebrow">FINANCIAL CRIME INTELLIGENCE PLATFORM</p>',
        unsafe_allow_html=True
    )

    st.title("Intelligence Dashboard")

    st.caption(
        "Detect suspicious activity. Investigate connections. "
        "Understand evolving transaction behaviour."
    )

    st.divider()

    try:

        overview = get_overview()

        alerts_data = get_alerts(
            limit=50,
            offset=0
        )

        transactions = overview["transactions_evaluated"]

        flagged = overview["flagged_transactions"]

        alert_rate = (
            flagged / transactions * 100
            if transactions else 0
        )

        threshold = overview["selected_threshold"]


        # Metrics

        col1, col2, col3, col4 = st.columns(4)

        with col1:

            st.metric(
                "Transactions Evaluated",
                f"{transactions:,}"
            )

        with col2:

            st.metric(
                "Flagged Transactions",
                f"{flagged:,}"
            )

        with col3:

            st.metric(
                "Alert Rate",
                f"{alert_rate:.2f}%"
            )

        with col4:

            st.metric(
                "Detection Threshold",
                f"{threshold:.3f}"
            )


        st.divider()

        st.markdown("### Flagged Transactions")

        st.caption(
            "Model-generated alerts from the BankSim test period."
        )

        alerts = alerts_data.get("alerts", [])

        if alerts:

            df = pd.DataFrame(alerts)

            display_columns = [

                "transaction_id",

                "customer",

                "merchant",

                "amount",

                "step",

                "fraud_probability"

            ]

            df = df[display_columns].copy()

            df["fraud_probability"] = (
                df["fraud_probability"] * 100
            ).round(2)

            df = df.rename(

                columns={

                    "transaction_id": "Transaction ID",

                    "customer": "Customer",

                    "merchant": "Merchant",

                    "amount": "Amount",

                    "step": "Simulation Step",

                    "fraud_probability": "Risk Score (%)"

                }

            )

            st.dataframe(

                df,

                use_container_width=True,

                hide_index=True

            )

        else:

            st.info("No flagged transactions available.")


        st.caption(
            "Benchmark evaluation data. A model alert is not "
            "confirmation of financial crime."
        )


    except APIError as error:

        st.error(
            f"Unable to load dashboard data: {error}"
        )


# --------------------------------------------------
# 5. Other sections - implemented next
# --------------------------------------------------

elif page == "Investigation Centre":

    st.title("Investigation Centre")

    st.info(
        "The interactive investigation workspace "
        "will be implemented in the next milestone."
    )


elif page == "Drift Intelligence":

    st.title("Drift Intelligence")

    st.info(
        "The historical monitoring dashboard "
        "will be integrated in the next milestone."
    )


elif page == "Case Management":

    st.title("Case Management")

    st.info(
        "Investigator feedback and case history "
        "will be integrated in the next milestone."
    )
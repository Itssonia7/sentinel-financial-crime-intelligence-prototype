"""
SENTINEL - Investigation Centre

Provides:
1. Flagged transaction selection.
2. Transaction intelligence.
3. Customer history.
4. Merchant history.
5. Relationship graph.
6. Chronological transaction timeline.
7. Investigator feedback.
"""

import sys
from pathlib import Path

import pandas as pd
import streamlit as st


# --------------------------------------------------
# 1. Import project modules
# --------------------------------------------------

APP_DIR = Path(__file__).resolve().parents[1]

if str(APP_DIR) not in sys.path:
    sys.path.insert(0, str(APP_DIR))


from api_client import (
    APIError,
    get_alerts,
    get_investigation,
    submit_feedback
)

from components.relationship_graph import (
    render_relationship_graph
)


# --------------------------------------------------
# 2. Formatting helpers
# --------------------------------------------------

def format_amount(value):

    return f"{float(value):,.2f}"


def format_category(value):

    return str(value).replace(
        "es_", ""
    ).replace(
        "_", " "
    ).title()


def format_percentage(value):

    return f"{float(value) * 100:.2f}%"


# --------------------------------------------------
# 3. Load flagged transactions
# --------------------------------------------------

def load_alerts():

    try:

        result = get_alerts(
            limit=100,
            offset=0
        )

        return result.get("alerts", [])

    except APIError as error:

        st.error(
            f"Unable to retrieve flagged transactions: {error}"
        )

        return []


# --------------------------------------------------
# 4. Transaction details
# --------------------------------------------------

def render_transaction_details(transaction):

    st.markdown("### Transaction Intelligence")

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Transaction Amount",
            format_amount(transaction["amount"])
        )

        st.metric(
            "Customer",
            transaction["customer"]
        )

    with col2:

        st.metric(
            "Fraud Probability",
            format_percentage(
                transaction["fraud_probability"]
            )
        )

        st.metric(
            "Merchant",
            transaction["merchant"]
        )

    with col3:

        st.metric(
            "Simulation Step",
            transaction["step"]
        )

        st.metric(
            "Category",
            format_category(transaction["category"])
        )

    st.caption(
        f"Transaction ID: {transaction['transaction_id']} "
        f"| Model: {transaction['model_version']} "
        f"| Decision threshold: "
        f"{transaction['decision_threshold']:.4f}"
    )

    st.info(
        "This transaction was flagged by the ML model. "
        "The probability score is a model estimate, "
        "not confirmation of financial crime."
    )


# --------------------------------------------------
# 5. Customer history
# --------------------------------------------------

def render_customer_history(investigation):

    summary = investigation["relationship_summary"]

    timeline = investigation.get("timeline", [])

    customer_id = investigation["transaction"]["customer"]

    customer_events = [

        event for event in timeline

        if event["customer"] == customer_id

    ]

    st.markdown("### Customer Activity")

    st.metric(
        "Total Customer Transactions",
        summary["customer_related_transactions"]
    )

    st.caption(
        "The table below shows matching events from the "
        "API's limited investigation timeline."
    )

    if customer_events:

        df = pd.DataFrame(customer_events)

        display_columns = [

            "transaction_id",
            "step",
            "merchant",
            "amount",
            "category",
            "position"

        ]

        df = df[display_columns].copy()

        df["amount"] = df["amount"].map(format_amount)

        df["category"] = df["category"].map(format_category)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No customer activity found in the returned timeline."
        )


# --------------------------------------------------
# 6. Merchant history
# --------------------------------------------------

def render_merchant_history(investigation):

    summary = investigation["relationship_summary"]

    timeline = investigation.get("timeline", [])

    merchant_id = investigation["transaction"]["merchant"]

    merchant_events = [

        event for event in timeline

        if event["merchant"] == merchant_id

    ]

    st.markdown("### Merchant Activity")

    st.metric(
        "Total Merchant Transactions",
        summary["merchant_related_transactions"]
    )

    st.caption(
        "Other customer interactions with this merchant."
    )

    if merchant_events:

        df = pd.DataFrame(merchant_events)

        display_columns = [

            "transaction_id",
            "step",
            "customer",
            "amount",
            "category",
            "position"

        ]

        df = df[display_columns].copy()

        df["amount"] = df["amount"].map(format_amount)

        df["category"] = df["category"].map(format_category)

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No merchant activity found in the returned timeline."
        )


# --------------------------------------------------
# 7. Relationship graph
# --------------------------------------------------

def render_network(investigation):

    st.markdown("### Customer–Merchant Relationship Network")

    st.caption(
        "Explore the actual transaction connections "
        "between customers and merchants."
    )

    render_relationship_graph(

        graph=investigation["graph"],

        selected_transaction_id=(
            investigation["transaction"]["transaction_id"]
        )

    )


# --------------------------------------------------
# 8. Chronological timeline
# --------------------------------------------------

def render_timeline(investigation):

    st.markdown("### Transaction Timeline")

    events = investigation.get("timeline", [])

    if not events:

        st.info("No timeline records available.")

        return

    df = pd.DataFrame(events)

    df = df.sort_values(
        ["step", "transaction_id"]
    )

    df = df.rename(

        columns={

            "transaction_id": "Transaction ID",

            "step": "Simulation Step",

            "customer": "Customer",

            "merchant": "Merchant",

            "amount": "Amount",

            "category": "Category",

            "relationship": "Relationship",

            "position": "Position"

        }

    )

    df["Amount"] = df["Amount"].map(format_amount)

    df["Category"] = df["Category"].map(format_category)

    st.dataframe(

        df,

        use_container_width=True,

        hide_index=True

    )

    st.caption(
        f"{len(events)} events returned by the investigation API."
    )

    note = investigation.get("timeline_note")

    if note:

        st.warning(note)


# --------------------------------------------------
# 9. Investigator feedback
# --------------------------------------------------

def render_feedback(transaction):

    st.markdown("### Investigator Assessment")

    st.caption(
        "Record an outcome based on the evidence examined."
    )

    with st.form(

        key=f"feedback_{transaction['transaction_id']}",

        clear_on_submit=True

    ):

        outcome_labels = {

            "suspicious": "Suspicious",

            "likely_legitimate": "Likely legitimate",

            "needs_review": "Needs further review"

        }

        selected_outcome = st.selectbox(

            "Investigation Outcome",

            options=list(outcome_labels.keys()),

            format_func=lambda value: (
                outcome_labels[value]
            ),

            index=2

        )

        reviewer = st.text_input(

            "Reviewer Identifier",

            value="Demo Investigator",

            max_chars=100

        )

        notes = st.text_area(

            "Investigation Notes",

            placeholder=(
                "Document the evidence examined "
                "and your reasoning..."
            ),

            max_chars=2000,

            height=130

        )

        submitted = st.form_submit_button(

            "Submit Investigation Outcome",

            use_container_width=True

        )

        if submitted:

            if not reviewer.strip():

                st.error(
                    "Please enter a reviewer identifier."
                )

            else:

                payload = {

                    "outcome": selected_outcome,

                    "notes": notes,

                    "reviewer": reviewer.strip()

                }

                try:

                    with st.spinner(
                        "Saving investigator feedback..."
                    ):

                        result = submit_feedback(

                            transaction["transaction_id"],

                            payload

                        )

                    st.success(
                        "Investigator feedback saved successfully!"
                    )

                    st.info(
                        f"Case ID: {result['case_id']}"
                    )

                    st.caption(
                        "Your decision has been stored in SQLite. "
                        "Previous reviews are preserved."
                    )

                except APIError as error:

                    st.error(
                        f"Unable to save feedback: {error}"
                    )

    st.warning(
        "Investigator assessments are separate from "
        "the original BankSim benchmark labels. "
        "Submitting feedback does not automatically "
        "retrain the ML model."
    )


# --------------------------------------------------
# 10. Main investigation page
# --------------------------------------------------

def render():

    st.markdown(
        '<p class="eyebrow">FINANCIAL CRIME INVESTIGATION</p>',
        unsafe_allow_html=True
    )

    st.title("Investigation Centre")

    st.caption(
        "Examine flagged transactions, reconstruct activity "
        "and investigate customer–merchant relationships."
    )

    st.divider()


    # ----------------------------------------------
    # Retrieve alerts
    # ----------------------------------------------

    alerts = load_alerts()

    if not alerts:

        st.warning(
            "No flagged transactions available."
        )

        return


    # ----------------------------------------------
    # Transaction selection
    # ----------------------------------------------

    st.markdown("### Select a Transaction")

    transaction_ids = [

        alert["transaction_id"]

        for alert in alerts

    ]

    selected_id = st.selectbox(

        "Flagged Transaction",

        options=transaction_ids,

        format_func=lambda transaction_id: next(

            (

                f"{transaction_id} | "
                f"Customer: {alert['customer']} | "
                f"Amount: {format_amount(alert['amount'])} | "
                f"Risk: {format_percentage(alert['fraud_probability'])}"

                for alert in alerts

                if alert["transaction_id"] == transaction_id

            ),

            transaction_id

        )

    )


    # ----------------------------------------------
    # Retrieve investigation
    # ----------------------------------------------

    try:

        with st.spinner(
            "Retrieving investigation intelligence..."
        ):

            investigation = get_investigation(
                selected_id
            )

    except APIError as error:

        st.error(
            f"Investigation retrieval failed: {error}"
        )

        return


    transaction = investigation["transaction"]


    st.divider()


    # ----------------------------------------------
    # Transaction intelligence
    # ----------------------------------------------

    render_transaction_details(
        transaction
    )


    st.divider()


    # ----------------------------------------------
    # Relationship summary
    # ----------------------------------------------

    st.markdown("### Relationship Summary")

    summary = investigation["relationship_summary"]

    col1, col2, col3 = st.columns(3)

    with col1:

        st.metric(
            "Customer History",
            f"{summary['customer_related_transactions']:,}"
        )

    with col2:

        st.metric(
            "Merchant History",
            f"{summary['merchant_related_transactions']:,}"
        )

    with col3:

        st.metric(
            "Returned Timeline Events",
            f"{len(investigation['timeline']):,}"
        )


    st.divider()


    # ----------------------------------------------
    # Customer and merchant activity
    # ----------------------------------------------

    customer_tab, merchant_tab = st.tabs(

        [
            "Customer Activity",
            "Merchant Activity"
        ]

    )

    with customer_tab:

        render_customer_history(
            investigation
        )

    with merchant_tab:

        render_merchant_history(
            investigation
        )


    st.divider()


    # ----------------------------------------------
    # Relationship graph
    # ----------------------------------------------

    render_network(
        investigation
    )


    st.divider()


    # ----------------------------------------------
    # Timeline
    # ----------------------------------------------

    render_timeline(
        investigation
    )


    st.divider()


    # ----------------------------------------------
    # Feedback
    # ----------------------------------------------

    render_feedback(
        transaction
    )


    st.divider()


    # ----------------------------------------------
    # Final disclaimer
    # ----------------------------------------------

    st.caption(

        "SENTINEL INVESTIGATION NOTICE: This is a "
        "retrospective investigation using synthetic "
        "BankSim benchmark records. Future events may be "
        "included for analysis. A model-generated alert "
        "or relationship is not proof of financial crime."

    )
"""
SENTINEL - Case Management Workspace

Displays investigator-created cases, current decisions,
transaction information and complete feedback history.
"""

import pandas as pd
import streamlit as st

from api_client import APIError, get_cases, get_case


# ---------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------

OUTCOME_LABELS = {
    "suspicious": "Suspicious",
    "likely_legitimate": "Likely Legitimate",
    "needs_review": "Needs Further Review"
}


def format_outcome(outcome):
    return OUTCOME_LABELS.get(
        outcome,
        str(outcome).replace("_", " ").title()
    )


def format_timestamp(value):
    if not value:
        return "—"

    timestamp = pd.to_datetime(
        value,
        utc=True,
        errors="coerce"
    )

    if pd.isna(timestamp):
        return str(value)

    return timestamp.strftime("%d %b %Y, %H:%M UTC")


def format_amount(value):
    try:
        return f"{float(value):,.2f}"
    except (TypeError, ValueError):
        return "—"


# ---------------------------------------------------------
# Case table
# ---------------------------------------------------------

def build_case_table(cases):

    rows = []

    for case in cases:

        transaction = case.get("transaction", {})

        rows.append({
            "Case ID": f"CASE-{case['case_id']:04d}",
            "Transaction ID": case["transaction_id"],
            "Outcome": format_outcome(
                case["current_outcome"]
            ),
            "Amount": format_amount(
                transaction.get("amount")
            ),
            "Customer": transaction.get("customer", "—"),
            "Merchant": transaction.get("merchant", "—"),
            "Reviews": case.get("review_count", 0),
            "Last Updated": format_timestamp(
                case.get("updated_at")
            )
        })

    return pd.DataFrame(rows)


# ---------------------------------------------------------
# Individual case details
# ---------------------------------------------------------

def render_case_details(case_id):

    try:
        case = get_case(case_id)

    except APIError as error:
        st.error(f"Unable to retrieve case: {error}")
        return

    transaction = case.get("transaction", {})
    history = case.get("feedback_history", [])

    st.divider()

    st.markdown("## Case Details")

    st.markdown(
        f"### CASE-{case['case_id']:04d}"
    )

    # -----------------------------------------------------
    # Current case status
    # -----------------------------------------------------

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Current Outcome",
            format_outcome(case["current_outcome"])
        )

    with col2:
        st.metric(
            "Transaction Amount",
            format_amount(transaction.get("amount"))
        )

    with col3:
        st.metric(
            "Review History",
            len(history)
        )

    # -----------------------------------------------------
    # Transaction information
    # -----------------------------------------------------

    st.markdown("### Transaction Information")

    left, right = st.columns(2)

    with left:

        st.markdown(
            f"**Transaction ID:** "
            f"{case['transaction_id']}"
        )

        st.markdown(
            f"**Customer:** "
            f"{transaction.get('customer', '—')}"
        )

        st.markdown(
            f"**Merchant:** "
            f"{transaction.get('merchant', '—')}"
        )

        st.markdown(
            f"**Category:** "
            f"{transaction.get('category', '—')}"
        )

    with right:

        st.markdown(
            f"**Amount:** "
            f"{format_amount(transaction.get('amount'))}"
        )

        st.markdown(
            f"**Simulation Step:** "
            f"{transaction.get('step', '—')}"
        )

        probability = transaction.get("fraud_probability")

        if probability is not None:
            st.markdown(
                f"**Model Risk Score:** "
                f"{float(probability) * 100:.2f}%"
            )

        st.markdown(
            f"**Model Version:** "
            f"{transaction.get('model_version', '—')}"
        )

    # -----------------------------------------------------
    # Current investigator notes
    # -----------------------------------------------------

    st.markdown("### Latest Investigator Notes")

    notes = case.get("current_notes", "")

    if notes.strip():
        st.info(notes)
    else:
        st.caption("No investigator notes recorded.")

    # -----------------------------------------------------
    # Case timestamps
    # -----------------------------------------------------

    st.markdown("### Case Timeline")

    created_col, updated_col = st.columns(2)

    with created_col:
        st.caption("CASE CREATED")
        st.write(
            format_timestamp(case.get("created_at"))
        )

    with updated_col:
        st.caption("LAST UPDATED")
        st.write(
            format_timestamp(case.get("updated_at"))
        )

    # -----------------------------------------------------
    # Feedback history
    # -----------------------------------------------------

    st.divider()

    st.markdown("### Investigator Review History")

    st.caption(
        "Every review is retained. Previous decisions "
        "are not overwritten."
    )

    if not history:

        st.info("No review history is available.")

    else:

        history_rows = []

        for index, review in enumerate(history, start=1):

            history_rows.append({
                "Review": index,
                "Outcome": format_outcome(
                    review.get("outcome", "")
                ),
                "Reviewer": (
                    review.get("reviewer") or "Not specified"
                ),
                "Notes": review.get("notes") or "—",
                "Reviewed At": format_timestamp(
                    review.get("reviewed_at")
                )
            })

        history_df = pd.DataFrame(history_rows)

        st.dataframe(
            history_df,
            use_container_width=True,
            hide_index=True
        )

    st.caption(
        "Investigator assessments are human review decisions "
        "and remain separate from the original BankSim labels."
    )


# ---------------------------------------------------------
# Main Case Management page
# ---------------------------------------------------------

def render_cases():

    # -----------------------------------------------------
    # Header
    # -----------------------------------------------------

    st.markdown(
        """
        <div style="margin-bottom: 8px;">
            <div style="
                color: #60A5FA;
                font-size: 11px;
                letter-spacing: 2px;
                font-weight: 600;
            ">
                INVESTIGATION OPERATIONS
            </div>
            <h1 style="margin: 5px 0 4px 0;">
                Case Management
            </h1>
            <p style="color: #94A3B8; margin-top: 0;">
                Review investigator decisions, track cases
                and access historical feedback.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("↻ Refresh cases"):
        st.rerun()

    # -----------------------------------------------------
    # Fetch cases
    # -----------------------------------------------------

    try:

        response = get_cases(
            limit=100,
            offset=0
        )

    except APIError as error:

        st.error(
            f"Unable to load investigation cases: {error}"
        )

        st.info(
            "Check whether the SENTINEL backend is running."
        )

        return

    cases = response.get("cases", [])
    total_cases = response.get("total", 0)

    # -----------------------------------------------------
    # Empty state
    # -----------------------------------------------------

    if not cases:

        st.metric("Total Investigation Cases", total_cases)

        st.info(
            "No investigation cases have been created yet. "
            "Submit investigator feedback from the "
            "Investigation Centre to create the first case."
        )

        return

    # -----------------------------------------------------
    # Overview metrics
    # -----------------------------------------------------

    suspicious = sum(
        1 for case in cases
        if case["current_outcome"] == "suspicious"
    )

    legitimate = sum(
        1 for case in cases
        if case["current_outcome"] == "likely_legitimate"
    )

    needs_review = sum(
        1 for case in cases
        if case["current_outcome"] == "needs_review"
    )

    total_reviews = sum(
        case.get("review_count", 0)
        for case in cases
    )

    st.markdown("### Investigation Overview")

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Total Cases",
            f"{total_cases:,}"
        )

    with col2:
        st.metric(
            "Suspicious",
            f"{suspicious:,}"
        )

    with col3:
        st.metric(
            "Likely Legitimate",
            f"{legitimate:,}"
        )

    with col4:
        st.metric(
            "Needs Review",
            f"{needs_review:,}"
        )

    st.caption(
        f"{total_reviews:,} review entries across "
        f"the {len(cases)} cases currently retrieved."
    )

    st.divider()

    # -----------------------------------------------------
    # Filters
    # -----------------------------------------------------

    st.markdown("### Investigation Register")

    filter_col, search_col = st.columns([1, 2])

    with filter_col:

        outcome_filter = st.selectbox(
            "Filter by outcome",
            [
                "All Outcomes",
                "Suspicious",
                "Likely Legitimate",
                "Needs Further Review"
            ]
        )

    with search_col:

        search_query = st.text_input(
            "Search cases",
            placeholder="Transaction ID, customer or merchant..."
        )

    filtered_cases = cases.copy()

    if outcome_filter != "All Outcomes":

        filtered_cases = [
            case for case in filtered_cases
            if format_outcome(case["current_outcome"])
            == outcome_filter
        ]

    if search_query.strip():

        query = search_query.strip().lower()

        filtered_cases = [
            case for case in filtered_cases
            if (
                query in str(case.get("case_id", "")).lower()
                or query in str(case.get("transaction_id", "")).lower()
                or query in str(
                    case.get("transaction", {}).get("customer", "")
                ).lower()
                or query in str(
                    case.get("transaction", {}).get("merchant", "")
                ).lower()
            )
        ]

    # -----------------------------------------------------
    # Display case register
    # -----------------------------------------------------

    if not filtered_cases:

        st.warning(
            "No cases match the selected filters."
        )

        return

    st.caption(
        f"Showing {len(filtered_cases)} of "
        f"{total_cases} total cases."
    )

    case_table = build_case_table(filtered_cases)

    st.dataframe(
        case_table,
        use_container_width=True,
        hide_index=True
    )

    # -----------------------------------------------------
    # Select an individual case
    # -----------------------------------------------------

    st.divider()

    st.markdown("### Open Investigation Case")

    case_ids = [
        case["case_id"]
        for case in filtered_cases
    ]

    selected_case_id = st.selectbox(
        "Select a case to inspect",
        options=case_ids,
        format_func=lambda case_id: next(
            (
                f"CASE-{case_id:04d} · "
                f"{case['transaction_id']} · "
                f"{format_outcome(case['current_outcome'])}"
                for case in filtered_cases
                if case["case_id"] == case_id
            ),
            f"CASE-{case_id:04d}"
        )
    )

    if st.button(
        "Open Case Details",
        type="primary",
        use_container_width=False
    ):

        st.session_state["selected_sentinel_case"] = (
            selected_case_id
        )

    # -----------------------------------------------------
    # Render selected case
    # -----------------------------------------------------

    selected = st.session_state.get(
        "selected_sentinel_case"
    )

    if selected in case_ids:

        render_case_details(selected)

    # -----------------------------------------------------
    # Footer note
    # -----------------------------------------------------

    st.divider()

    st.caption(
        "SENTINEL CASE MANAGEMENT · "
        "Investigator decisions and review history"
    )

"""SENTINEL - Intelligence Dashboard using live backend analytics."""

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from api_client import APIError, get_overview, get_alerts


def render():

    # Header
    st.markdown("""
    <div style="
        background:linear-gradient(110deg,#103454,#29234B);
        border:1px solid #315276;
        border-radius:14px;
        padding:25px;
        margin-bottom:20px;">
        <div style="color:#55C9F4;font-size:10px;
        letter-spacing:2px;font-weight:700;">
            FINANCIAL CRIME INTELLIGENCE PLATFORM
        </div>
        <h1 style="margin:8px 0;color:#F1F7FF;">
            Intelligence Dashboard
        </h1>
        <p style="color:#B5C9DD;margin:0;">
            Detect suspicious activity. Investigate connections.
            Understand evolving transaction behaviour.
        </p>
    </div>
    """, unsafe_allow_html=True)

    if st.button("↻ Refresh intelligence"):
        st.rerun()

    # Fetch actual data
    try:
        overview = get_overview()
        alert_data = get_alerts(limit=50, offset=0)
    except APIError as error:
        st.error(f"Backend request failed: {error}")
        return

    try:
        total = overview["transactions_evaluated"]
        flagged = overview["flagged_transactions"]
        threshold = overview["selected_threshold"]
        trend = overview["transaction_volume_trend"]
        distribution = overview["alert_distribution"]
        period = overview["evaluation_period"]
    except (KeyError, TypeError) as error:
        st.error(f"Unexpected overview response: {error}")
        return

    alert_rate = flagged / total * 100 if total else 0

    # Dataset information
    left, right = st.columns(2)
    with left:
        st.caption(f"DATASET · {overview['dataset'].upper()}")
    with right:
        st.caption(
            f"EVALUATION PERIOD · STEPS "
            f"{period['start_step']}–{period['end_step']}"
        )

    # KPI cards
    st.markdown("### Intelligence Overview")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Transactions Evaluated", f"{total:,}")
    c2.metric("Flagged Transactions", f"{flagged:,}")
    c3.metric("Alert Rate", f"{alert_rate:.2f}%")
    c4.metric("Detection Threshold", f"{threshold:.3f}")

    st.caption(
        "Metrics are calculated from the held-out BankSim "
        "evaluation predictions."
    )

    st.divider()

    # Transaction volume chart
    st.markdown("### Transaction Intelligence")

    chart_left, chart_right = st.columns([1.6, 1])

    df = pd.DataFrame(trend)

    with chart_left:
        st.markdown("#### Transaction Volume Trend")
        st.caption(
            "Actual transaction volume and model-generated "
            "alerts across simulation steps."
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=df["step"],
            y=df["transactions"],
            mode="lines",
            name="Transactions",
            line=dict(color="#38BDF8", width=3, shape="spline"),
            fill="tozeroy",
            fillcolor="rgba(56,189,248,0.10)",
            hovertemplate="Step %{x}<br>Transactions: %{y:,}<extra></extra>"
        ))

        fig.add_trace(go.Scatter(
            x=df["step"],
            y=df["flagged_transactions"],
            mode="lines",
            name="Flagged",
            line=dict(color="#A78BFA", width=2.5),
            yaxis="y2",
            hovertemplate="Step %{x}<br>Flagged: %{y:,}<extra></extra>"
        ))

        fig.update_layout(
            height=370,
            paper_bgcolor="#08111F",
            plot_bgcolor="#08111F",
            font=dict(color="#CBD5E1"),
            margin=dict(l=15, r=15, t=25, b=35),
            hovermode="x unified",
            legend=dict(orientation="h", y=1.12),
            xaxis=dict(
                title="Simulation Step",
                gridcolor="rgba(148,163,184,0.10)"
            ),
            yaxis=dict(
                title="Transactions",
                gridcolor="rgba(148,163,184,0.10)"
            ),
            yaxis2=dict(
                title="Flagged Transactions",
                overlaying="y",
                side="right",
                showgrid=False,
                range=[
                    0,
                    max(
                        250,
                        ((int(df["flagged_transactions"].max()) // 50) + 1) * 50
                    )
                ],
                dtick=50,
                tickformat=",d"
            )
        )

        st.plotly_chart(fig, use_container_width=True)

    # Alert distribution
    with chart_right:
        st.markdown("#### Alert Distribution")
        st.caption("Model-generated flagged vs. unflagged transactions.")

        fig = go.Figure(go.Pie(
            labels=["Not Flagged", "Flagged"],
            values=[
                distribution["not_flagged"],
                distribution["flagged"]
            ],
            hole=0.72,
            sort=False,
            marker=dict(
                colors=["#24415F", "#A78BFA"],
                line=dict(color="#08111F", width=4)
            ),
            textinfo="none",
            hovertemplate=(
                "%{label}<br>%{value:,} transactions"
                "<br>%{percent}<extra></extra>"
            )
        ))

        fig.update_layout(
            height=370,
            paper_bgcolor="#08111F",
            plot_bgcolor="#08111F",
            font=dict(color="#CBD5E1"),
            margin=dict(l=5, r=5, t=20, b=20),
            showlegend=True,
            legend=dict(orientation="h", y=-0.05),
            annotations=[dict(
                text=f"<b>{total:,}</b><br><sup>Evaluated</sup>",
                x=0.5, y=0.5,
                showarrow=False,
                font=dict(size=21, color="#F0F7FF")
            )]
        )

        st.plotly_chart(fig, use_container_width=True)

    st.divider()

    # Model information
    st.markdown("### Detection Intelligence")

    info_left, info_right = st.columns(2)

    with info_left:
        st.caption("MODEL VERSION")
        st.code(overview["model_version"], language=None)

    with info_right:
        st.info(
            "The detection threshold was selected using validation "
            "data before evaluation on the held-out test period."
        )

    st.divider()

    # Detection centre
    st.markdown("### Detection Centre")

    st.caption(
        "Model-generated alerts requiring investigator attention. "
        "An alert is not confirmation of financial crime."
    )

    alerts = alert_data.get("alerts", [])

    if alerts:
        table = pd.DataFrame(alerts)

        columns = [
            "transaction_id",
            "customer",
            "merchant",
            "amount",
            "step",
            "fraud_probability"
        ]

        table = table[columns].copy()
        table["amount"] = table["amount"].round(2)
        table["fraud_probability"] = (
            table["fraud_probability"] * 100
        ).round(2)

        table = table.rename(columns={
            "transaction_id": "Transaction ID",
            "customer": "Customer",
            "merchant": "Merchant",
            "amount": "Amount",
            "step": "Simulation Step",
            "fraud_probability": "Risk Score (%)"
        })

        st.caption(
            f"Showing {len(table)} of {alert_data['total']:,} alerts."
        )

        st.dataframe(
            table,
            use_container_width=True,
            hide_index=True,
            height=430
        )
    else:
        st.success("No flagged transactions available.")

    st.caption(
        "SENTINEL · ADAPTIVE FINANCIAL CRIME INTELLIGENCE"
    )

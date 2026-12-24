"""
SENTINEL - Drift Intelligence

Displays retrospective comparisons between two transaction windows.
All metrics are retrieved from the FastAPI monitoring endpoint.
"""

import streamlit as st
import plotly.graph_objects as go

from api_client import APIError, get_monitoring


# ---------------------------------------------------------
# Formatting helpers
# ---------------------------------------------------------

def format_percentage(value):
    return f"{value * 100:.2f}%"


def format_number(value):
    return f"{value:,.2f}"


def format_change(value, suffix="%"):
    if value is None:
        return "—"

    sign = "+" if value > 0 else ""
    return f"{sign}{value:.2f}{suffix}"


def format_step_range(window):
    step_range = window["step_range"]
    return f"Steps {step_range['start']}–{step_range['end']}"


# ---------------------------------------------------------
# Plotly chart configuration
# ---------------------------------------------------------

BLUE = "#3B82F6"
PURPLE = "#A78BFA"
TEAL = "#2DD4BF"
AMBER = "#FBBF24"

CHART_LAYOUT = {
    "paper_bgcolor": "rgba(0,0,0,0)",
    "plot_bgcolor": "rgba(0,0,0,0)",
    "font": {
        "color": "#CBD5E1",
        "family": "Arial"
    },
    "margin": {
        "l": 35,
        "r": 20,
        "t": 35,
        "b": 35
    },
    "legend": {
        "orientation": "h",
        "y": 1.12
    },
    "xaxis": {
        "gridcolor": "rgba(148,163,184,0.12)",
        "zerolinecolor": "rgba(148,163,184,0.12)"
    },
    "yaxis": {
        "gridcolor": "rgba(148,163,184,0.12)",
        "zerolinecolor": "rgba(148,163,184,0.12)"
    }
}


# ---------------------------------------------------------
# Comparison charts
# ---------------------------------------------------------

def render_amount_chart(earlier, later):
    earlier_stats = earlier["transaction_statistics"]
    later_stats = later["transaction_statistics"]

    metrics = ["Average", "Median", "P90"]

    earlier_values = [
        earlier_stats["average_amount"],
        earlier_stats["median_amount"],
        earlier_stats["p90_amount"]
    ]

    later_values = [
        later_stats["average_amount"],
        later_stats["median_amount"],
        later_stats["p90_amount"]
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Earlier",
        x=metrics,
        y=earlier_values,
        marker_color=BLUE
    ))

    fig.add_trace(go.Bar(
        name="Later",
        x=metrics,
        y=later_values,
        marker_color=PURPLE
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title="Transaction Amount Comparison",
        yaxis_title="Amount",
        barmode="group",
        height=340
    )

    st.plotly_chart(fig, use_container_width=True)


def render_detection_chart(earlier, later):
    categories = ["Alert Rate", "Fraud Prevalence"]

    earlier_values = [
        earlier["detection_statistics"]["alert_rate"] * 100,
        earlier["detection_statistics"]["fraud_prevalence"] * 100
    ]

    later_values = [
        later["detection_statistics"]["alert_rate"] * 100,
        later["detection_statistics"]["fraud_prevalence"] * 100
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Earlier",
        x=categories,
        y=earlier_values,
        marker_color=BLUE
    ))

    fig.add_trace(go.Bar(
        name="Later",
        x=categories,
        y=later_values,
        marker_color=PURPLE
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title="Detection and Fraud Rates",
        yaxis_title="Percentage (%)",
        barmode="group",
        height=340
    )

    st.plotly_chart(fig, use_container_width=True)


def render_performance_chart(earlier, later):
    earlier_stats = earlier["model_performance"]
    later_stats = later["model_performance"]

    metrics = ["Precision", "Recall", "F1 Score"]

    earlier_values = [
        earlier_stats["precision"] * 100,
        earlier_stats["recall"] * 100,
        earlier_stats["f1_score"] * 100
    ]

    later_values = [
        later_stats["precision"] * 100,
        later_stats["recall"] * 100,
        later_stats["f1_score"] * 100
    ]

    fig = go.Figure()

    fig.add_trace(go.Bar(
        name="Earlier",
        x=metrics,
        y=earlier_values,
        marker_color=BLUE
    ))

    fig.add_trace(go.Bar(
        name="Later",
        x=metrics,
        y=later_values,
        marker_color=PURPLE
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title="Model Performance Comparison",
        yaxis_title="Score (%)",
        barmode="group",
        height=340,
        yaxis_range=[0, 105]
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------
# Confusion matrices
# ---------------------------------------------------------

def render_confusion_matrix(title, matrix):
    tn = matrix["true_negatives"]
    fp = matrix["false_positives"]
    fn = matrix["false_negatives"]
    tp = matrix["true_positives"]

    fig = go.Figure(data=go.Heatmap(
        z=[
            [tn, fp],
            [fn, tp]
        ],
        x=["Not Flagged", "Flagged"],
        y=["Legitimate", "Fraud"],
        colorscale=[
            [0, "#14263B"],
            [0.5, "#2563EB"],
            [1, "#2DD4BF"]
        ],
        showscale=False,
        text=[
            [f"{tn:,}", f"{fp:,}"],
            [f"{fn:,}", f"{tp:,}"]
        ],
        texttemplate="%{text}",
        textfont={"size": 17, "color": "white"},
        hovertemplate=(
            "Actual: %{y}<br>"
            "Predicted: %{x}<br>"
            "Transactions: %{z:,}"
            "<extra></extra>"
        )
    ))

    fig.update_layout(
        **CHART_LAYOUT,
        title=title,
        height=300,
        xaxis_title="Predicted Class",
        yaxis_title="Actual Class",
        yaxis_autorange="reversed"
    )

    st.plotly_chart(fig, use_container_width=True)


# ---------------------------------------------------------
# Main page
# ---------------------------------------------------------

def render_monitoring():

    st.markdown(
        """
        <div style="margin-bottom: 8px;">
            <div style="
                color: #60A5FA;
                font-size: 11px;
                letter-spacing: 2px;
                font-weight: 600;
            ">
                MONITORING & ANALYTICS
            </div>
            <h1 style="margin: 5px 0 4px 0;">
                Drift Intelligence
            </h1>
            <p style="color: #94A3B8; margin-top: 0;">
                Compare transaction behaviour and model performance
                across historical time windows.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("↻ Refresh comparison"):
        st.rerun()

    # Fetch real monitoring data from FastAPI.
    try:
        data = get_monitoring()
    except APIError as error:
        st.error(f"Unable to load monitoring data: {error}")
        st.info(
            "Check whether the SENTINEL backend is running "
            "on port 8080."
        )
        return

    try:
        earlier = data["windows"]["earlier"]
        later = data["windows"]["later"]
        comparison = data["comparison"]

        # -------------------------------------------------
        # Dataset and monitoring information
        # -------------------------------------------------

        info_col1, info_col2 = st.columns(2)

        with info_col1:
            st.caption(
                f"DATASET · {data['dataset'].upper()}"
            )

        with info_col2:
            st.caption(
                f"MONITORING · {data['monitoring_type']}"
            )

        # -------------------------------------------------
        # Time window comparison
        # -------------------------------------------------

        st.markdown("### Historical comparison")

        left, middle, right = st.columns([1, 0.15, 1])

        with left:
            st.markdown("**EARLIER WINDOW**")
            st.subheader(format_step_range(earlier))
            st.metric(
                "Transactions",
                f"{earlier['transactions']:,}"
            )
            st.caption(
                f"{earlier['unique_steps']} unique steps"
            )

        with middle:
            st.markdown(
                "<div style='text-align:center; "
                "padding-top:55px; color:#60A5FA; "
                "font-size:22px;'>→</div>",
                unsafe_allow_html=True
            )

        with right:
            st.markdown("**LATER WINDOW**")
            st.subheader(format_step_range(later))
            st.metric(
                "Transactions",
                f"{later['transactions']:,}"
            )
            st.caption(
                f"{later['unique_steps']} unique steps"
            )

        st.divider()

        # -------------------------------------------------
        # Key metrics
        # -------------------------------------------------

        st.markdown("### Key changes")

        metric_columns = st.columns(4)

        average_change = comparison["average_amount"]["change_pct"]
        alert_change = comparison["alert_rate"][
            "change_percentage_points"
        ]
        volume_change = comparison["transaction_volume"][
            "average_transactions_per_step_change_pct"
        ]
        recall_change = comparison["recall"][
            "change_percentage_points"
        ]

        with metric_columns[0]:
            st.metric(
                "Avg. transactions / step",
                format_number(later["transactions_per_step"]),
                delta=format_change(volume_change)
            )

        with metric_columns[1]:
            st.metric(
                "Average amount",
                format_number(
                    later["transaction_statistics"]["average_amount"]
                ),
                delta=format_change(average_change)
            )

        with metric_columns[2]:
            st.metric(
                "Alert rate",
                format_percentage(
                    later["detection_statistics"]["alert_rate"]
                ),
                delta=format_change(alert_change, " pp")
            )

        with metric_columns[3]:
            st.metric(
                "Recall",
                format_percentage(
                    later["model_performance"]["recall"]
                ),
                delta=format_change(recall_change, " pp")
            )

        st.caption(
            "Deltas compare the later window with the earlier window. "
            "Percentage-point changes are used for rates."
        )

        st.divider()

        # -------------------------------------------------
        # Transaction behaviour
        # -------------------------------------------------

        st.markdown("### Transaction behaviour")

        chart_left, chart_right = st.columns(2)

        with chart_left:
            render_amount_chart(earlier, later)

        with chart_right:
            render_detection_chart(earlier, later)

        # -------------------------------------------------
        # Detailed model performance
        # -------------------------------------------------

        st.divider()
        st.markdown("### Model performance")

        render_performance_chart(earlier, later)

        # -------------------------------------------------
        # Confusion matrices
        # -------------------------------------------------

        st.markdown("### Confusion matrices")

        matrix_left, matrix_right = st.columns(2)

        with matrix_left:
            render_confusion_matrix(
                "Earlier Window",
                earlier["confusion_matrix"]
            )

        with matrix_right:
            render_confusion_matrix(
                "Later Window",
                later["confusion_matrix"]
            )

        st.caption(
            "Rows represent actual benchmark classes; "
            "columns represent model-predicted classes."
        )

        # -------------------------------------------------
        # Interpretation
        # -------------------------------------------------

        st.divider()
        st.markdown("### Intelligence assessment")

        interpretation_col, limitations_col = st.columns(2)

        with interpretation_col:
            st.markdown("#### Observed changes")

            for item in data.get("interpretation", []):
                st.markdown(f"- {item}")

        with limitations_col:
            st.markdown("#### Important limitations")

            for item in data.get("limitations", []):
                st.markdown(f"- {item}")

        # -------------------------------------------------
        # Important disclaimer
        # -------------------------------------------------

        st.warning(
            """
            **Monitoring disclaimer**

            SENTINEL currently performs a retrospective comparison
            between two historical windows using the BankSim benchmark.

            Observed changes do not independently establish concept
            drift, fraud, or model deterioration. The benchmark uses
            synthetic data and retrospective fraud labels.

            These results should support human investigation, not
            automatically trigger model replacement or retraining.
            """
        )

        st.caption(
            f"Label source: {data.get('label_source', 'Not specified')}"
        )

    except (KeyError, TypeError, ValueError) as error:
        st.error(
            f"The monitoring API returned an unexpected response: {error}"
        )
        st.info(
            "The page expects the response structure returned by "
            "/api/monitoring/summary."
        )

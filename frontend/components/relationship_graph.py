"""
SENTINEL - Relationship Graph Component

Visualises actual customer-merchant relationships
returned by the FastAPI investigation service.
"""

import numpy as np
import plotly.graph_objects as go
import streamlit as st


def render_relationship_graph(
    graph,
    selected_transaction_id=None
):
    """
    Render a customer-merchant relationship network.

    Parameters:
        graph:
            Graph dictionary returned by the
            investigation API.

        selected_transaction_id:
            Transaction currently being investigated.
    """

    raw_nodes = graph.get("nodes", [])
    raw_edges = graph.get("edges", [])

    if not raw_nodes:
        st.info("No relationship nodes available.")
        return

    # --------------------------------------------------
    # 1. Extract graph nodes
    # --------------------------------------------------

    nodes = {}

    for element in raw_nodes:

        data = element.get("data", element)

        node_id = data.get("id")

        if node_id:
            nodes[node_id] = data

    customers = sorted(
        [
            node_id
            for node_id, data in nodes.items()
            if data.get("type") == "customer"
        ]
    )

    merchants = sorted(
        [
            node_id
            for node_id, data in nodes.items()
            if data.get("type") == "merchant"
        ]
    )

    # --------------------------------------------------
    # 2. Assign node positions
    # --------------------------------------------------

    positions = {}

    def assign_positions(node_ids, x_position):

        count = len(node_ids)

        if count == 0:
            return

        if count == 1:
            y_positions = [0.5]

        else:
            y_positions = np.linspace(
                0.95,
                0.05,
                count
            )

        for node_id, y_position in zip(
            node_ids,
            y_positions
        ):

            positions[node_id] = (
                x_position,
                float(y_position)
            )

    assign_positions(customers, 0)

    assign_positions(merchants, 1)

    # --------------------------------------------------
    # 3. Separate regular and selected edges
    # --------------------------------------------------

    regular_x = []
    regular_y = []

    selected_x = []
    selected_y = []

    for element in raw_edges:

        edge = element.get("data", element)

        source = edge.get("source")

        target = edge.get("target")

        if source not in positions:
            continue

        if target not in positions:
            continue

        start = positions[source]

        end = positions[target]

        is_selected = (
            edge.get("transaction_id")
            == selected_transaction_id
        )

        if is_selected:

            x_values = [start[0], end[0], None]

            y_values = [start[1], end[1], None]

            selected_x.extend(x_values)

            selected_y.extend(y_values)

        else:

            x_values = [start[0], end[0], None]

            y_values = [start[1], end[1], None]

            regular_x.extend(x_values)

            regular_y.extend(y_values)

    # --------------------------------------------------
    # 4. Create Plotly figure
    # --------------------------------------------------

    fig = go.Figure()

    if regular_x:

        fig.add_trace(

            go.Scatter(

                x=regular_x,

                y=regular_y,

                mode="lines",

                line=dict(
                    color="#42617c",
                    width=1.3
                ),

                hoverinfo="skip",

                name="Other transactions"

            )

        )

    if selected_x:

        fig.add_trace(

            go.Scatter(

                x=selected_x,

                y=selected_y,

                mode="lines",

                line=dict(
                    color="#f5bd58",
                    width=3
                ),

                hoverinfo="skip",

                name="Selected transaction"

            )

        )

    # --------------------------------------------------
    # 5. Add customer nodes
    # --------------------------------------------------

    if customers:

        customer_positions = [
            positions[node_id]
            for node_id in customers
        ]

        fig.add_trace(

            go.Scatter(

                x=[p[0] for p in customer_positions],

                y=[p[1] for p in customer_positions],

                mode="markers",

                marker=dict(
                    size=15,
                    color="#38bdf8",
                    line=dict(
                        color="#a5e6ff",
                        width=1
                    )
                ),

                text=[
                    nodes[node_id].get("label", node_id)
                    for node_id in customers
                ],

                customdata=customers,

                hovertemplate=(
                    "<b>Customer</b><br>"
                    "ID: %{text}<br>"
                    "<extra></extra>"
                ),

                name="Customers"

            )

        )

    # --------------------------------------------------
    # 6. Add merchant nodes
    # --------------------------------------------------

    if merchants:

        merchant_positions = [
            positions[node_id]
            for node_id in merchants
        ]

        fig.add_trace(

            go.Scatter(

                x=[p[0] for p in merchant_positions],

                y=[p[1] for p in merchant_positions],

                mode="markers",

                marker=dict(
                    size=19,
                    color="#fbbf24",
                    symbol="square",
                    line=dict(
                        color="#fff0ae",
                        width=1
                    )
                ),

                text=[
                    nodes[node_id].get("label", node_id)
                    for node_id in merchants
                ],

                customdata=merchants,

                hovertemplate=(
                    "<b>Merchant</b><br>"
                    "ID: %{text}<br>"
                    "<extra></extra>"
                ),

                name="Merchants"

            )

        )

    # --------------------------------------------------
    # 7. Configure graph layout
    # --------------------------------------------------

    fig.update_layout(

        height=520,

        paper_bgcolor="#0e1826",

        plot_bgcolor="#0b1522",

        font=dict(
            color="#dce8f2",
            family="Arial"
        ),

        margin=dict(
            l=25,
            r=25,
            t=65,
            b=25
        ),

        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0
        ),

        xaxis=dict(
            visible=False,
            range=[-0.2, 1.2],
            fixedrange=False
        ),

        yaxis=dict(
            visible=False,
            range=[-0.05, 1.05],
            fixedrange=False
        ),

        annotations=[

            dict(
                x=0,
                y=1.08,
                xref="x",
                yref="y",
                text="<b>CUSTOMERS</b>",
                showarrow=False,
                font=dict(
                    color="#38bdf8",
                    size=11
                )
            ),

            dict(
                x=1,
                y=1.08,
                xref="x",
                yref="y",
                text="<b>MERCHANTS</b>",
                showarrow=False,
                font=dict(
                    color="#fbbf24",
                    size=11
                )
            )

        ],

        hovermode="closest"

    )

    # --------------------------------------------------
    # 8. Display
    # --------------------------------------------------

    st.plotly_chart(
        fig,
        use_container_width=True,
        config={
            "displayModeBar": True,
            "scrollZoom": True
        }
    )

    st.caption(
        f"Network contains {len(customers)} customers, "
        f"{len(merchants)} merchants and "
        f"{len(raw_edges)} transaction relationships. "
        "Highlighted edges identify the selected transaction."
    )
"""
SENTINEL - Focused 3D Relationship Intelligence

Default view focuses on the selected transaction and its
immediate customer/merchant neighbourhood.

An optional full-network view displays all sampled relationships.
"""

import math

import numpy as np
import plotly.graph_objects as go
import streamlit as st


BACKGROUND = "#08111F"
CUSTOMER = "#38BDF8"
MERCHANT = "#FBBF24"
PURPLE = "#A78BFA"

MAX_FOCUSED_LINKS = 18


def curved_edge(start, end, index=0, points=12):

    start = np.asarray(start, dtype=float)
    end = np.asarray(end, dtype=float)

    t = np.linspace(0, 1, points)

    midpoint = (start + end) / 2

    control = midpoint + np.array([
        0.0,
        0.0,
        0.25 + 0.12 * math.sin(index * 1.7)
    ])

    curve = (
        ((1 - t) ** 2)[:, None] * start
        + (2 * (1 - t) * t)[:, None] * control
        + (t ** 2)[:, None] * end
    )

    return curve


def add_curve(curve, buffers):

    buffers[0].extend(curve[:, 0].tolist())
    buffers[1].extend(curve[:, 1].tolist())
    buffers[2].extend(curve[:, 2].tolist())

    for buffer in buffers:
        buffer.append(None)


def create_positions(
    customers,
    merchants,
    selected_customer,
    selected_merchant
):

    positions = {}

    def arrange(node_ids, side, selected_id):

        remaining = [
            node_id
            for node_id in node_ids
            if node_id != selected_id
        ]

        # Keep the selected entities vertically aligned.
        if selected_id:
            positions[selected_id] = (
                side * 2.1,
                0.0,
                0.35
            )

        count = len(remaining)

        for index, node_id in enumerate(remaining):

            fraction = (
                (index + 0.5) / count
                if count else 0.5
            )

            y = 1.65 - fraction * 3.3

            x = side * (
                2.1 + 0.12 * math.sin(index * 1.4)
            )

            z = 0.26 * math.sin(index * 2.1)

            positions[node_id] = (
                x,
                y,
                z
            )

    arrange(customers, -1, selected_customer)
    arrange(merchants, 1, selected_merchant)

    return positions


def render_relationship_graph(
    graph,
    selected_transaction_id=None
):

    raw_nodes = graph.get("nodes", [])
    raw_edges = graph.get("edges", [])

    if not raw_nodes:
        st.info("No relationship data available.")
        return

    # -----------------------------------------------------
    # 1. Extract nodes
    # -----------------------------------------------------

    nodes = {}

    for element in raw_nodes:

        data = element.get("data", element)

        node_id = data.get("id")

        if node_id:
            nodes[str(node_id)] = data

    # -----------------------------------------------------
    # 2. Extract and aggregate relationships
    # -----------------------------------------------------

    relationships = {}

    selected_pair = None

    selected_customer = None
    selected_merchant = None

    for element in raw_edges:

        edge = element.get("data", element)

        source = str(edge.get("source"))
        target = str(edge.get("target"))

        if source not in nodes or target not in nodes:
            continue

        if source not in {
            node for node, data in nodes.items()
            if data.get("type") in ("customer", "merchant")
        }:
            continue

        if target not in {
            node for node, data in nodes.items()
            if data.get("type") in ("customer", "merchant")
        }:
            continue

        source_type = nodes[source].get("type")
        target_type = nodes[target].get("type")

        if source_type == target_type:
            continue

        pair = (source, target) if (
            source_type == "customer"
        ) else (target, source)

        relationships[pair] = (
            relationships.get(pair, 0) + 1
        )

        if (
            selected_transaction_id is not None
            and str(edge.get("transaction_id"))
            == str(selected_transaction_id)
        ):

            selected_pair = pair

            selected_customer = pair[0]
            selected_merchant = pair[1]

    customers_all = sorted(
        node_id for node_id, data in nodes.items()
        if data.get("type") == "customer"
    )

    merchants_all = sorted(
        node_id for node_id, data in nodes.items()
        if data.get("type") == "merchant"
    )

    # -----------------------------------------------------
    # 3. Focused / full network control
    # -----------------------------------------------------

    show_full_network = st.toggle(
        "Show full sampled relationship network",
        value=False,
        help=(
            "The focused view prioritises connections "
            "around the selected transaction."
        )
    )

    if show_full_network:

        visible_pairs = list(relationships.keys())

    else:

        if selected_pair is None:

            ranked = sorted(
                relationships.items(),
                key=lambda item: (-item[1], item[0])
            )

            visible_pairs = [
                pair for pair, count
                in ranked[:MAX_FOCUSED_LINKS]
            ]

        else:

            neighbours = [
                (pair, count)
                for pair, count in relationships.items()
                if (
                    pair == selected_pair
                    or selected_customer in pair
                    or selected_merchant in pair
                )
            ]

            neighbours.sort(
                key=lambda item: (
                    item[0] != selected_pair,
                    -item[1],
                    item[0]
                )
            )

            visible_pairs = [
                pair for pair, count
                in neighbours[:MAX_FOCUSED_LINKS]
            ]

            if selected_pair not in visible_pairs:
                visible_pairs.insert(0, selected_pair)

    visible_customers = sorted({
        pair[0] for pair in visible_pairs
    })

    visible_merchants = sorted({
        pair[1] for pair in visible_pairs
    })

    # -----------------------------------------------------
    # 4. Node positions
    # -----------------------------------------------------

    positions = create_positions(
        visible_customers,
        visible_merchants,
        selected_customer,
        selected_merchant
    )

    fig = go.Figure()

    # -----------------------------------------------------
    # 5. Context connections
    # -----------------------------------------------------

    edge_x, edge_y, edge_z = [], [], []

    for index, pair in enumerate(visible_pairs):

        if pair == selected_pair:
            continue

        curve = curved_edge(
            positions[pair[0]],
            positions[pair[1]],
            index
        )

        add_curve(
            curve,
            (edge_x, edge_y, edge_z)
        )

    if edge_x:

        fig.add_trace(go.Scatter3d(

            x=edge_x,
            y=edge_y,
            z=edge_z,

            mode="lines",

            line=dict(
                color="rgba(96,150,190,0.22)",
                width=2
            ),

            hoverinfo="skip",

            name="Related transactions"

        ))

    # -----------------------------------------------------
    # 6. Selected transaction path
    # -----------------------------------------------------

    selected_position = None

    if (
        selected_pair is not None
        and selected_customer in positions
        and selected_merchant in positions
    ):

        start = np.asarray(positions[selected_customer])
        end = np.asarray(positions[selected_merchant])

        selected_position = (
            start + end
        ) / 2

        selected_position[2] += 0.42

        first_curve = curved_edge(
            start,
            selected_position,
            points=16
        )

        second_curve = curved_edge(
            selected_position,
            end,
            points=16
        )

        hx, hy, hz = [], [], []

        add_curve(first_curve, (hx, hy, hz))
        add_curve(second_curve, (hx, hy, hz))

        fig.add_trace(go.Scatter3d(

            x=hx,
            y=hy,
            z=hz,

            mode="lines",

            line=dict(
                color=PURPLE,
                width=7
            ),

            hoverinfo="skip",

            name="Selected transaction"

        ))

    # -----------------------------------------------------
    # 7. Customer nodes
    # -----------------------------------------------------

    if visible_customers:

        customer_positions = [
            positions[node]
            for node in visible_customers
        ]

        sizes = [
            12 if node == selected_customer else 8
            for node in visible_customers
        ]

        fig.add_trace(go.Scatter3d(

            x=[p[0] for p in customer_positions],
            y=[p[1] for p in customer_positions],
            z=[p[2] for p in customer_positions],

            mode="markers",

            marker=dict(
                size=[size * 2.4 for size in sizes],
                color=CUSTOMER,
                opacity=0.13
            ),

            hoverinfo="skip",
            showlegend=False

        ))

        fig.add_trace(go.Scatter3d(

            x=[p[0] for p in customer_positions],
            y=[p[1] for p in customer_positions],
            z=[p[2] for p in customer_positions],

            mode="markers",

            marker=dict(
                size=sizes,
                color=CUSTOMER,
                opacity=1,
                line=dict(
                    color="#C4F1FF",
                    width=2
                )
            ),

            customdata=visible_customers,

            text=[
                "SELECTED CUSTOMER"
                if node == selected_customer
                else "CUSTOMER"
                for node in visible_customers
            ],

            hovertemplate=(
                "<b>%{text}</b><br>"
                "ID: %{customdata}"
                "<extra></extra>"
            ),

            name="Customers"

        ))

    # -----------------------------------------------------
    # 8. Merchant nodes
    # -----------------------------------------------------

    if visible_merchants:

        merchant_positions = [
            positions[node]
            for node in visible_merchants
        ]

        sizes = [
            16 if node == selected_merchant else 11
            for node in visible_merchants
        ]

        fig.add_trace(go.Scatter3d(

            x=[p[0] for p in merchant_positions],
            y=[p[1] for p in merchant_positions],
            z=[p[2] for p in merchant_positions],

            mode="markers",

            marker=dict(
                size=[size * 2.1 for size in sizes],
                color=MERCHANT,
                opacity=0.14
            ),

            hoverinfo="skip",
            showlegend=False

        ))

        fig.add_trace(go.Scatter3d(

            x=[p[0] for p in merchant_positions],
            y=[p[1] for p in merchant_positions],
            z=[p[2] for p in merchant_positions],

            mode="markers",

            marker=dict(
                size=sizes,
                color=MERCHANT,
                symbol="diamond",
                opacity=1,
                line=dict(
                    color="#FFF0AE",
                    width=2
                )
            ),

            customdata=visible_merchants,

            text=[
                "SELECTED MERCHANT"
                if node == selected_merchant
                else "MERCHANT"
                for node in visible_merchants
            ],

            hovertemplate=(
                "<b>%{text}</b><br>"
                "ID: %{customdata}"
                "<extra></extra>"
            ),

            name="Merchants"

        ))

    # -----------------------------------------------------
    # 9. Central transaction marker
    # -----------------------------------------------------

    if selected_position is not None:

        fig.add_trace(go.Scatter3d(

            x=[selected_position[0]],
            y=[selected_position[1]],
            z=[selected_position[2]],

            mode="markers",

            marker=dict(
                size=34,
                color=PURPLE,
                opacity=0.18
            ),

            hoverinfo="skip",
            showlegend=False

        ))

        fig.add_trace(go.Scatter3d(

            x=[selected_position[0]],
            y=[selected_position[1]],
            z=[selected_position[2]],

            mode="markers+text",

            marker=dict(
                size=17,
                color=PURPLE,
                symbol="diamond",
                line=dict(
                    color="#F0E6FF",
                    width=3
                )
            ),

            text=["TRANSACTION"],

            textposition="top center",

            textfont=dict(
                color="#DCCBFF",
                size=10
            ),

            customdata=[str(selected_transaction_id)],

            hovertemplate=(
                "<b>SELECTED TRANSACTION</b><br>"
                "ID: %{customdata}"
                "<extra></extra>"
            ),

            name="Selected transaction"

        ))

    # -----------------------------------------------------
    # 10. Scene layout
    # -----------------------------------------------------

    fig.update_layout(

        height=570,

        paper_bgcolor=BACKGROUND,

        font=dict(
            color="#DCE8F2",
            family="Arial"
        ),

        margin=dict(
            l=0,
            r=0,
            t=50,
            b=0
        ),

        title=dict(
            text="SENTINEL · ENTITY INTELLIGENCE NETWORK",
            x=0.04,
            font=dict(
                size=14,
                color="#8DCBEB"
            )
        ),

        legend=dict(
            orientation="h",
            y=0.02,
            x=0.04,
            bgcolor="rgba(8,17,31,0.7)"
        ),

        scene=dict(

            bgcolor=BACKGROUND,

            aspectmode="manual",

            aspectratio=dict(
                x=2.2,
                y=1.45,
                z=0.9
            ),

            camera=dict(
                eye=dict(
                    x=1.15,
                    y=1.4,
                    z=1.2
                ),
                projection=dict(
                    type="orthographic"
                )
            ),

            xaxis=dict(
                visible=False,
                range=[-2.9, 2.9]
            ),

            yaxis=dict(
                visible=False,
                range=[-2.3, 2.3]
            ),

            zaxis=dict(
                visible=False,
                range=[-1.2, 1.5]
            )

        ),

        hovermode="closest",

        uirevision="sentinel-focused-network"

    )

    st.plotly_chart(

        fig,

        use_container_width=True,

        config={
            "displayModeBar": True,
            "scrollZoom": True,
            "displaylogo": False,
            "responsive": True
        }

    )

    # -----------------------------------------------------
    # 11. Network summary
    # -----------------------------------------------------

    if show_full_network:

        description = "FULL SAMPLED NETWORK"

    else:

        description = "FOCUSED INVESTIGATION VIEW"

    st.caption(
        f"{description} · "
        f"{len(visible_customers)} CUSTOMERS · "
        f"{len(visible_merchants)} MERCHANTS · "
        f"{len(visible_pairs)} VISIBLE RELATIONSHIPS · "
        f"{len(relationships)} TOTAL UNIQUE LINKS. "
        "Hover over entities to inspect their identifiers."
    )

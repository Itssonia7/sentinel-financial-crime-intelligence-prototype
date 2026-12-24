"""
SENTINEL - Transaction Investigation Service

Responsibilities:
1. Load cleaned BankSim transactions.
2. Load actual model predictions.
3. Retrieve flagged transactions.
4. Find related customer and merchant activity.
5. Reconstruct chronological timelines.
6. Generate relationship graph data.

Dataset fraud labels are never exposed.
"""

from pathlib import Path
import json

import pandas as pd
import numpy as np


# --------------------------------------------------
# 1. File locations
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[3]

TRANSACTIONS_FILE = (
    ROOT / "data/processed/banksim_clean.csv"
)

PREDICTIONS_FILE = (
    ROOT / "data/processed/banksim_test_predictions.csv"
)


# --------------------------------------------------
# 2. Investigation Service
# --------------------------------------------------

class InvestigationService:

    def __init__(self):

        self.transactions = self._load_transactions()

        self.predictions = self._load_predictions()

        self.alerts = self.predictions[
            self.predictions["is_flagged"] == 1
        ].copy()

        self.alerts = self.alerts.sort_values(
            "fraud_probability",
            ascending=False
        ).reset_index(drop=True)

        print("Investigation service initialized.")

        print(
            f"Available flagged transactions: "
            f"{len(self.alerts):,}"
        )


    # --------------------------------------------------
    # 3. Load transaction data
    # --------------------------------------------------

    def _load_transactions(self):

        if not TRANSACTIONS_FILE.exists():

            raise FileNotFoundError(
                f"Transactions not found: {TRANSACTIONS_FILE}"
            )

        df = pd.read_csv(

            TRANSACTIONS_FILE,

            usecols=[
                "step",
                "customer",
                "merchant",
                "category",
                "amount"
            ]
        )

        # Reconstruct the deterministic IDs generated
        # during the model training process.

        df.insert(
            0,
            "transaction_id",
            [
                f"BS-{i + 1:06d}"
                for i in range(len(df))
            ]
        )

        return df


    # --------------------------------------------------
    # 4. Load model predictions
    # --------------------------------------------------

    def _load_predictions(self):

        if not PREDICTIONS_FILE.exists():

            raise FileNotFoundError(
                f"Predictions not found: {PREDICTIONS_FILE}"
            )

        # Deliberately exclude dataset_fraud_label.
        # It must never appear in investigator responses.

        df = pd.read_csv(

            PREDICTIONS_FILE,

            usecols=[
                "transaction_id",
                "step",
                "customer",
                "merchant",
                "category",
                "amount",
                "fraud_probability",
                "is_flagged",
                "decision_threshold",
                "model_version"
            ]
        )

        return df


    # --------------------------------------------------
    # 5. Dashboard overview
    # --------------------------------------------------

    def get_overview(self):

        # Aggregate actual model predictions by simulation step.
        # Dataset fraud labels are not loaded or used here.

        trend_frame = (
            self.predictions
            .groupby("step", as_index=False)
            .agg(
                transactions=("transaction_id", "count"),
                flagged_transactions=("is_flagged", "sum")
            )
            .sort_values("step")
        )

        transaction_volume_trend = [
            {
                "step": int(row.step),
                "transactions": int(row.transactions),
                "flagged_transactions": int(row.flagged_transactions)
            }
            for row in trend_frame.itertuples(index=False)
        ]

        total_transactions = int(len(self.predictions))
        flagged_transactions = int(len(self.alerts))
        unflagged_transactions = (
            total_transactions - flagged_transactions
        )

        return {
            "dataset": "BankSim",

            "evaluation_period": {
                "start_step": int(self.predictions["step"].min()),
                "end_step": int(self.predictions["step"].max())
            },

            "transactions_evaluated": total_transactions,

            "flagged_transactions": flagged_transactions,

            "model_version": str(
                self.predictions["model_version"].iloc[0]
            ),

            "selected_threshold": float(
                self.predictions["decision_threshold"].iloc[0]
            ),

            "transaction_volume_trend": transaction_volume_trend,

            "alert_distribution": {
                "flagged": flagged_transactions,
                "not_flagged": unflagged_transactions
            }
        }


    def get_alerts(self, limit=20, offset=0):

        total = len(self.alerts)

        records = self.alerts.iloc[
            offset:offset + limit
        ]

        safe_columns = [

            "transaction_id",
            "step",
            "customer",
            "merchant",
            "category",
            "amount",
            "fraud_probability",
            "is_flagged",
            "decision_threshold",
            "model_version"

        ]

        records = records[safe_columns]

        return {

            "total": int(total),

            "limit": limit,

            "offset": offset,

            "alerts": json.loads(
                records.to_json(orient="records")
            )

        }


    # --------------------------------------------------
    # 7. Investigate selected transaction
    # --------------------------------------------------

    def get_investigation(self, transaction_id, max_events=100):

        selected_records = self.alerts[
            self.alerts["transaction_id"] == transaction_id
        ]

        if selected_records.empty:

            raise KeyError(
                f"Flagged transaction not found: {transaction_id}"
            )

        selected = selected_records.iloc[0]

        customer = selected["customer"]

        merchant = selected["merchant"]

        focus_step = int(selected["step"])


        # ----------------------------------------------
        # Find related customer activity
        # ----------------------------------------------

        customer_events = self.transactions[
            self.transactions["customer"] == customer
        ].copy()


        # ----------------------------------------------
        # Find related merchant activity
        # ----------------------------------------------

        merchant_events = self.transactions[
            self.transactions["merchant"] == merchant
        ].copy()


        # ----------------------------------------------
        # Combine related events
        # ----------------------------------------------

        related = self.transactions[

            (
                (self.transactions["customer"] == customer)
                |
                (self.transactions["merchant"] == merchant)
            )

        ].copy()


        related["same_customer"] = (
            related["customer"] == customer
        )

        related["same_merchant"] = (
            related["merchant"] == merchant
        )


        related["relationship"] = np.select(

            [

                related["same_customer"]
                & related["same_merchant"],

                related["same_customer"],

                related["same_merchant"]

            ],

            [

                "same_customer_and_merchant",

                "same_customer",

                "same_merchant"

            ],

            default="unknown"

        )


        # ----------------------------------------------
        # Determine chronological position
        # ----------------------------------------------

        related["position"] = np.where(

            related["step"] < focus_step,

            "before",

            np.where(
                related["step"] == focus_step,
                "same_step",
                "after"
            )

        )


        # ----------------------------------------------
        # Limit timeline size
        # ----------------------------------------------

        related["_distance"] = (
            related["step"] - focus_step
        ).abs()

        related = related.sort_values(

            ["_distance", "step"]

        ).head(max_events)


        # Present selected events chronologically.

        related = related.sort_values(

            ["step", "transaction_id"]

        )


        # ----------------------------------------------
        # Prepare timeline
        # ----------------------------------------------

        timeline_columns = [

            "transaction_id",
            "step",
            "customer",
            "merchant",
            "amount",
            "category",
            "relationship",
            "position"

        ]

        timeline = related[
            timeline_columns
        ].copy()

        timeline_records = json.loads(
            timeline.to_json(orient="records")
        )


        # ----------------------------------------------
        # Build relationship graph
        # ----------------------------------------------

        nodes = {}

        edges = []

        for _, event in related.iterrows():

            customer_id = str(event["customer"])

            merchant_id = str(event["merchant"])

            customer_node = f"customer::{customer_id}"

            merchant_node = f"merchant::{merchant_id}"


            nodes[customer_node] = {

                "data": {

                    "id": customer_node,

                    "label": customer_id,

                    "type": "customer"

                }

            }


            nodes[merchant_node] = {

                "data": {

                    "id": merchant_node,

                    "label": merchant_id,

                    "type": "merchant"

                }

            }


            edges.append({

                "data": {

                    "id": f"edge::{event['transaction_id']}",

                    "source": customer_node,

                    "target": merchant_node,

                    "transaction_id": str(
                        event["transaction_id"]
                    ),

                    "amount": float(event["amount"]),

                    "step": int(event["step"])

                }

            })


        # ----------------------------------------------
        # Return investigation
        # ----------------------------------------------

        return {

            "transaction": {

                "transaction_id": str(
                    selected["transaction_id"]
                ),

                "step": focus_step,

                "customer": customer,

                "merchant": merchant,

                "category": selected["category"],

                "amount": float(selected["amount"]),

                "fraud_probability": float(
                    selected["fraud_probability"]
                ),

                "decision_threshold": float(
                    selected["decision_threshold"]
                ),

                "model_version": selected["model_version"],

                "status": "flagged_for_investigation"

            },


            "relationship_summary": {

                "customer_related_transactions": int(
                    len(customer_events)
                ),

                "merchant_related_transactions": int(
                    len(merchant_events)
                ),

                "combined_related_events": int(
                    len(related)
                )

            },


            "timeline": timeline_records,


            "graph": {

                "nodes": list(nodes.values()),

                "edges": edges

            },


            "timeline_note": (

                "Historical reconstruction using the BankSim benchmark. "
                "Events after the selected simulation step are included "
                "where available for retrospective investigation. "
                "They would not have been known at initial alert time."

            )

        }
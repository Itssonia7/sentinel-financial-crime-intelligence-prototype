"""
SENTINEL - Drift and Change Monitoring Service

Responsibilities:
1. Compare two chronological transaction windows.
2. Calculate transaction behaviour statistics.
3. Calculate alert rates.
4. Evaluate detection performance using benchmark labels.
5. Report changes between the two periods.

Important:
These are descriptive monitoring signals.
They do not independently prove fraud or concept drift.
"""

from pathlib import Path

import pandas as pd


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[3]

PREDICTIONS_FILE = (
    ROOT / "data" / "processed"
    / "banksim_test_predictions.csv"
)

WINDOWS = {
    "earlier": {
        "start": 125,
        "end": 151
    },
    "later": {
        "start": 152,
        "end": 179
    }
}

REQUIRED_COLUMNS = [
    "step",
    "amount",
    "is_flagged",
    "dataset_fraud_label"
]


# --------------------------------------------------
# 2. Monitoring Service
# --------------------------------------------------

class MonitoringService:

    def __init__(self):

        self.data = self._load_data()

        print("Monitoring service initialized.")


    # --------------------------------------------------
    # 3. Load prediction data
    # --------------------------------------------------

    def _load_data(self):

        if not PREDICTIONS_FILE.exists():

            raise FileNotFoundError(
                f"Predictions file not found: {PREDICTIONS_FILE}"
            )

        df = pd.read_csv(
            PREDICTIONS_FILE,
            usecols=REQUIRED_COLUMNS
        )

        if df.empty:
            raise ValueError("Prediction dataset is empty.")

        for column in REQUIRED_COLUMNS:

            if df[column].isnull().any():

                raise ValueError(
                    f"Missing values in {column}"
                )

        df["step"] = pd.to_numeric(
            df["step"],
            errors="raise"
        )

        df["amount"] = pd.to_numeric(
            df["amount"],
            errors="raise"
        )

        df["is_flagged"] = pd.to_numeric(
            df["is_flagged"],
            errors="raise"
        ).astype(int)

        df["dataset_fraud_label"] = pd.to_numeric(
            df["dataset_fraud_label"],
            errors="raise"
        ).astype(int)

        if not set(df["is_flagged"].unique()).issubset({0, 1}):
            raise ValueError("Invalid prediction labels.")

        if not set(
            df["dataset_fraud_label"].unique()
        ).issubset({0, 1}):

            raise ValueError("Invalid benchmark fraud labels.")

        return df


    # --------------------------------------------------
    # 4. Safely calculate ratios
    # --------------------------------------------------

    @staticmethod
    def _safe_ratio(numerator, denominator):

        if denominator == 0:
            return None

        return round(
            numerator / denominator,
            4
        )


    # --------------------------------------------------
    # 5. Calculate metrics for one window
    # --------------------------------------------------

    def _calculate_window(self, name, start, end):

        df = self.data[

            (self.data["step"] >= start)
            &
            (self.data["step"] <= end)

        ].copy()

        if df.empty:

            raise ValueError(
                f"No transactions found in window: {name}"
            )

        # ----------------------------------------------
        # Transaction statistics
        # ----------------------------------------------

        total_transactions = len(df)

        unique_steps = int(df["step"].nunique())

        average_amount = float(
            df["amount"].mean()
        )

        median_amount = float(
            df["amount"].median()
        )

        p90_amount = float(
            df["amount"].quantile(0.90)
        )

        # ----------------------------------------------
        # Alert statistics
        # ----------------------------------------------

        flagged = df["is_flagged"] == 1

        total_alerts = int(flagged.sum())

        alert_rate = self._safe_ratio(
            total_alerts,
            total_transactions
        )

        # ----------------------------------------------
        # Benchmark labels
        # ----------------------------------------------

        actual = (
            df["dataset_fraud_label"] == 1
        )

        fraud_count = int(actual.sum())

        fraud_prevalence = self._safe_ratio(
            fraud_count,
            total_transactions
        )

        # ----------------------------------------------
        # Confusion matrix
        # ----------------------------------------------

        tp = int((actual & flagged).sum())

        fp = int((~actual & flagged).sum())

        fn = int((actual & ~flagged).sum())

        tn = int((~actual & ~flagged).sum())

        # ----------------------------------------------
        # Model performance
        # ----------------------------------------------

        precision = self._safe_ratio(
            tp,
            tp + fp
        )

        recall = self._safe_ratio(
            tp,
            tp + fn
        )

        f1_score = self._safe_ratio(
            2 * tp,
            2 * tp + fp + fn
        )

        return {

            "window": name,

            "step_range": {
                "start": start,
                "end": end
            },

            "transactions": total_transactions,

            "unique_steps": unique_steps,

            "transactions_per_step": round(
                total_transactions / unique_steps,
                2
            ),

            "transaction_statistics": {

                "average_amount": round(
                    average_amount,
                    2
                ),

                "median_amount": round(
                    median_amount,
                    2
                ),

                "p90_amount": round(
                    p90_amount,
                    2
                )

            },

            "detection_statistics": {

                "flagged_transactions": total_alerts,

                "alert_rate": alert_rate,

                "fraud_prevalence": fraud_prevalence

            },

            "model_performance": {

                "precision": precision,

                "recall": recall,

                "f1_score": f1_score

            },

            "confusion_matrix": {

                "true_positives": tp,

                "false_positives": fp,

                "false_negatives": fn,

                "true_negatives": tn

            }

        }


    # --------------------------------------------------
    # 6. Calculate percentage change
    # --------------------------------------------------

    @staticmethod
    def _percentage_change(old, new):

        if old == 0:
            return None

        return round(
            ((new - old) / abs(old)) * 100,
            2
        )


    # --------------------------------------------------
    # 7. Compare the two windows
    # --------------------------------------------------

    def get_summary(self):

        earlier = self._calculate_window(
            "Earlier",
            WINDOWS["earlier"]["start"],
            WINDOWS["earlier"]["end"]
        )

        later = self._calculate_window(
            "Later",
            WINDOWS["later"]["start"],
            WINDOWS["later"]["end"]
        )

        old_amount = earlier[
            "transaction_statistics"
        ]

        new_amount = later[
            "transaction_statistics"
        ]

        old_detection = earlier[
            "detection_statistics"
        ]

        new_detection = later[
            "detection_statistics"
        ]

        old_performance = earlier[
            "model_performance"
        ]

        new_performance = later[
            "model_performance"
        ]

        # ----------------------------------------------
        # Construct comparison
        # ----------------------------------------------

        comparison = {

            "transaction_volume": {

                "earlier": earlier["transactions"],

                "later": later["transactions"],

                "average_transactions_per_step_change_pct":
                    self._percentage_change(
                        earlier["transactions_per_step"],
                        later["transactions_per_step"]
                    )

            },

            "average_amount": {

                "earlier": old_amount["average_amount"],

                "later": new_amount["average_amount"],

                "change_pct": self._percentage_change(
                    old_amount["average_amount"],
                    new_amount["average_amount"]
                )

            },

            "median_amount": {

                "earlier": old_amount["median_amount"],

                "later": new_amount["median_amount"],

                "change_pct": self._percentage_change(
                    old_amount["median_amount"],
                    new_amount["median_amount"]
                )

            },

            "p90_amount": {

                "earlier": old_amount["p90_amount"],

                "later": new_amount["p90_amount"],

                "change_pct": self._percentage_change(
                    old_amount["p90_amount"],
                    new_amount["p90_amount"]
                )

            },

            "alert_rate": {

                "earlier": old_detection["alert_rate"],

                "later": new_detection["alert_rate"],

                "change_percentage_points": round(
                    (
                        new_detection["alert_rate"]
                        -
                        old_detection["alert_rate"]
                    ) * 100,
                    2
                )

            },

            "fraud_prevalence": {

                "earlier": old_detection["fraud_prevalence"],

                "later": new_detection["fraud_prevalence"]

            },

            "precision": {

                "earlier": old_performance["precision"],

                "later": new_performance["precision"],

                "change_percentage_points": round(
                    (
                        new_performance["precision"]
                        -
                        old_performance["precision"]
                    ) * 100,
                    2
                )

            },

            "recall": {

                "earlier": old_performance["recall"],

                "later": new_performance["recall"],

                "change_percentage_points": round(
                    (
                        new_performance["recall"]
                        -
                        old_performance["recall"]
                    ) * 100,
                    2
                )

            }

        }

        return {

            "dataset": "BankSim",

            "monitoring_type": (
                "Retrospective time-window comparison"
            ),

            "label_source": (
                "Original BankSim benchmark fraud labels"
            ),

            "windows": {

                "earlier": earlier,

                "later": later

            },

            "comparison": comparison,

            "interpretation": [

                (
                    "Changes in transaction statistics "
                    "represent potential data-distribution "
                    "changes."
                ),

                (
                    "Changes in precision and recall represent "
                    "observed performance differences on "
                    "labelled benchmark data."
                ),

                (
                    "Observed changes do not independently "
                    "establish concept drift, fraud or "
                    "model deterioration."
                )

            ],

            "limitations": [

                "Only two historical windows are compared.",

                "The benchmark is synthetic.",

                "Legitimate seasonality and behavioural changes "
                "may explain observed differences.",

                "Benchmark labels are used retrospectively "
                "and are not available as live investigator feedback."

            ]

        }
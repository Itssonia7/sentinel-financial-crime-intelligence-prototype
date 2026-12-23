"""
SENTINEL - Investigator Feedback Service

Responsibilities:
1. Validate flagged transactions.
2. Create and update investigation cases.
3. Persist investigator outcomes.
4. Maintain review history.
5. Retrieve previous investigation decisions.

Investigator outcomes remain separate from
the original BankSim fraud labels.
"""

from pathlib import Path
from contextlib import contextmanager
from datetime import datetime, timezone
import sqlite3

import pandas as pd


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[3]

PREDICTIONS_FILE = (
    ROOT / "data" / "processed"
    / "banksim_test_predictions.csv"
)

DATABASE_FILE = (
    ROOT / "data" / "sentinel_cases.sqlite3"
)


# --------------------------------------------------
# 2. Feedback Service
# --------------------------------------------------

class FeedbackService:

    def __init__(self):

        self.predictions = self._load_predictions()

        DATABASE_FILE.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self._initialize_database()

        print("Feedback service initialized.")


    # --------------------------------------------------
    # 3. Load safe prediction information
    # --------------------------------------------------

    def _load_predictions(self):

        if not PREDICTIONS_FILE.exists():

            raise FileNotFoundError(
                f"Predictions not found: {PREDICTIONS_FILE}"
            )

        # Deliberately exclude dataset_fraud_label.

        columns = [
            "transaction_id",
            "step",
            "customer",
            "merchant",
            "category",
            "amount",
            "fraud_probability",
            "is_flagged",
            "model_version"
        ]

        df = pd.read_csv(
            PREDICTIONS_FILE,
            usecols=columns
        )

        if df["transaction_id"].duplicated().any():

            raise ValueError(
                "Duplicate transaction identifiers detected."
            )

        return df.set_index("transaction_id", drop=False)


    # --------------------------------------------------
    # 4. Database connection
    # --------------------------------------------------

    @contextmanager
    def _connection(self):

        connection = sqlite3.connect(
            DATABASE_FILE
        )

        connection.row_factory = sqlite3.Row

        connection.execute(
            "PRAGMA foreign_keys = ON"
        )

        try:

            yield connection

            connection.commit()

        except Exception:

            connection.rollback()

            raise

        finally:

            connection.close()


    # --------------------------------------------------
    # 5. Initialize database
    # --------------------------------------------------

    def _initialize_database(self):

        with self._connection() as connection:

            connection.execute("""

                CREATE TABLE IF NOT EXISTS cases (

                    case_id INTEGER PRIMARY KEY AUTOINCREMENT,

                    transaction_id TEXT NOT NULL UNIQUE,

                    current_outcome TEXT NOT NULL,

                    current_notes TEXT NOT NULL DEFAULT '',

                    created_at TEXT NOT NULL,

                    updated_at TEXT NOT NULL

                )

            """)

            connection.execute("""

                CREATE TABLE IF NOT EXISTS feedback_history (

                    feedback_id INTEGER PRIMARY KEY AUTOINCREMENT,

                    case_id INTEGER NOT NULL,

                    outcome TEXT NOT NULL,

                    notes TEXT NOT NULL DEFAULT '',

                    reviewer TEXT,

                    reviewed_at TEXT NOT NULL,

                    FOREIGN KEY(case_id)
                        REFERENCES cases(case_id)

                )

            """)


    # --------------------------------------------------
    # 6. Validate transaction
    # --------------------------------------------------

    def _get_transaction(self, transaction_id):

        if transaction_id not in self.predictions.index:

            raise KeyError(
                f"Transaction not found: {transaction_id}"
            )

        transaction = self.predictions.loc[
            transaction_id
        ]

        if int(transaction["is_flagged"]) != 1:

            raise ValueError(
                "Feedback can only be submitted for flagged transactions."
            )

        return {

            "transaction_id": str(transaction_id),

            "step": int(transaction["step"]),

            "customer": str(transaction["customer"]),

            "merchant": str(transaction["merchant"]),

            "amount": float(transaction["amount"]),

            "category": str(transaction["category"]),

            "fraud_probability": float(
                transaction["fraud_probability"]
            ),

            "model_version": str(
                transaction["model_version"]
            )

        }


    # --------------------------------------------------
    # 7. Record investigator feedback
    # --------------------------------------------------

    def record_feedback(
        self,
        transaction_id,
        outcome,
        notes="",
        reviewer=None
    ):

        transaction = self._get_transaction(
            transaction_id
        )

        reviewed_at = datetime.now(
            timezone.utc
        ).isoformat()

        with self._connection() as connection:

            existing = connection.execute(

                """
                SELECT case_id
                FROM cases
                WHERE transaction_id = ?
                """,

                (transaction_id,)

            ).fetchone()


            if existing is None:

                cursor = connection.execute(

                    """
                    INSERT INTO cases (
                        transaction_id,
                        current_outcome,
                        current_notes,
                        created_at,
                        updated_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,

                    (
                        transaction_id,
                        outcome,
                        notes,
                        reviewed_at,
                        reviewed_at
                    )

                )

                case_id = cursor.lastrowid

            else:

                case_id = existing["case_id"]

                connection.execute(

                    """
                    UPDATE cases

                    SET current_outcome = ?,
                        current_notes = ?,
                        updated_at = ?

                    WHERE case_id = ?
                    """,

                    (
                        outcome,
                        notes,
                        reviewed_at,
                        case_id
                    )

                )


            # Preserve every review instead of
            # overwriting the previous decision.

            connection.execute(

                """
                INSERT INTO feedback_history (
                    case_id,
                    outcome,
                    notes,
                    reviewer,
                    reviewed_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,

                (
                    case_id,
                    outcome,
                    notes,
                    reviewer,
                    reviewed_at
                )

            )

        return {

            "message": "Investigator feedback saved successfully.",

            "case_id": case_id,

            "transaction": transaction,

            "outcome": outcome,

            "notes": notes,

            "reviewer": reviewer,

            "reviewed_at": reviewed_at

        }


    # --------------------------------------------------
    # 8. List reviewed cases
    # --------------------------------------------------

    def get_cases(self, limit=20, offset=0):

        with self._connection() as connection:

            total = connection.execute(

                "SELECT COUNT(*) FROM cases"

            ).fetchone()[0]


            rows = connection.execute(

                """
                SELECT
                    c.case_id,
                    c.transaction_id,
                    c.current_outcome,
                    c.current_notes,
                    c.created_at,
                    c.updated_at,
                    COUNT(h.feedback_id) AS review_count

                FROM cases c

                LEFT JOIN feedback_history h
                    ON c.case_id = h.case_id

                GROUP BY c.case_id

                ORDER BY c.updated_at DESC

                LIMIT ? OFFSET ?
                """,

                (limit, offset)

            ).fetchall()


        cases = []

        for row in rows:

            item = dict(row)

            item["transaction"] = self._get_transaction(
                item["transaction_id"]
            )

            cases.append(item)


        return {

            "total": total,

            "limit": limit,

            "offset": offset,

            "cases": cases

        }


    # --------------------------------------------------
    # 9. Retrieve case and review history
    # --------------------------------------------------

    def get_case(self, case_id):

        with self._connection() as connection:

            case = connection.execute(

                """
                SELECT *
                FROM cases
                WHERE case_id = ?
                """,

                (case_id,)

            ).fetchone()


            if case is None:

                raise KeyError(
                    f"Case not found: {case_id}"
                )


            history = connection.execute(

                """
                SELECT
                    feedback_id,
                    outcome,
                    notes,
                    reviewer,
                    reviewed_at

                FROM feedback_history

                WHERE case_id = ?

                ORDER BY feedback_id DESC
                """,

                (case_id,)

            ).fetchall()


        result = dict(case)

        result["transaction"] = self._get_transaction(
            result["transaction_id"]
        )

        result["feedback_history"] = [

            dict(record)

            for record in history

        ]

        return result
"""
SENTINEL - Baseline Fraud Detection Pipeline

Model: Logistic Regression

Training: Steps 0-104
Validation: Steps 105-124
Testing: Steps 125-179

The pipeline saves:
1. Trained model
2. Model metadata
3. Test predictions
4. Evaluation results
"""

import json
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression

from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    average_precision_score,
    confusion_matrix,
    precision_recall_curve
)


# --------------------------------------------------
# 1. Configuration
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = ROOT / "data/processed/banksim_clean.csv"

ARTIFACT_DIR = ROOT / "ml/artifacts"

PROCESSED_DIR = ROOT / "data/processed"

MODEL_FILE = ARTIFACT_DIR / "banksim_logistic_regression.joblib"

METADATA_FILE = ARTIFACT_DIR / "model_metadata.json"

PREDICTIONS_FILE = (
    PROCESSED_DIR / "banksim_test_predictions.csv"
)

EVALUATION_FILE = (
    ARTIFACT_DIR / "evaluation_results.json"
)

TRAIN_END = 104
VALIDATION_END = 124

TARGET_RECALL = 0.95
DEFAULT_THRESHOLD = 0.50

MODEL_VERSION = "banksim-logistic-regression-v1"


# --------------------------------------------------
# 2. Load dataset
# --------------------------------------------------

def load_data():

    print("Loading BankSim dataset...")

    df = pd.read_csv(DATA_FILE)

    required = [
        "step",
        "amount",
        "category",
        "fraud",
        "customer",
        "merchant"
    ]

    missing = [
        col for col in required
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing columns: {missing}"
        )

    # BankSim does not supply a transaction ID.
    # Generate a deterministic local identifier
    # based on the original CSV row position.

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
# 3. Chronological split
# --------------------------------------------------

def split_data(df):

    train = df[df["step"] <= TRAIN_END].copy()

    validation = df[
        (df["step"] > TRAIN_END)
        & (df["step"] <= VALIDATION_END)
    ].copy()

    test = df[
        df["step"] > VALIDATION_END
    ].copy()

    print("\nDATA SPLIT")
    print("-" * 45)

    for name, data in [
        ("Training", train),
        ("Validation", validation),
        ("Testing", test)
    ]:

        print(
            f"{name:12} "
            f"Records: {len(data):,} "
            f"Fraud: {data['fraud'].sum():,}"
        )

        if data.empty or data["fraud"].nunique() != 2:
            raise ValueError(
                f"Invalid {name} dataset."
            )

    return train, validation, test


# --------------------------------------------------
# 4. Features and target
# --------------------------------------------------

def prepare_features(df):

    X = df[["amount", "category"]]

    y = df["fraud"]

    return X, y


# --------------------------------------------------
# 5. Build model
# --------------------------------------------------

def build_model():

    preprocessor = ColumnTransformer(

        transformers=[

            (
                "numeric",
                StandardScaler(),
                ["amount"]
            ),

            (
                "categorical",
                OneHotEncoder(handle_unknown="ignore"),
                ["category"]
            )

        ]
    )

    return Pipeline(

        steps=[

            ("preprocessor", preprocessor),

            (
                "classifier",
                LogisticRegression(
                    class_weight="balanced",
                    max_iter=1000,
                    random_state=42
                )
            )

        ]
    )


# --------------------------------------------------
# 6. Select threshold using validation
# --------------------------------------------------

def select_threshold(model, X_val, y_val):

    probabilities = model.predict_proba(
        X_val
    )[:, 1]

    precision, recall, thresholds = (
        precision_recall_curve(
            y_val,
            probabilities
        )
    )

    eligible = np.flatnonzero(
        recall[:-1] >= TARGET_RECALL
    )

    if len(eligible) == 0:
        raise ValueError(
            "Required validation recall not achievable."
        )

    best = max(
        eligible,
        key=lambda i: (
            precision[i],
            thresholds[i]
        )
    )

    result = {
        "threshold": float(thresholds[best]),
        "precision": float(precision[best]),
        "recall": float(recall[best])
    }

    print("\nSELECTED THRESHOLD")
    print(result)

    return result


# --------------------------------------------------
# 7. Evaluate model
# --------------------------------------------------

def evaluate(model, X, y, threshold):

    probabilities = model.predict_proba(X)[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    tn, fp, fn, tp = confusion_matrix(
        y,
        predictions,
        labels=[0, 1]
    ).ravel()

    return {
        "threshold": float(threshold),
        "accuracy": float(
            accuracy_score(y, predictions)
        ),
        "precision": float(
            precision_score(y, predictions, zero_division=0)
        ),
        "recall": float(
            recall_score(y, predictions, zero_division=0)
        ),
        "f1_score": float(
            f1_score(y, predictions, zero_division=0)
        ),
        "average_precision": float(
            average_precision_score(y, probabilities)
        ),
        "true_positives": int(tp),
        "false_positives": int(fp),
        "true_negatives": int(tn),
        "false_negatives": int(fn),
        "total_alerts": int(tp + fp)
    }


# --------------------------------------------------
# 8. Save test predictions
# --------------------------------------------------

def save_predictions(model, test, threshold):

    X_test, _ = prepare_features(test)

    probabilities = model.predict_proba(X_test)[:, 1]

    predictions = (
        probabilities >= threshold
    ).astype(int)

    result = test.copy()

    # Keep benchmark labels separate from model decisions.
    result = result.rename(
        columns={
            "fraud": "dataset_fraud_label"
        }
    )

    result["fraud_probability"] = probabilities

    result["is_flagged"] = predictions

    result["decision_threshold"] = threshold

    result["model_version"] = MODEL_VERSION

    result.to_csv(
        PREDICTIONS_FILE,
        index=False
    )

    print(
        f"\nTest predictions saved: {PREDICTIONS_FILE}"
    )


# --------------------------------------------------
# 9. Save artifacts and metadata
# --------------------------------------------------

def save_artifacts(
    model,
    threshold_info,
    default_metrics,
    selected_metrics
):

    ARTIFACT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    joblib.dump(
        model,
        MODEL_FILE
    )

    evaluation = {
        "default_threshold": default_metrics,
        "selected_threshold": selected_metrics
    }

    metadata = {
        "model_version": MODEL_VERSION,
        "algorithm": "Logistic Regression",
        "dataset": "BankSim",
        "features": ["amount", "category"],
        "target": "fraud",
        "class_weight": "balanced",
        "training_steps": [0, TRAIN_END],
        "validation_steps": [
            TRAIN_END + 1,
            VALIDATION_END
        ],
        "testing_steps": [
            VALIDATION_END + 1,
            179
        ],
        "threshold_selection": threshold_info,
        "selected_threshold": threshold_info["threshold"],
        "final_test_results": selected_metrics
    }

    with open(
        METADATA_FILE,
        "w"
    ) as file:

        json.dump(
            metadata,
            file,
            indent=4
        )

    with open(
        EVALUATION_FILE,
        "w"
    ) as file:

        json.dump(
            evaluation,
            file,
            indent=4
        )

    print("\nMODEL ARTIFACTS SAVED")
    print(MODEL_FILE)
    print(METADATA_FILE)
    print(EVALUATION_FILE)


# --------------------------------------------------
# 10. Main execution
# --------------------------------------------------

def main():

    df = load_data()

    train, validation, test = split_data(df)

    X_train, y_train = prepare_features(train)

    X_val, y_val = prepare_features(validation)

    X_test, y_test = prepare_features(test)

    model = build_model()

    print("\nTraining model...")

    model.fit(X_train, y_train)

    print("Training completed.")

    threshold_info = select_threshold(
        model,
        X_val,
        y_val
    )

    default_metrics = evaluate(
        model,
        X_test,
        y_test,
        DEFAULT_THRESHOLD
    )

    selected_metrics = evaluate(
        model,
        X_test,
        y_test,
        threshold_info["threshold"]
    )

    print("\nFINAL TEST RESULTS")
    print(json.dumps(selected_metrics, indent=4))

    save_predictions(
        model,
        test,
        threshold_info["threshold"]
    )

    save_artifacts(
        model,
        threshold_info,
        default_metrics,
        selected_metrics
    )

    print("\nSENTINEL TRAINING PIPELINE COMPLETED")


if __name__ == "__main__":
    main()
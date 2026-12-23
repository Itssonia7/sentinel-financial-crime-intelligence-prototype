"""
SENTINEL - BankSim Data Preparation

Responsibilities:
1. Load original BankSim transactions.
2. Normalize string columns.
3. Validate transaction data.
4. Preserve fraud labels and simulation steps.
5. Save a cleaned dataset.

Original data is never modified.
"""

from pathlib import Path
import pandas as pd


# --------------------------------------------------
# 1. File locations
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

RAW_FILE = (
    PROJECT_ROOT / "data" / "raw" / "bs140513_032310.csv"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"

OUTPUT_FILE = OUTPUT_DIR / "banksim_clean.csv"


# --------------------------------------------------
# 2. Expected dataset structure
# --------------------------------------------------

EXPECTED_COLUMNS = [
    "step",
    "customer",
    "age",
    "gender",
    "zipcodeOri",
    "merchant",
    "zipMerchant",
    "category",
    "amount",
    "fraud",
]


# --------------------------------------------------
# 3. Load original data
# --------------------------------------------------

def load_transactions():

    if not RAW_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {RAW_FILE}"
        )

    print("Loading BankSim transactions...")

    return pd.read_csv(RAW_FILE)


# --------------------------------------------------
# 4. Validate dataset structure
# --------------------------------------------------

def validate_structure(df):

    missing_columns = [
        column
        for column in EXPECTED_COLUMNS
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing required columns: {missing_columns}"
        )

    if df.empty:
        raise ValueError("Dataset is empty.")


# --------------------------------------------------
# 5. Clean string columns
# --------------------------------------------------

def clean_string_columns(df):

    string_columns = df.select_dtypes(
        include=["object"]
    ).columns

    for column in string_columns:

        df[column] = (
            df[column]
            .str.strip()
            .str.strip("'")
            .str.strip()
        )

    return df


# --------------------------------------------------
# 6. Convert numerical columns
# --------------------------------------------------

def convert_numeric_columns(df):

    df["step"] = pd.to_numeric(
        df["step"],
        errors="raise"
    ).astype("int64")

    df["amount"] = pd.to_numeric(
        df["amount"],
        errors="raise"
    )

    df["fraud"] = pd.to_numeric(
        df["fraud"],
        errors="raise"
    ).astype("int64")

    return df


# --------------------------------------------------
# 7. Validate data quality
# --------------------------------------------------

def validate_data(df):

    if df.isnull().any().any():
        raise ValueError(
            "Missing values detected after cleaning."
        )

    if not set(df["fraud"].unique()).issubset({0, 1}):
        raise ValueError(
            "Fraud column contains unexpected labels."
        )

    if (df["amount"] < 0).any():
        raise ValueError(
            "Negative transaction amounts detected."
        )

    if (df["step"] < 0).any():
        raise ValueError(
            "Negative simulation steps detected."
        )

    print("Data quality checks passed.")


# --------------------------------------------------
# 8. Display preparation summary
# --------------------------------------------------

def display_summary(df):

    print("\n" + "=" * 50)
    print("BANKSIM PREPROCESSING SUMMARY")
    print("=" * 50)

    print(f"Total transactions : {len(df):,}")

    print(
        f"Unique customers   : {df['customer'].nunique():,}"
    )

    print(
        f"Unique merchants   : {df['merchant'].nunique():,}"
    )

    print(
        f"Simulation steps   : {df['step'].nunique():,}"
    )

    print("\nFraud distribution:")

    print(
        df["fraud"].value_counts().to_string()
    )

    print("\nFraud percentage:")

    print(
        (df["fraud"].value_counts(normalize=True) * 100)
        .round(3)
        .to_string()
    )


# --------------------------------------------------
# 9. Save cleaned dataset
# --------------------------------------------------

def save_dataset(df):

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    df.to_csv(
        OUTPUT_FILE,
        index=False
    )

    print(f"\nCleaned dataset saved to:\n{OUTPUT_FILE}")


# --------------------------------------------------
# 10. Main execution
# --------------------------------------------------

def main():

    print("\nSENTINEL - BANKSIM DATA PREPARATION\n")

    df = load_transactions()

    print(f"Original records: {len(df):,}")

    validate_structure(df)

    df = clean_string_columns(df)

    df = convert_numeric_columns(df)

    validate_data(df)

    display_summary(df)

    save_dataset(df)

    print("\nPREPROCESSING COMPLETED SUCCESSFULLY")


if __name__ == "__main__":
    main()
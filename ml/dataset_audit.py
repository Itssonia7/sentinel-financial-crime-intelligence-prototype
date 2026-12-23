"""
SENTINEL - BankSim Dataset Audit

Purpose:
Inspect the original BankSim datasets before preprocessing
or building machine learning models.
"""

from pathlib import Path
import pandas as pd


# --------------------------------------------------
# 1. Locate the datasets
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]

TRANSACTIONS_FILE = (
    PROJECT_ROOT / "data" / "raw" / "bs140513_032310.csv"
)

NETWORK_FILE = (
    PROJECT_ROOT / "data" / "raw" / "bsNET140513_032310.csv"
)


def load_dataset(file_path):
    """Load a CSV file and handle common errors."""

    if not file_path.exists():
        raise FileNotFoundError(
            f"Dataset not found: {file_path}"
        )

    print(f"\nLoading: {file_path.name}")

    return pd.read_csv(file_path, low_memory=False)


# --------------------------------------------------
# 2. General dataset information
# --------------------------------------------------

def inspect_dataset(df, name):

    print("\n" + "=" * 60)
    print(f"DATASET: {name}")
    print("=" * 60)

    print(f"\nTotal records : {df.shape[0]:,}")
    print(f"Total columns : {df.shape[1]}")

    print("\nCOLUMN INFORMATION")
    print("-" * 40)

    for column in df.columns:
        print(f"{column:20} {df[column].dtype}")

    print("\nMISSING VALUES")
    print("-" * 40)

    missing = df.isnull().sum()
    missing = missing[missing > 0]

    if missing.empty:
        print("No missing values found.")
    else:
        print(missing.to_string())

    print("\nDUPLICATE RECORDS")
    print("-" * 40)

    print(f"Duplicates: {df.duplicated().sum():,}")


# --------------------------------------------------
# 3. Main transaction dataset analysis
# --------------------------------------------------

def inspect_transactions(df):

    inspect_dataset(df, "BANKSIM TRANSACTIONS")

    # Identify columns without assuming exact capitalization
    columns = {
        column.lower().strip(): column
        for column in df.columns
    }

    print("\nENTITY ANALYSIS")
    print("-" * 40)

    for possible_name in [
        "customer",
        "merchant",
        "account",
        "source",
        "target"
    ]:

        column = columns.get(possible_name)

        if column:
            print(
                f"Unique {possible_name}s: "
                f"{df[column].nunique():,}"
            )

    # Transaction amount analysis
    amount_column = columns.get("amount")

    if amount_column:

        amounts = pd.to_numeric(
            df[amount_column],
            errors="coerce"
        )

        print("\nTRANSACTION AMOUNTS")
        print("-" * 40)

        print(amounts.describe().to_string())

    # Fraud label analysis
    fraud_column = columns.get("fraud")

    if fraud_column:

        print("\nFRAUD DISTRIBUTION")
        print("-" * 40)

        fraud_counts = df[fraud_column].value_counts(
            dropna=False
        )

        print(fraud_counts.to_string())

        print("\nFraud percentages:")

        percentages = df[fraud_column].value_counts(
            normalize=True,
            dropna=False
        ) * 100

        print(percentages.round(3).to_string())

    # Transaction category analysis
    category_column = columns.get("category")

    if category_column:

        print("\nTRANSACTION CATEGORIES")
        print("-" * 40)

        print(
            df[category_column]
            .value_counts()
            .head(15)
            .to_string()
        )

    # Time information
    step_column = columns.get("step")

    if step_column:

        steps = pd.to_numeric(
            df[step_column],
            errors="coerce"
        )

        print("\nTEMPORAL INFORMATION")
        print("-" * 40)

        print(f"Minimum step: {steps.min()}")
        print(f"Maximum step: {steps.max()}")
        print(f"Unique steps: {steps.nunique():,}")

    print("\nFIRST FIVE TRANSACTIONS")
    print("-" * 40)

    print(df.head().to_string(index=False))


# --------------------------------------------------
# 4. Network dataset analysis
# --------------------------------------------------

def inspect_network(df):

    inspect_dataset(df, "BANKSIM NETWORK")

    print("\nFIRST FIVE NETWORK RECORDS")
    print("-" * 40)

    print(df.head().to_string(index=False))


# --------------------------------------------------
# 5. Main execution
# --------------------------------------------------

def main():

    print("\n")
    print("=" * 60)
    print(" SENTINEL - BANKSIM DATASET AUDIT")
    print("=" * 60)

    try:

        transactions = load_dataset(TRANSACTIONS_FILE)
        network = load_dataset(NETWORK_FILE)

        inspect_transactions(transactions)

        inspect_network(network)

        print("\n")
        print("=" * 60)
        print("DATASET AUDIT COMPLETED SUCCESSFULLY")
        print("=" * 60)

    except FileNotFoundError as error:

        print(f"\nERROR: {error}")

    except pd.errors.ParserError as error:

        print(f"\nCSV PARSING ERROR: {error}")


if __name__ == "__main__":
    main()
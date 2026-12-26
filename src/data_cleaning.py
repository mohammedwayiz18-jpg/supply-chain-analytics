import pandas as pd
from pathlib import Path

# Define project paths
ROOT = Path(__file__).resolve().parents[1]

RAW_DATA = ROOT / "data/raw/DataCoSupplyChainDataset.csv"

PROCESSED_DATA = ROOT / "data/processed/cleaned_supply_chain.csv"


def clean_data():

    print("Starting data cleaning...")

    # Load original dataset
    df = pd.read_csv(RAW_DATA, encoding="latin-1")

    print("Original dataset shape:", df.shape)

    # Standardize column names
    df.columns = (
        df.columns.str.strip()
        .str.lower()
        .str.replace(r"[^a-z0-9]+", "_", regex=True)
        .str.strip("_")
    )

    print("Column names standardized.")

    # Remove unnecessary personal information
    columns_to_drop = [
        "customer_email",
        "customer_password",
        "customer_fname",
        "customer_lname",
        "customer_street"
    ]

    df = df.drop(columns=columns_to_drop, errors="ignore")

    print("Unnecessary personal information removed.")

    # Identify duplicate records for review
    print("Duplicate rows:", df.duplicated().sum())

    # Check remaining missing values
    print("\nMissing values:")

    missing = df.isnull().sum()

    print(missing[missing > 0])

    # Save intermediate cleaned dataset
    PROCESSED_DATA.parent.mkdir(
        parents=True, exist_ok=True
    )

    df.to_csv(PROCESSED_DATA, index=False)

    print("\nCurrent dataset shape:", df.shape)
    print("Initial cleaned dataset saved successfully!")
    print("File location:", PROCESSED_DATA)

    return df


if __name__ == "__main__":
    clean_data()
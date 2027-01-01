
"""
Real-Time Supply Chain Intelligence System
Machine Learning Dataset Inspection
"""

from pathlib import Path

import pandas as pd


BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


def inspect_dataset():

    print("=" * 70)
    print("SUPPLY CHAIN ML DATASET INSPECTION")
    print("=" * 70)

    csv_files = sorted(DATA_DIR.rglob("*.csv"))

    if not csv_files:

        print("No CSV datasets found.")
        return

    for file in csv_files:

        print("\n" + "=" * 70)
        print(f"Dataset: {file.relative_to(BASE_DIR)}")
        print("=" * 70)

        try:

            try:
                df = pd.read_csv(
                    file,
                    encoding="utf-8",
                    low_memory=False
                )

            except UnicodeDecodeError:
                df = pd.read_csv(
                    file,
                    encoding="latin1",
                    low_memory=False
                )

            print(f"\nTotal Rows: {len(df):,}")
            print(f"Total Columns: {len(df.columns)}")

            print("\nAVAILABLE COLUMNS:")

            for i, column in enumerate(df.columns, 1):

                print(f"{i}. {column}")

            print("\nPOTENTIAL PREDICTION TARGETS:")

            targets = [
                col for col in df.columns
                if "late" in col.lower()
                or "delivery_status" in col.lower()
                or "delivery status" in col.lower()
            ]

            if targets:

                for target in targets:

                    print(f"\nTarget: {target}")

                    print(
                        df[target]
                        .value_counts(dropna=False)
                        .head(10)
                    )

            else:

                print("No obvious delivery target found.")

            print("\nMISSING VALUES:")

            print(
                df.isnull()
                .sum()
                .sort_values(ascending=False)
                .head(10)
            )

        except Exception as error:

            print(f"Inspection failed: {error}")

    print("\n" + "=" * 70)
    print("DATASET INSPECTION COMPLETED")
    print("=" * 70)


if __name__ == "__main__":

    inspect_dataset()

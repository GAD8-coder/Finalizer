
import csv
from pathlib import Path


# Locate the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Locate the transaction dataset
DATA_FILE = BASE_DIR / "data" / "sample_transactions.csv"


def read_transactions():
    """Read transaction records from the CSV dataset."""

    with DATA_FILE.open(mode="r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)

        transactions = list(reader)

    return transactions


def main():
    transactions = read_transactions()

    print("FINALIZER - FINANCIAL TRANSACTION ANALYZER")
    print("------------------------------------------")

    print(f"Total records loaded: {len(transactions)}")
    print()

    for transaction in transactions:
        print(
            f"ID: {transaction['transaction_id']} | "
            f"Customer: {transaction['customer_id']} | "
            f"Amount: {transaction['amount']}"
        )


if __name__ == "__main__":
    main()

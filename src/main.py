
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


def validate_transaction(transaction):
    """Check whether a transaction contains all required fields."""

    errors = []

    required_fields = [
        "transaction_id",
        "customer_id",
        "amount",
        "transaction_type",
        "location",
        "timestamp",
        "status"
    ]

    for field in required_fields:
        value = transaction.get(field)

        if not isinstance(value, str) or not value.strip():
            errors.append(f"{field} is missing")

    amount_value = transaction.get("amount")

    if isinstance(amount_value, str) and amount_value.strip():
        try:
            amount = float(amount_value)

            if amount <= 0:
                errors.append("amount must be greater than zero")

        except ValueError:
            errors.append("amount must be a valid number")

    return errors
    


def main():
    transactions = read_transactions()

    for transaction in transactions:
        errors = validate_transaction(transaction)

        if errors:
            print(errors)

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
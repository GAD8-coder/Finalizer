import csv
import sqlite3
from pathlib import Path

#Path to the project directory
BASE_DIR = Path(__file__).resolve().parent.parent

#File path to the SQLite database/ file locations
DATABASE_FILE = BASE_DIR / "data" / "transactions.db"
CSV_FILE = BASE_DIR / "data" / "sample_transactions.csv"


#Database connection function
def get_connection():
    connection = sqlite3.connect(DATABASE_FILE)
    connection.row_factory = sqlite3.Row
    return connection


#Database initialization function.
def initialize_database():
    """Create the transactions table if it doesn't exist."""
    connection = get_connection()
    

    connection.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            transaction_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            amount REAL NOT NULL,
            transaction_type TEXT NOT NULL,
            location TEXT NOT NULL,
            timestamp TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def import_transactions():
    connection = get_connection()

    imported_count = 0
    rejected_records = []
    seen_transaction_ids = set()

#Get transaction ids stored already in sqlite database to avoid duplicates.
    existing_ids = {
    row["transaction_id"]
    for row in connection.execute(
        "SELECT transaction_id FROM transactions"
    )
}

    with CSV_FILE.open("r", newline="", encoding="utf-8") as csvfile:
        reader = csv.DictReader(csvfile)

        for row in reader:
            transaction_id = row["transaction_id"]
#Check for duplicates in the CSV file and existing database records.
            if transaction_id in seen_transaction_ids:
                rejected_records.append({
                    "transaction_id": transaction_id,
                    "reason": "Duplicate transaction ID in CSV file"
                })
                continue

            seen_transaction_ids.add(transaction_id)
# Checks for duplicates in the existing database records.
            if transaction_id in existing_ids:
                rejected_records.append({
                    "transaction_id": transaction_id,
                     "reason": "Transaction already exists in database"
                })
                continue

            try:
                connection.execute("""
                    INSERT INTO transactions (
                        transaction_id,
                        customer_id,
                        amount,
                        transaction_type,
                        location,
                        timestamp,
                        status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                """, (
                    row["transaction_id"],
                    row["customer_id"],
                    float(row["amount"]),
                    row["transaction_type"],
                    row["location"],
                    row["timestamp"],
                    row["status"]
                ))

                imported_count += 1

            except sqlite3.IntegrityError as error:
                rejected_records.append({
                    "transaction_id": row["transaction_id"],
                    "reason": str(error)
                })

    connection.commit()
    connection.close()

    return imported_count, rejected_records

# Fetch transactions from the database and return them as a list of dictionaries.
def fetch_transactions(
    customer_id: str = None,
    status: str = None,
    transaction_type: str = None
):
    connection = get_connection()

    try:
        query = """
            SELECT *
            FROM transactions
            WHERE 1=1
        """

        parameters = []

        if customer_id is not None:
            query += " AND customer_id = ?"
            parameters.append(customer_id)

        if status is not None:
            query += " AND status = ?"
            parameters.append(status)

        if transaction_type is not None:
            query += " AND transaction_type = ?"
            parameters.append(transaction_type)

        query += " ORDER BY timestamp"

        cursor = connection.execute(query, parameters)

        transactions = cursor.fetchall()

        return [dict(row) for row in transactions]

    finally:
        connection.close()

def insert_transaction(transaction: dict):
    connection = get_connection()

    try:
        connection.execute("""
            INSERT INTO transactions (
                transaction_id,
                customer_id,
                amount,
                transaction_type,
                location,
                timestamp,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            transaction["transaction_id"],
            transaction["customer_id"],
            transaction["amount"],
            transaction["transaction_type"],
            transaction["location"],
            transaction["timestamp"],
            transaction["status"]
        ))

        connection.commit()

    finally:
        connection.close()


def update_transaction(transaction_id: str, updates: dict):
    connection = get_connection()

    allowed_fields = {
        "customer_id",
        "amount",
        "transaction_type",
        "location",
        "timestamp",
        "status",
    }

    try:
        if not updates:
            return 0

        invalid_fields = set(updates) - allowed_fields

        if invalid_fields:
            raise ValueError(
                f"Unsupported update fields: {invalid_fields}"
            )

        fields = []
        values = []

        for field, value in updates.items():
            fields.append(f"{field} = ?")
            values.append(value)

        values.append(transaction_id)

        query = f"""
            UPDATE transactions
            SET {", ".join(fields)}
            WHERE transaction_id = ?
        """

        cursor = connection.execute(query, values)

        connection.commit()

        return cursor.rowcount

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def fetch_transaction_by_id(transaction_id: str):
    connection = get_connection()

    try:
        cursor = connection.execute(
            """
            SELECT *
            FROM transactions
            WHERE transaction_id = ?
            """,
            (transaction_id,)
        )

        transaction = cursor.fetchone()

        if transaction is None:
            return None

        return dict(transaction)

    finally:
        connection.close()
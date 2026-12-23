import sqlite3
from fastapi import FastAPI , HTTPException
from src.schemas import Transaction, TransactionUpdate
from src.database import (
    fetch_transactions,
    fetch_transaction_by_id,
    insert_transaction,
    update_transaction
)
app = FastAPI()



@app.get("/")
def home():
    return {"message": "Welcome to Finalizer API!"}

@app.get("/transactions", response_model=list[Transaction])
def get_transactions(
    customer_id: str = None,
    status: str = None,
    transaction_type: str = None
):
    transactions = fetch_transactions(
        customer_id=customer_id,
        status=status,
        transaction_type=transaction_type
    )

    return transactions


@app.post("/transactions", response_model=Transaction, status_code=201)
def create_transaction(transaction: Transaction):
    try:
        insert_transaction(transaction.model_dump())
        return transaction

    except sqlite3.IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Transaction ID already exists"
        )



@app.patch("/transactions/{transaction_id}", response_model=Transaction)
def edit_transaction(
    transaction_id: str,
    updates: TransactionUpdate
):
    updated_fields = updates.model_dump(
        mode="json",
        exclude_unset=True
    )

    if not updated_fields:
        raise HTTPException(
            status_code=400,
            detail="No update fields provided"
        )

    if any(value is None for value in updated_fields.values()):
        raise HTTPException(
            status_code=422,
            detail="Update fields cannot be null"
        )

    affected_rows = update_transaction(
        transaction_id,
        updated_fields
    )

    if affected_rows == 0:
        raise HTTPException(
            status_code=404,
            detail="Transaction not found"
        )

    return fetch_transaction_by_id(transaction_id)

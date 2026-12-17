import sqlite3
from fastapi import FastAPI , HTTPException
from src.schemas import Transaction
from src.database import fetch_transactions, insert_transaction


app = FastAPI()



@app.get("/")
def home():
    return {"message": "Welcome to Finalizer API!"}

@app.get("/transactions", response_model=list[Transaction])
def get_transactions():
    transactions = fetch_transactions()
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
from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
import models, schemas, crud
from database import engine, Base
from dependencies import get_db

app = FastAPI()

Base.metadata.create_all(bind=engine)


# Dummy current user (for simplicity)
def get_current_user():
    return {"role": "admin"}  # change role here


# Create Transaction
@app.post("/transactions/")
def create_transaction(txn: schemas.TransactionCreate,
                       db: Session = Depends(get_db),
                       user=Depends(get_current_user)):
    
    if user["role"] not in ["admin"]:
        raise HTTPException(status_code=403, detail="Not allowed")

    return crud.create_transaction(db, txn)


# Get Transactions with filters
@app.get("/transactions/")
def read_transactions(type: str = None,
                      category: str = None,
                      db: Session = Depends(get_db)):

    filters = {"type": type, "category": category}
    return crud.get_transactions(db, filters)


# Delete Transaction
@app.delete("/transactions/{txn_id}")
def delete_transaction(txn_id: int,
                       db: Session = Depends(get_db),
                       user=Depends(get_current_user)):

    if user["role"] != "admin":
        raise HTTPException(status_code=403, detail="Not allowed")

    txn = crud.delete_transaction(db, txn_id)
    if not txn:
        raise HTTPException(status_code=404, detail="Not found")

    return {"message": "Deleted"}

@app.get("/summary/")
def get_summary(db: Session = Depends(get_db)):

    txns = db.query(models.Transaction).all()

    total_income = sum(t.amount for t in txns if t.type == "income")
    total_expense = sum(t.amount for t in txns if t.type == "expense")

    return {
        "total_income": total_income,
        "total_expense": total_expense,
        "balance": total_income - total_expense
    }
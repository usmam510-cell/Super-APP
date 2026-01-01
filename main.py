from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
from models import Transaction
from database import get_db, Base, engine

Base.metadata.create_all(bind=engine)

app = FastAPI()

@app.get("/")
def home():
    return{"message":"welcome to Fastapi app"}
class RefundRequest(BaseModel):
    transaction_id: str


class TransactionCreate(BaseModel):
    transaction_id: str
    status: str
    amount: int

@app.post("/create-transaction")
def create_transaction(data: TransactionCreate, db: Session = Depends(get_db)):
    existing = db.query(Transaction).filter(Transaction.transaction_id == data.transaction_id).first()
    if existing:
        raise HTTPException(status_code=400, detail="Transaction ID already exists")

    txn = Transaction(
        transaction_id=data.transaction_id,
        status=data.status.lower(),
        amount=data.amount,
        refunded=False
    )
    db.add(txn)
    db.commit()
    db.refresh(txn)
    return txn

@app.post("/refund")
def process_refund(refund: RefundRequest, db: Session = Depends(get_db)):
    txn = db.query(Transaction).filter(Transaction.transaction_id == refund.transaction_id).first()

    if not txn:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if txn.refunded:
        raise HTTPException(status_code=400, detail="Transaction already refunded")
 
    if txn.status not in ["failed", "cancelled"]:
        raise HTTPException(status_code=400, detail="Refund not allowed for this status")

    txn.refunded = True
    db.commit()

    return {
        "message": "Refund processed successfully",
        "transaction_id": txn.transaction_id,
        "amount_refunded": txn.amount
    }
@app.get("/transactions")
def get_all_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).all()

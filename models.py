# models.py

from sqlalchemy import Column, Integer, String, Boolean
from database import Base

class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(String, unique=True, index=True)
    status = Column(String)  # "failed", "success", etc.
    amount = Column(Integer)
    refunded = Column(Boolean, default=False)

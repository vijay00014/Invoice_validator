from sqlalchemy import Boolean, Column, ForeignKey, Integer, String, Float, DateTime
from sqlalchemy.orm import relationship
from database import Base
import datetime

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    is_active = Column(Boolean, default=True)

    invoices = relationship("Invoice", back_populates="owner")

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String)
    file_path = Column(String)
    upload_date = Column(DateTime, default=datetime.datetime.utcnow)
    
    # Extracted data
    invoice_number = Column(String, nullable=True)
    date = Column(String, nullable=True)
    vendor_name = Column(String, nullable=True)
    total_amount = Column(Float, nullable=True)
    
    # ML Validation Results
    is_valid = Column(Boolean, default=True) # ML Classification
    accuracy_score = Column(Float, default=100.0)
    validation_notes = Column(String, nullable=True) # For highlighting incorrect fields
    is_validated = Column(Boolean, default=False) # Manual verification flag
    
    owner_id = Column(Integer, ForeignKey("users.id"))
    owner = relationship("User", back_populates="invoices")
    line_items = relationship("LineItem", back_populates="invoice")

class LineItem(Base):
    __tablename__ = "line_items"

    id = Column(Integer, primary_key=True, index=True)
    description = Column(String)
    quantity = Column(Float)
    unit_price = Column(Float)
    total = Column(Float)
    
    invoice_id = Column(Integer, ForeignKey("invoices.id"))
    invoice = relationship("Invoice", back_populates="line_items")

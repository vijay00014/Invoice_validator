from pydantic import BaseModel, EmailStr
from typing import List, Optional
from datetime import datetime

class LineItemBase(BaseModel):
    description: str
    quantity: float
    unit_price: float
    total: float

class LineItemCreate(LineItemBase):
    pass

class LineItem(LineItemBase):
    id: int
    invoice_id: int

    class Config:
        from_attributes = True

class InvoiceBase(BaseModel):
    invoice_number: Optional[str] = None
    date: Optional[str] = None
    vendor_name: Optional[str] = None
    total_amount: Optional[float] = None
    is_valid: bool = True
    accuracy_score: float = 100.0
    validation_notes: Optional[str] = None
    is_validated: bool = False

class InvoiceCreate(InvoiceBase):
    filename: str
    file_path: str

class InvoiceUpdate(InvoiceBase):
    line_items: Optional[List[LineItemBase]] = None

class Invoice(InvoiceBase):
    id: int
    filename: str
    upload_date: datetime
    owner_id: int
    line_items: List[LineItem] = []

    class Config:
        from_attributes = True

class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class User(UserBase):
    id: int
    is_active: bool
    invoices: List[Invoice] = []

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    email: Optional[str] = None

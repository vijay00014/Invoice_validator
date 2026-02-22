from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from datetime import timedelta
from typing import List, Optional
import shutil
import os
import uuid

import models, schemas, auth, database, ocr, validator_ml
from database import engine, get_db

models.Base.metadata.create_all(bind=engine)
ml_validator = validator_ml.InvoiceValidatorML()

app = FastAPI(title="Invoice Accuracy Validator")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = "uploads"
if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

app.mount("/uploads", StaticFiles(directory=UPLOAD_DIR), name="uploads")

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token", auto_error=False)

async def get_current_user(token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)):
    if not token:
        return None
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = auth.jwt.decode(token, auth.SECRET_KEY, algorithms=[auth.ALGORITHM])
        email: str = payload.get("sub")
        if email is None:
            return None
        token_data = schemas.TokenData(email=email)
    except auth.JWTError:
        return None
    user = db.query(models.User).filter(models.User.email == token_data.email).first()
    return user

@app.post("/register", response_model=schemas.User)
def register_user(user: schemas.UserCreate, db: Session = Depends(get_db)):
    print(f"DEBUG: Attempting to register user with email: {user.email}")
    db_user = db.query(models.User).filter(models.User.email == user.email).first()
    if db_user:
        print(f"DEBUG: User {user.email} already exists in database.")
        raise HTTPException(status_code=400, detail="Email already registered")
    hashed_password = auth.get_password_hash(user.password)
    db_user = models.User(email=user.email, hashed_password=hashed_password)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user

@app.post("/token", response_model=schemas.Token)
async def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = db.query(models.User).filter(models.User.email == form_data.username).first()
    if not user or not auth.verify_password(form_data.password, user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    access_token_expires = timedelta(minutes=auth.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = auth.create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    return {"access_token": access_token, "token_type": "bearer"}

@app.post("/upload-invoice/")
async def upload_invoice(
    file: UploadFile = File(...), 
    current_user: Optional[models.User] = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    file_extension = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
    
    # Run OCR
    extracted_data = ocr.extract_invoice_data(file_path)
    line_items_data = extracted_data.pop('line_items', [])
    
    # Run ML Validation
    validation_results = ml_validator.validate_invoice(extracted_data, line_items_data)
    
    db_invoice = models.Invoice(
        filename=file.filename,
        file_path=file_path,
        owner_id=current_user.id if current_user else None,
        **extracted_data,
        **validation_results
    )
    db.add(db_invoice)
    db.commit()
    db.refresh(db_invoice)
    
    # Save Line Items
    for item in line_items_data:
        db_item = models.LineItem(**item, invoice_id=db_invoice.id)
        db.add(db_item)
    
    db.commit()
    db.refresh(db_invoice)
    
    return db_invoice

@app.get("/invoices/", response_model=list[schemas.Invoice])
def get_invoices(current_user: models.User = Depends(get_current_user), db: Session = Depends(get_db)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required to view history")
    return db.query(models.Invoice).filter(models.Invoice.owner_id == current_user.id).all()

@app.put("/validate-invoice/{invoice_id}", response_model=schemas.Invoice)
def validate_invoice(
    invoice_id: int, 
    invoice_update: schemas.InvoiceUpdate, 
    current_user: models.User = Depends(get_current_user), 
    db: Session = Depends(get_db)
):
    db_invoice = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id, 
        models.Invoice.owner_id == current_user.id
    ).first()
    
    if not db_invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    
    update_data = invoice_update.dict(exclude_unset=True)
    line_items = update_data.pop('line_items', None)
    
    for var, value in update_data.items():
        setattr(db_invoice, var, value)
    
    if line_items is not None:
        # Delete old line items and add new ones
        db.query(models.LineItem).filter(models.LineItem.invoice_id == invoice_id).delete()
        for item in line_items:
            db_item = models.LineItem(**item, invoice_id=invoice_id)
            db.add(db_item)
    
    db_invoice.is_validated = True
    db.commit()
    db.refresh(db_invoice)
    return db_invoice

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)

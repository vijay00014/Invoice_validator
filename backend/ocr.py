import pytesseract
from PIL import Image
import re
import os
from typing import Dict, Any, List, Optional
import pandas as pd
import fitz  # PyMuPDF

def extract_from_text(text: str) -> Dict[str, Any]:
    """Common parser for text extracted via OCR, PDF, or CSV"""
    data: Dict[str, Any] = {
        "invoice_number": None,
        "date": None,
        "vendor_name": None,
        "total_amount": 0.0,
        "line_items": []
    }
    
    # Search for Invoice Number
    inv_match = re.search(r"(?i)invoice\s*(?:no|number|#)?[:\s]*([A-Z0-9-]+)", text)
    if inv_match:
        data["invoice_number"] = inv_match.group(1)
        
    # Search for Date
    date_match = re.search(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", text)
    if date_match:
        data["date"] = date_match.group(1)
        
    # Search for Total Amount
    amount_match = re.search(r"(?i)total\s*(?:amount|due)?[:\s]*[\$]?\s*(\d+[\.,]\d{2})", text)
    if amount_match:
        try:
            val = float(amount_match.group(1).replace(',', ''))
            data["total_amount"] = val
        except:
            pass
            
    # Simulated/Fallback Line Item
    total_val = data.get("total_amount", 0.0)
    if isinstance(total_val, (int, float)) and total_val > 0:
        data["line_items"] = [
            {"description": "Extracted Service", "quantity": 1.0, "unit_price": total_val, "total": total_val}
        ]
        
    # Vendor: Usually one of the first lines
    lines = [line.strip() for line in text.split('\n') if line.strip()]
    if lines:
        data["vendor_name"] = lines[0]
        
    return data

def extract_invoice_data(file_path: str) -> Dict[str, Any]:
    ext = os.path.splitext(file_path)[1].lower()
    
    try:
        if ext in ['.jpg', '.jpeg', '.png', '.webp']:
            image = Image.open(file_path)
            text = pytesseract.image_to_string(image)
            return extract_from_text(text)
            
        elif ext == '.pdf':
            doc = fitz.open(file_path)
            text = ""
            for page in doc:
                text += page.get_text()
            doc.close()
            return extract_from_text(text)
            
        elif ext == '.csv':
            df = pd.read_csv(file_path)
            text_rep = df.to_string()
            data = extract_from_text(text_rep)
            
            # Precise CSV column parsing
            cols = [c.lower() for c in df.columns]
            if 'total' in cols:
                try:
                    data['total_amount'] = float(df.iloc[0][df.columns[cols.index('total')]])
                except: pass
            if 'invoice' in cols:
                data['invoice_number'] = str(df.iloc[0][df.columns[cols.index('invoice')]])
            elif 'number' in cols:
                data['invoice_number'] = str(df.iloc[0][df.columns[cols.index('number')]])
            
            return data
            
        else:
            raise ValueError(f"Unsupported file format: {ext}")
            
    except Exception as e:
        print(f"Error extracting data from {ext}: {e}")
        return {
            "invoice_number": f"ERR_{ext.replace('.','').upper()}",
            "date": None,
            "vendor_name": "ERROR",
            "total_amount": 0.0,
            "line_items": []
        }

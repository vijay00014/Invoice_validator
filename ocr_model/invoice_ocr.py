import os
import re
import json
import logging
import pandas as pd
from PIL import Image
from datetime import datetime
from typing import Dict, List, Any, Optional

# Configure Logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

try:
    import easyocr
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    try:
        import pytesseract
        PYTESSERACT_AVAILABLE = True
    except ImportError:
        PYTESSERACT_AVAILABLE = False

class InvoiceOCRModel:
    def __init__(self, languages=['en', 'de', 'fr', 'es']):
        """
        Initialize the OCR model with multi-region support.
        :param languages: List of language codes (ISO 639-1) for EasyOCR.
        """
        self.languages = languages
        if EASYOCR_AVAILABLE:
            logger.info(f"Initializing EasyOCR with languages: {languages}")
            self.reader = easyocr.Reader(languages)
        elif PYTESSERACT_AVAILABLE:
            logger.warning("EasyOCR not found. Falling back to Pytesseract. Accuracy might be lower for non-English regions.")
        else:
            logger.error("No OCR engine found. Please install easyocr or pytesseract.")

    def extract_text(self, image_path: str) -> str:
        """Extracts raw text from an image file."""
        if not os.path.exists(image_path):
            raise FileNotFoundError(f"Image not found: {image_path}")

        try:
            if EASYOCR_AVAILABLE:
                results = self.reader.readtext(image_path, detail=0)
                return "\n".join(results)
            elif PYTESSERACT_AVAILABLE:
                return pytesseract.image_to_string(Image.open(image_path))
            else:
                return ""
        except Exception as e:
            logger.error(f"Error during OCR: {e}")
            return ""

class InvoiceParser:
    def __init__(self):
        # Multi-region patterns
        self.patterns = {
            "invoice_number": [
                r"(?i)(?:invoice|rechnung|facture|factura)\s*(?:no|number|numéro|número|#)?[:\s]*([A-Z0-9-]+)",
                r"(?i)(?:rechnungsnummer|rechnungs-nr)[:\s]*([A-Z0-9-]+)",
                r"(?i)(?:inv|re|fa)\s*[:\s]*([A-Z0-9-]+)"
            ],
            "date": [
                r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})", # 12/01/2024 or 12-01-2024
                r"(\d{4}[/-]\d{1,2}[/-]\d{1,2})", # 2024/01/12
                r"(\d{1,2}\s+(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\s+\d{2,4})" # 12 Jan 2024
            ],
            "total_amount": [
                r"(?i)(?:total|gesamt|montant|total\s*a\s*pagar|total\s*due|summe)[:\s]*[€\$£¥]?\s*([\d,^ ]+\.\d{2})",
                r"(?i)(?:total|summe|montant|total\s*due)[:\s]*([\d\.’\s]+,\d{2})", # European style 1.250,00
                r"[€\$£¥]\s*([\d,^ ]+\.\d{2})"
            ],
            "vendor_name": [
                # Usually the first non-empty line
            ]
        }

    def parse(self, text: str) -> Dict[str, Any]:
        data = {
            "invoice_number": None,
            "date": None,
            "total_amount": 0.0,
            "vendor_name": None,
            "confidence_scores": {}
        }

        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # 1. Vendor Name (Heuristic: usually first line)
        if lines:
            data["vendor_name"] = lines[0]

        # 2. Extract Fields using Patterns
        for field, patterns in self.patterns.items():
            if field == "vendor_name": continue
            for pattern in patterns:
                match = re.search(pattern, text)
                if match:
                    val = match.group(1)
                    if field == "total_amount":
                        try:
                            # Clean up numeric strings (handle 1.250,00 vs 1,250.00)
                            clean_val = val.replace(' ', '').replace('$', '').replace('€', '').replace('£', '')
                            if ',' in clean_val and '.' in clean_val:
                                if clean_val.find(',') < clean_val.find('.'):
                                    clean_val = clean_val.replace(',', '')
                                else:
                                    clean_val = clean_val.replace('.', '').replace(',', '.')
                            elif ',' in clean_val:
                                # Check if it's decimal comma or thousand separator
                                if len(clean_val.split(',')[-1]) == 2:
                                    clean_val = clean_val.replace(',', '.')
                                else:
                                    clean_val = clean_val.replace(',', '')
                            data[field] = float(clean_val)
                        except:
                            continue
                    else:
                        data[field] = val
                    break # Found one match for this field

        return data

class AccuracyReporter:
    def calculate_accuracy(self, data: Dict[str, Any], raw_text: str) -> Dict[str, Any]:
        """
        Heuristic-based accuracy reporter.
        In a real scenario, this would compare against ground truth.
        """
        score = 0
        max_score = 100
        checks = []

        # Check 1: Vendor Name presence
        if data.get('vendor_name'):
            score += 20
            checks.append("Vendor detected")
        else:
            checks.append("Vendor missing")

        # Check 2: Invoice Number presence
        if data.get('invoice_number'):
            score += 25
            checks.append("Invoice number detected")
        else:
            checks.append("Invoice number missing")

        # Check 3: Date presence
        if data.get('date'):
            score += 25
            checks.append("Date detected")
        else:
            checks.append("Date missing")

        # Check 4: Total Amount presence and validity
        if data.get('total_amount') and data['total_amount'] > 0:
            score += 30
            checks.append("Total amount detected")
        else:
            checks.append("Total amount missing or zero")

        # Check 5: Text Quality (Low level check)
        text_length = len(raw_text)
        if text_length < 50:
            score = max(0, score - 20)
            checks.append("Warning: Extracted text is dangerously short")

        return {
            "accuracy_percentage": score,
            "status": "High" if score >= 80 else "Medium" if score >= 50 else "Low",
            "validation_details": checks
        }

def run_analysis(input_dir: str, output_file: str):
    ocr_model = InvoiceOCRModel()
    parser = InvoiceParser()
    reporter = AccuracyReporter()

    results = []

    if not os.path.exists(input_dir):
        logger.warning(f"Input directory {input_dir} does not exist. Creating it.")
        os.makedirs(input_dir)
        print(f"Please place your invoice images (jpg, png) or PDFs in '{input_dir}' and run again.")
        return

    files = [f for f in os.listdir(input_dir) if f.lower().endswith(('.png', '.jpg', '.jpeg', '.pdf'))]
    
    if not files:
        print(f"No files found in {input_dir}. Please add some sample invoices.")
        return

    print(f"--- Processing {len(files)} Invoices ---")
    
    for filename in files:
        file_path = os.path.join(input_dir, filename)
        logger.info(f"Processing: {filename}")
        
        try:
            raw_text = ocr_model.extract_text(file_path)
            data = parser.parse(raw_text)
            accuracy = reporter.calculate_accuracy(data, raw_text)
            
            report_entry = {
                "file": filename,
                "data": data,
                "accuracy": accuracy,
                "processed_at": datetime.now().isoformat()
            }
            results.append(report_entry)
            
            print(f"File: {filename} | Accuracy: {accuracy['accuracy_percentage']}% | Total: {data['total_amount']}")
            
        except Exception as e:
            logger.error(f"Failed to process {filename}: {e}")

    # Generate Report
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)
    
    print(f"\n--- Analysis Complete ---")
    print(f"Report saved to: {output_file}")
    
    # Simple aggregations
    if results:
        df = pd.json_normalize(results)
        avg_acc = df['accuracy.accuracy_percentage'].mean()
        print(f"Average Invoice Accuracy: {avg_acc:.2f}%")

if __name__ == "__main__":
    # Configure paths
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    INPUT_FOLDER = os.path.join(BASE_DIR, "samples")
    REPORT_FILE = os.path.join(BASE_DIR, "invoice_report.json")

    run_analysis(INPUT_FOLDER, REPORT_FILE)

import pytesseract
import re
import pandas as pd
from PIL import Image

class InvoiceExtractor:
    def __init__(self, tesseract_cmd=None):
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extract_text(self, processed_image):
        return pytesseract.image_to_string(processed_image)

    def parse_data(self, text):
        data = {
            "invoice_number": self._find_match(r"(?i)(?:invoice|inv|renung|rechnung)\s*(?:no|num|#)?[:\s]*([A-Z0-9-]+)", text),
            "date": self._find_match(r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4}|\d{4}[/-]\d{1,2}[/-]\d{1,2})", text),
            "vendor_name": self._extract_vendor(text),
            "gst_number": self._find_match(r"\b\d{2}[A-Z]{5}\d{4}[A-Z]{1}[A-Z\d]{1}[Z]{1}[A-Z\d]{1}\b", text), # Indian GST format
            "tax_amount": self._parse_amount(r"(?i)(?:tax|gst|vat|igst|cgst)\s*(?:amount)?[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", text),
            "total_amount": self._parse_amount(r"(?i)(?:total|grand\s*total|summe|amount\s*due)[:\s]*[\$€£]?\s*([\d,]+\.\d{2})", text),
            "items": self._extract_items(text)
        }
        return data

    def _find_match(self, pattern, text):
        match = re.search(pattern, text)
        return match.group(1).strip() if match else None

    def _parse_amount(self, pattern, text):
        match = re.search(pattern, text)
        if match:
            try:
                return float(match.group(1).replace(',', ''))
            except:
                return 0.0
        return 0.0

    def _extract_vendor(self, text):
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        return lines[0] if lines else None

    def _extract_items(self, text):
        # Basic heuristic for item extraction - look for lines with prices
        items = []
        lines = text.split('\n')
        for line in lines:
            if re.search(r"\d+\.\d{2}", line) and len(line.split()) > 2:
                items.append(line.strip())
        return "; ".join(items[:5]) # Return first 5 items as a string

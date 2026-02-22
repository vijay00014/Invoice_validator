# Multi-Region Invoice OCR Model

This is a standalone Python-based OCR model designed to analyze and report on invoices from different regions (supporting English, German, French, Spanish, etc.).

## Features
- **Multi-Region Support**: Uses EasyOCR with multi-language models.
- **Automated Parsing**: Extracts Invoice Number, Date, Vendor Name, and Total Amount.
- **Accuracy Reporting**: Provides a heuristic-based accuracy score for each processed invoice.
- **Batch Processing**: Processes all images and PDFs in the `samples/` directory.
- **Detailed JSON Reports**: Generates a comprehensive report of all extractions.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
   *Note: If you don't have a GPU, EasyOCR will use CPU. For Tesseract fallback, ensuring `tesseract` binary is installed on your system.*

## How to Use

1. Place your invoice files (images or PDFs) in the `samples/` directory.
2. Run the analysis script:
   ```bash
   python invoice_ocr.py
   ```
3. View the results in `invoice_report.json` and the console summary.

## Accuracy Metrics
The model reports accuracy based on the detection of key fields:
- Vendor Name (20%)
- Invoice Number (25%)
- Date (25%)
- Total Amount (30%)
- Bonus: Text density checks.

## Project Structure
- `invoice_ocr.py`: Main execution script.
- `samples/`: Directory for input invoices.
- `invoice_report.json`: Generated analysis report.
- `requirements.txt`: Python dependencies.

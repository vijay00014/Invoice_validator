# Invoice Accuracy Validator Project

This project implements a complete system to extract data from invoices using Tesseract OCR and validate the extraction accuracy against ground truth data.

## Project Structure
- `src/`: Core Python modules
  - `app.py`: Streamlit UI
  - `preprocessor.py`: OpenCV image enhancement
  - `extractor.py`: Tesseract extraction & Regex parsing
  - `validator.py`: Accuracy metrics calculation
- `data/`: Input and ground truth storage
- `requirements.txt`: Python dependencies

## Setup Instructions

1.  **Install Tesseract OCR**:
    Download and install Tesseract from [UB Mannheim](https://github.com/UB-Mannheim/tesseract/wiki).
    *Note the installation path (usually `C:\Program Files\Tesseract-OCR\tesseract.exe`).*

2.  **Install Python Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run the Application**:
    ```bash
    cd src
    streamlit run app.py
    ```

## How to Validate
1.  **Upload an Invoice**: Provide a JPG, PNG, or PDF of an invoice.
2.  **Upload Ground Truth**: Upload a JSON or CSV file containing the "correct" data (see `data/ground_truth/sample_gt.json` for format).
3.  **Process**: Click "Process & Validate" to see the extracted results and accuracy dashboard.
4.  **Export**: Download the detailed validation report as a CSV.

## Accuracy Metrics Used
- **Field Match**: Binary check (Exact match or within $0.01 tolerance for amounts).
- **Levenshtein Similarity**: Measures character-level similarity between expected and actual text.
- **Document Score**: Percentage of fields correctly extracted.

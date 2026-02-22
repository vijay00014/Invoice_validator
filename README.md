# Invoice Accuracy Validator (YellowInv)

A premium web application to validate the accuracy of data extracted from invoices using OCR and Machine Learning.

## Features
- **User Authentication**: Secure login and registration.
- **Invoice Storage**: Store and manage your invoices in one place.
- **OCR Extraction**: Automatically extract Invoice Number, Date, Vendor Name, and Total Amount.
- **Accuracy Validation**: Side-by-side view to compare extracted data with the original invoice and correct any errors.
- **Premium Design**: Sleek Yellow and Black theme with modern typography and glassmorphism.

## Tech Stack
- **Frontend**: React + Vite
- **Backend**: Python + FastAPI
- **Database**: SQLite (SQLAlchemy)
- **OCR**: Pytesseract (Tesseract OCR)

## Setup Instructions

### Prerequisites
- Node.js & npm
- Python 3.8+
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract) installed on your system.

### Backend Setup
1. Navigate to the `backend` directory.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the server:
   ```bash
   python main.py
   ```

### Frontend Setup
1. Navigate to the `frontend` directory.
2. Install dependencies:
   ```bash
   npm install
   ```
3. Run the development server:
   ```bash
   npm run dev
   ```

## Usage
1. Register a new account.
2. Upload an invoice image (PNG, JPG).
3. Click on the invoice in your dashboard to view extracted data.
4. Correct any errors and click "Confirm & Validate".

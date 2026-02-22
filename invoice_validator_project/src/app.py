import streamlit as st
import pandas as pd
import os
import json
import time
from PIL import Image
from preprocessor import ImagePreprocessor
from extractor import InvoiceExtractor
from validator import ValidationEngine

# Set up page
st.set_page_config(page_title="Invoice OCR Validator", layout="wide")

st.title("📑 Validating Accuracy of Data Extracted from Invoices")
st.markdown("""
Extract data from invoices using OCR and validate extraction accuracy against ground truth.
""")

# Initialize modules
preprocessor = ImagePreprocessor()
extractor = InvoiceExtractor()
validator = ValidationEngine()

# Sidebar for configuration
st.sidebar.header("Settings")
tesseract_path = st.sidebar.text_input("Tesseract Path", r"C:\Program Files\Tesseract-OCR\tesseract.exe")

# File Upload
col1, col2 = st.columns([1, 1])

with col1:
    st.header("1. Upload Invoice")
    uploaded_file = st.file_uploader("Choose an invoice image...", type=["jpg", "png", "jpeg", "pdf"])
    
    st.header("2. Upload Ground Truth (Optional)")
    gt_file = st.file_uploader("Upload expected JSON/CSV...", type=["json", "csv"])

if uploaded_file:
    # Save temp file
    temp_path = os.path.join("data", "invoices", uploaded_file.name)
    with open(temp_path, "wb") as f:
        f.write(uploaded_file.getbuffer())

    with col2:
        st.header("Preview")
        st.image(uploaded_file, caption="Uploaded Invoice", use_container_width=True)

    if st.button("🚀 Process & Validate"):
        start_time = time.time()
        
        with st.status("Extracting data..."):
            # Step 1: Preprocess
            processed_img = preprocessor.preprocess(temp_path)
            
            # Step 2: OCR & Extract
            raw_text = extractor.extract_text(processed_img)
            extracted_data = extractor.parse_data(raw_text)
            
            end_time = time.time()
            processing_time = end_time - start_time

        st.success(f"Processing complete in {processing_time:.2f} seconds")

        # Display Extracted Data
        st.header("📊 Extracted Results")
        res_df = pd.DataFrame([extracted_data]).T.rename(columns={0: "Extracted Value"})
        st.table(res_df)

        # Validation Logic
        if gt_file:
            st.header("🎯 Accuracy Analysis")
            # Load Ground Truth
            try:
                if gt_file.name.endswith('.json'):
                    ground_truth = json.load(gt_file)
                else:
                    gt_df = pd.read_csv(gt_file)
                    ground_truth = gt_df.to_dict('records')[0]

                # Run Validation
                metrics = validator.calculate_metrics(extracted_data, ground_truth)
                
                # Metrics Dashboard
                m_col1, m_col2, m_col3 = st.columns(3)
                m_col1.metric("Overall Accuracy", f"{metrics['document_score']:.1f}%")
                m_col2.metric("Fields Correct", sum(1 for f in metrics['field_results'].values() if f['is_correct']))
                m_col3.metric("Avg Similarity", f"{sum(f['similarity'] for f in metrics['field_results'].values())/len(metrics['field_results']):.2%}")

                # Detailed Field Comparison
                st.subheader("Field-Level Comparison")
                details = []
                for field, data in metrics['field_results'].items():
                    details.append({
                        "Field": field,
                        "Expected": data['expected'],
                        "Actual": data['actual'],
                        "Similarity": f"{data['similarity']:.2%}",
                        "Match": "✅" if data['is_correct'] else "❌"
                    })
                st.dataframe(pd.DataFrame(details), use_container_width=True)

                # Export Report
                report_df = pd.DataFrame(details)
                csv = report_df.to_csv(index=False).encode('utf-8')
                st.download_button(
                    "📥 Download Validation Report (CSV)",
                    csv,
                    "validation_report.csv",
                    "text/csv",
                    key='download-csv'
                )

            except Exception as e:
                st.error(f"Error reading ground truth: {e}")
        else:
            st.info("💡 Upload Ground Truth data to see accuracy scores.")

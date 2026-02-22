import joblib
import os
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
import numpy as np

MODEL_PATH = "invoice_classifier.joblib"

class InvoiceValidatorML:
    def __init__(self):
        self.model = self._load_or_train_model()

    def _load_or_train_model(self):
        if os.path.exists(MODEL_PATH):
            try:
                return joblib.load(MODEL_PATH)
            except:
                pass
        
        # Dummy training data: [has_inv_no, has_date, has_vendor, total_matches_sum]
        # 1 = Yes, 0 = No
        X = np.array([
            [1, 1, 1, 1], # Valid
            [1, 1, 1, 1], # Valid
            [0, 1, 1, 1], # Invalid (missing inv no)
            [1, 0, 1, 1], # Invalid (missing date)
            [1, 1, 0, 1], # Invalid (missing vendor)
            [1, 1, 1, 0], # Invalid (total mismatch)
        ])
        y = np.array([1, 1, 0, 0, 0, 0])
        
        model = RandomForestClassifier(n_estimators=10)
        model.fit(X, y)
        joblib.dump(model, MODEL_PATH)
        return model

    def validate_invoice(self, data, line_items):
        # 1. Calculation Check
        calculated_total = sum(item['total'] for item in line_items) if line_items else (data.get('total_amount') or 0)
        total_mismatch = abs(calculated_total - (data.get('total_amount') or 0)) > 0.01
        
        # 2. Features for ML Classification
        features = np.array([[
            1 if data.get('invoice_number') else 0,
            1 if data.get('date') else 0,
            1 if data.get('vendor_name') else 0,
            0 if total_mismatch else 1
        ]])
        
        # 3. Predict Classification
        try:
            prediction = self.model.predict(features)[0]
            is_valid = bool(prediction)
        except:
            is_valid = False
        
        # 4. Calculate Accuracy Percentage (Heuristic)
        points = 0
        max_points = 5
        if data.get('invoice_number'): points += 1
        if data.get('date'): points += 1
        if data.get('vendor_name'): points += 1
        if not total_mismatch: points += 2
        
        accuracy = (points / max_points) * 100
        
        # 5. Highlight incorrect fields
        notes = []
        if not data.get('invoice_number'): notes.append("Missing Invoice Number")
        if not data.get('date'): notes.append("Missing Date")
        if not data.get('vendor_name'): notes.append("Missing Vendor Name")
        if total_mismatch: notes.append(f"Total Amount Mismatch: Extracted ${data.get('total_amount', 0)}, Calculated ${calculated_total}")
        
        return {
            "is_valid": is_valid,
            "accuracy_score": accuracy,
            "validation_notes": "; ".join(notes) if notes else "All fields verified."
        }

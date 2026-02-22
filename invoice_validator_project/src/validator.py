import Levenshtein
import pandas as pd
import numpy as np

class ValidationEngine:
    def calculate_metrics(self, extracted_data, ground_truth):
        """
        ground_truth: dict with same keys as extracted_data
        """
        results = {}
        correct_fields = 0
        total_fields = len(ground_truth)

        for field, expected_val in ground_truth.items():
            actual_val = extracted_data.get(field)
            
            # Character-level similarity
            similarity = self._get_similarity(str(actual_val), str(expected_val))
            
            # Field-level accuracy (binary)
            # For amounts, use a tolerance
            if isinstance(expected_val, (int, float)):
                is_correct = abs(float(actual_val or 0) - float(expected_val)) < 0.01
            else:
                is_correct = str(actual_val).strip().lower() == str(expected_val).strip().lower()

            if is_correct:
                correct_fields += 1

            results[field] = {
                "expected": expected_val,
                "actual": actual_val,
                "is_correct": is_correct,
                "similarity": similarity
            }

        doc_accuracy = (correct_fields / total_fields) * 100
        
        return {
            "field_results": results,
            "document_score": doc_accuracy
        }

    def _get_similarity(self, s1, s2):
        if not s1 or not s2: return 0.0
        return Levenshtein.ratio(s1, s2)

    def aggregate_report(self, all_results):
        df = pd.DataFrame(all_results)
        summary = {
            "total_processed": len(all_results),
            "avg_accuracy": df['accuracy'].mean(),
            "field_precision": {}, # Placeholder for more complex aggregation
        }
        return summary

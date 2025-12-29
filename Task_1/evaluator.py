from typing import Dict, Any, Optional, List
from schemas import Invoice, LineItems
from pydantic import ValidationError
import math

def safe_float_compare(val1: Optional[float], val2: Optional[float], tolerance: float = 0.01) -> bool:
    """Compares two optional float values with a given tolerance."""
    if val1 is None and val2 is None:
        return True
    if val1 is None or val2 is None:
        return False
    try:
        return math.isclose(float(val1), float(val2), abs_tol=tolerance)
    except (ValueError, TypeError):
        return False

def evaluate_line_items(predicted_items: List[LineItems], ground_truth_items: List[LineItems]) -> Dict[str, Any]:
    """
    Evaluates the accuracy of extracted line items.
    """
    num_gt_items = len(ground_truth_items)
    num_pred_items = len(predicted_items)

    matched_gt_indices = set()
    matched_pred_indices = set()
    
    correct_matches = 0

    for i, pred_item in enumerate(predicted_items):
        for j, gt_item in enumerate(ground_truth_items):
            if j in matched_gt_indices:
                continue
            
            # Safe string comparison for names
            name_pred = str(pred_item.name).strip().lower() if pred_item.name else ""
            name_gt = str(gt_item.name).strip().lower() if gt_item.name else ""
            
            name_match = (name_pred == name_gt)
            qty_match = safe_float_compare(pred_item.quantity, gt_item.quantity)
            price_match = safe_float_compare(pred_item.price, gt_item.price)

            if name_match and qty_match and price_match:
                correct_matches += 1
                matched_gt_indices.add(j)
                matched_pred_indices.add(i)
                break 

    precision = correct_matches / num_pred_items if num_pred_items > 0 else (1.0 if num_gt_items == 0 else 0.0)
    recall = correct_matches / num_gt_items if num_gt_items > 0 else 1.0
    f1_score = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0.0

    return {
        "count_gt": num_gt_items,
        "count_predicted": num_pred_items,
        "count_correct_matches": correct_matches,
        "precision": precision,
        "recall": recall,
        "f1_score": f1_score,
        "length_match": num_gt_items == num_pred_items
    }

def evaluate_invoice_extraction(predicted: Any, ground_truth: Invoice) -> Dict[str, Any]:
    """
    Compares a predicted Invoice object (or raw dict) with the ground truth.
    Handles ValidationErrors gracefully without crashing.
    """
    results = {
        "valid_json": predicted is not None,
        "valid_pydantic": False,
        "vendor_match": False,
        "subtotal_match": False,
        "tax_match": False,
        "total_match": False,
        "line_items_eval": {
            "count_gt": len(ground_truth.line_items),
            "count_predicted": 0,
            "count_correct_matches": 0,
            "precision": 0.0,
            "recall": 0.0,
            "f1_score": 0.0,
            "length_match": False
        },
    }

    if not predicted:
        return results

    # Attempt to convert/validate the prediction into a Pydantic Model
    predicted_obj = None
    
    try:
        if isinstance(predicted, dict):
            # Try to force the dictionary into our Invoice schema
            predicted_obj = Invoice.model_validate(predicted)
        else:
            # It's already an Invoice object (or compatible)
            predicted_obj = predicted
            
        # If we reach here, validation was successful
        results["valid_pydantic"] = True

    except ValidationError as e:
        # If the keys are wrong (e.g. 'item_id' instead of 'name'), we catch it here.
        # We print a small warning but DO NOT crash.
        error_msg = e.errors()[0]['msg'] if e.errors() else "Unknown validation error"
        print(f"    [Eval Warning] Schema Mismatch: {error_msg}")
        return results # Return early with valid_pydantic=False

    except Exception as e:
        print(f"    [Eval Error] Unexpected error: {e}")
        return results

    # --- Proceed with comparison only if validation passed ---

    # Vendor Name
    val_pred = predicted_obj.vendor_name
    val_gt = ground_truth.vendor_name
    
    if val_gt and val_pred:
        results["vendor_match"] = (val_gt.strip().lower() == val_pred.strip().lower())
    elif val_gt is None and val_pred is None:
        results["vendor_match"] = True 

    # Numerical Fields
    results["subtotal_match"] = safe_float_compare(predicted_obj.subtotal, ground_truth.subtotal)
    results["tax_match"] = safe_float_compare(predicted_obj.tax_amount, ground_truth.tax_amount)
    results["total_match"] = safe_float_compare(predicted_obj.total_amount, ground_truth.total_amount)

    # Line Items
    predicted_line_items = predicted_obj.line_items if predicted_obj.line_items else []
    gt_line_items = ground_truth.line_items if ground_truth.line_items else []
    
    results["line_items_eval"] = evaluate_line_items(predicted_line_items, gt_line_items)

    return results
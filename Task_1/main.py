import pandas as pd
from tqdm import tqdm
import time

from config import NUM_OF_INVOICES_TO_TEST
from data_loader import  load_local_images,get_ground_truth
from gpt_caller import (
    call_gpt_single_step_no_schema,
    call_gpt_single_step_with_schema,
    call_gpt_multi_step_ocr,
    call_gpt_multi_step_parse_text_no_schema,
    call_gpt_multi_step_parse_text_with_schema
)
from evaluator import evaluate_invoice_extraction
from schemas import Invoice

def run_experiments():
    """
    Main function to run all invoice parsing experiments and compare results.
    """
    invoice_samples = load_local_images()
    
    # We map SROIE IDs to a simplified 'index' for the ground truth lookup
    # and to ensure we have ground truths for exactly the samples we load.
    # For this demo, let's just use the SROIE `id` directly if it's available.
    
    results = []

    methods = {
        "Single-step (No Schema)": call_gpt_single_step_no_schema,
        "Single-step (With Schema)": call_gpt_single_step_with_schema,
        # Multi-step methods are handled separately due to their two-phase nature
    }

    print(f"\nRunning experiments on {NUM_OF_INVOICES_TO_TEST} invoices...")

    for i, sample in tqdm(enumerate(invoice_samples), total=len(invoice_samples), desc="Processing invoices"):
        invoice_id = sample["id"]
        image = sample["image"]
        
        # Get ground truth for this specific invoice
        # NOTE: Make sure your `data_loader.get_ground_truth` has entries for these `invoice_id`s
        ground_truth = get_ground_truth(invoice_id)
        if not ground_truth:
            print(f"Skipping invoice {invoice_id} due to missing ground truth.")
            continue

        print(f"\n--- Invoice ID: {invoice_id} ---")
        
        # --- Run Single-Step Methods ---
        for method_name, func in methods.items():
            print(f"  Running: {method_name}")
            predicted_output = func(image)
            
            evaluation = evaluate_invoice_extraction(predicted_output, ground_truth)
            results.append({
                "invoice_id": invoice_id,
                "method": method_name,
                "predicted_output": predicted_output.model_dump() if isinstance(predicted_output, Invoice) else predicted_output,
                "ground_truth": ground_truth.model_dump(),
                **evaluation
            })
            time.sleep(1) # Be nice to the API

        # --- Run Multi-Step Methods ---
        print("  Running Multi-step OCR...")
        raw_text_content = call_gpt_multi_step_ocr(image)
        time.sleep(1)
        
        if raw_text_content:
            print("  Running: Multi-step (No Schema)")
            predicted_output_ms_no_schema = call_gpt_multi_step_parse_text_no_schema(raw_text_content)
            evaluation_ms_no_schema = evaluate_invoice_extraction(predicted_output_ms_no_schema, ground_truth)
            results.append({
                "invoice_id": invoice_id,
                "method": "Multi-step (No Schema)",
                "predicted_output": predicted_output_ms_no_schema.model_dump() if isinstance(predicted_output_ms_no_schema, Invoice) else predicted_output_ms_no_schema,
                "ground_truth": ground_truth.model_dump(),
                **evaluation_ms_no_schema
            })
            time.sleep(1)

            print("  Running: Multi-step (With Schema)")
            predicted_output_ms_with_schema = call_gpt_multi_step_parse_text_with_schema(raw_text_content)
            evaluation_ms_with_schema = evaluate_invoice_extraction(predicted_output_ms_with_schema, ground_truth)
            results.append({
                "invoice_id": invoice_id,
                "method": "Multi-step (With Schema)",
                "predicted_output": predicted_output_ms_with_schema.model_dump() if isinstance(predicted_output_ms_with_schema, Invoice) else predicted_output_ms_with_schema,
                "ground_truth": ground_truth.model_dump(),
                **evaluation_ms_with_schema
            })
            time.sleep(1)
        else:
            print(f"  OCR failed for invoice {invoice_id}. Skipping multi-step parsing.")
            # Append empty results for failed multi-step to keep dataframe consistent
            for method_name in ["Multi-step (No Schema)", "Multi-step (With Schema)"]:
                results.append({
                    "invoice_id": invoice_id,
                    "method": method_name,
                    "predicted_output": None,
                    "ground_truth": ground_truth.model_dump(),
                    "valid_json": False, "valid_pydantic": False,
                    "vendor_match": False, "subtotal_match": False, "tax_match": False, "total_match": False,
                    "line_items_eval": {
                        "count_gt": len(ground_truth.line_items), "count_predicted": 0,
                        "count_correct_matches": 0, "precision": 0.0, "recall": 0.0, "f1_score": 0.0, "length_match": False
                    },
                })


    df_results = pd.DataFrame(results)

    # --- Summarize Results ---
    print("\n--- Overall Results Summary ---")
    
    summary_df = df_results.groupby("method").agg(
        num_invoices=('invoice_id', 'nunique'),
        json_parse_success_rate=('valid_json', lambda x: x.sum() / len(x)),
        pydantic_validation_success_rate=('valid_pydantic', lambda x: x.sum() / len(x)),
        vendor_match_rate=('vendor_match', lambda x: x.sum() / len(x)),
        subtotal_match_rate=('subtotal_match', lambda x: x.sum() / len(x)),
        tax_match_rate=('tax_match', lambda x: x.sum() / len(x)),
        total_match_rate=('total_match', lambda x: x.sum() / len(x)),
        line_item_f1_score=('line_items_eval', lambda x: pd.Series([item['f1_score'] for item in x]).mean()),
        line_item_precision=('line_items_eval', lambda x: pd.Series([item['precision'] for item in x]).mean()),
        line_item_recall=('line_items_eval', lambda x: pd.Series([item['recall'] for item in x]).mean()),
    ).reset_index()

    print(summary_df.to_string())

    print("\n--- Detailed Results (First 5 rows) ---")
    print(df_results.head().to_string())
    
    # Optionally save full results to CSV
    # df_results.to_csv("invoice_parsing_results.csv", index=False)
    # print("\nFull results saved to invoice_parsing_results.csv")

if __name__ == "__main__":
    run_experiments()
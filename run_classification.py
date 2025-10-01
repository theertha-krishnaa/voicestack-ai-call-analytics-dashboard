#run_classification.py

import pandas as pd
import os
from data_preprocessing import load_and_preprocess
from qualitative_metrics import classify_dataset

# --- Configuration ---
# This script now reads the .xlsx file directly
RAW_DATA_FILE = "Assignment Dataset  .xlsx"
CLEANED_DATA_FILE = "Cleaned Assignment Dataset.csv" # Intermediate file for the next step
CLASSIFIED_OUTPUT_FILE = "classified_calls_detailed.csv" # Final output for the dashboard
SAMPLE_SIZE = 200  # Set to an integer for testing, or None for the full dataset

def run_full_classification():
    """
    This is a two-step process to prepare data for the dashboard.
    1. It runs your data_preprocessing script on the raw Excel file.
    2. It saves the cleaned data to a CSV, which your qualitative_metrics script expects.
    3. It then runs your qualitative_metrics script to perform the AI analysis.
    """
    # Step 1: Preprocess the raw .xlsx data
    print(f"STEP 1: Loading and preprocessing '{RAW_DATA_FILE}'...")
    if not os.path.exists(RAW_DATA_FILE):
        print(f"❌ Error: Raw data file not found at '{RAW_DATA_FILE}'. Please place it in the `carestack` directory.")
        return
        
    df = load_and_preprocess(RAW_DATA_FILE)
    if df.empty:
        print("❌ Preprocessing failed. Exiting.")
        return
    
    # Save the cleaned file with the exact name your qualitative script expects
    df.to_csv(CLEANED_DATA_FILE, index=False)
    print(f"✅ Cleaned data saved to '{CLEANED_DATA_FILE}'.")

    # Step 2: Run your original classification script on the newly created CSV
    print(f"\nSTEP 2: Analyzing call transcripts with AI...")
    classify_dataset(input_file=CLEANED_DATA_FILE, output_file=CLASSIFIED_OUTPUT_FILE, sample_size=SAMPLE_SIZE)
    
    print("\n✅ Success! The classification process is complete.")
    print(f"--> Enriched dataset saved to '{CLASSIFIED_OUTPUT_FILE}'")
    print("--> You can now run the Streamlit dashboard: streamlit run carestack/app.py")

if __name__ == "__main__":
    print("🚀 Starting the one-time call transcript analysis process.")
    if not os.environ.get("GROQ_API_KEY"):
        print("\n" + "="*60)
        print("🚨 ERROR: GROQ_API_KEY environment variable not set! 🚨")
        print("Please get a key from https://console.groq.com/keys and set it.")
        print("Example (Windows):   set GROQ_API_KEY=your-key-here")
        print("="*60 + "\n")
    else:
        run_full_classification()


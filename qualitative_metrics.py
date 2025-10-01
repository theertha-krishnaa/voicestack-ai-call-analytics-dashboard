#qualitative_metrics.py
import pandas as pd
from groq import Groq
import json
import os
import time

# --- Configuration ---
INPUT_DATA = "Cleaned Assignment Dataset.csv"   
CLASSIFIED_DATA = "classified_calls_detailed.csv"

# 🔑 Groq API Key (must be set in environment variables)
API_KEY = os.environ.get("GROQ_API_KEY")
if not API_KEY:
    raise ValueError("❌ Missing GROQ_API_KEY. Please set it using: export GROQ_API_KEY=your_key")

# --- Groq Client Initialization ---
client = Groq(api_key=API_KEY)


def get_call_analysis(transcript: str, retries: int = 3, delay: float = 2.0) -> dict:
    """
    Uses Groq LLM to analyze a call transcript and return a structured JSON object.
    Retries on failure.
    """
    error_result = {
        "summary": "Error during analysis",
        "intent": "other",
        "booking_confirmed": False,
        "appointment_datetime": None,
        "insurance_mentioned": False,
        "sentiment": "neutral",
        "action_required": "needs_manual_review",
        "confidence": 0.0,
    }

    if not isinstance(transcript, str) or not transcript.strip():
        return {**error_result, "summary": "No transcript provided"}

    prompt = f"""
    You are analyzing call transcripts for a dental clinic.
    Return ONLY a valid JSON object with this schema:
    - "summary": string (1–2 sentence call summary)
    - "intent": one of ["booking","cancellation","billing","insurance","clinical","voicemail","other"]
    - "booking_confirmed": boolean
    - "appointment_datetime": string in "YYYY-MM-DD HH:MM" or null
    - "insurance_mentioned": boolean
    - "sentiment": one of ["positive","neutral","negative"]
    - "action_required": string or null
    - "confidence": number between 0.0 and 1.0

    Transcript:
    ---
    {transcript}
    ---
    """

    for attempt in range(1, retries + 1):
        try:
            response = client.chat.completions.create(
                model="llama-3.1-8b-instant",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.1,
                max_tokens=350,
                response_format={"type": "json_object"},  # enforce JSON output
            )
            analysis_data = json.loads(response.choices[0].message.content)

            return {
                "summary": analysis_data.get("summary", ""),
                "intent": analysis_data.get("intent", "other"),
                "booking_confirmed": analysis_data.get("booking_confirmed", False),
                "appointment_datetime": analysis_data.get("appointment_datetime"),
                "insurance_mentioned": analysis_data.get("insurance_mentioned", False),
                "sentiment": analysis_data.get("sentiment", "neutral"),
                "action_required": analysis_data.get("action_required"),
                "confidence": analysis_data.get("confidence", 0.0),
            }
        except Exception as e:
            print(f"⚠️ Attempt {attempt}/{retries} failed: {e}")
            time.sleep(delay * attempt)

    return error_result


def classify_dataset(input_file=INPUT_DATA, output_file=CLASSIFIED_DATA, sample_size=200):
    """
    Reads a CSV of call data, analyzes transcripts using Groq LLM,
    and saves the enriched data to a new CSV file with caching.
    """
    if not os.path.exists(input_file):
        print(f"❌ Error: Input file not found at '{input_file}'")
        return

    print(f"📂 Reading data from '{input_file}'...")
    df = pd.read_csv(input_file)

    if sample_size:
        print(f"⚡ Processing a random sample of {sample_size} rows.")
        df = df.sample(n=min(sample_size, len(df)), random_state=42)

    # --- Load cache if it exists ---
    if os.path.exists(output_file):
        print(f"🔄 Found existing results at '{output_file}', loading cache...")
        enriched_df = pd.read_csv(output_file)
    else:
        enriched_df = pd.DataFrame()

    # Identify rows not yet processed
    already_done = set(enriched_df.get("call_time", []))
    df_to_process = df[~df["call_time"].isin(already_done)]

    print(f"📝 {len(df_to_process)} new rows to process (out of {len(df)}).")

    results = []
    total = len(df_to_process)

    for idx, row in df_to_process.iterrows():
        analysis = get_call_analysis(row.get("transcript", ""))
        results.append({**row.to_dict(), **analysis})

        if (len(results) % 10 == 0) or (len(results) == total):
            print(f"  Processed {len(results)}/{total} new rows")

    # Combine with cached results
    if results:
        new_results_df = pd.DataFrame(results)
        enriched_df = pd.concat([enriched_df, new_results_df], ignore_index=True)

    # Save back to CSV
    enriched_df.to_csv(output_file, index=False)
    print(f"✅ Updated classified dataset saved to '{output_file}'")

if __name__ == "__main__":
    print("🚀 Starting the call transcript analysis process...")
    classify_dataset()  # use None for full dataset

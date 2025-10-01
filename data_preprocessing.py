# carestack/data_preprocessing.py
import pandas as pd

def load_and_preprocess(path: str, sheet_name: str = "Masked Data") -> pd.DataFrame:
    
    # Load
    df = pd.read_excel(path, sheet_name=sheet_name)

    # Standardize column names
    df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

    # Convert call_time to datetime
    if "call_time" in df.columns:
        df["call_time"] = pd.to_datetime(df["call_time"], errors="coerce")
        df["call_date"] = df["call_time"].dt.date
        df["call_day"] = df["call_time"].dt.day_name()
        df["call_hour"] = df["call_time"].dt.hour

    # Clean categorical fields
    for col in ["call_direction", "call_status", "contact_type", "hangup_leg"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip().str.title()
    
    # Ensure numeric fields are properly typed
    numeric_cols = ["ring_duration", "conversation_duration",
                    "voicemail_duration", "total_duration"]
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)

    return df

if __name__ == "__main__":
    path = "Assignment Dataset  .xlsx"  
    df = load_and_preprocess(path)
    print("✅ Preprocessing complete. Shape:", df.shape)
    print(df.head())

#quantitative_metrics.py
import pandas as pd
from data_preprocessing import load_and_preprocess

def compute_metrics(df: pd.DataFrame) -> pd.DataFrame:
    metrics = {}

    # Basic counts
    metrics["total_calls"] = len(df)
    metrics["answered_calls"] = df["call_status"].fillna("").str.lower().isin(["answered","connected"]).sum()
    metrics["missed_calls"] = df["call_status"].fillna("").str.lower().isin(["missed","no answer"]).sum()
    metrics["prequeue_drops"] = df["call_status"].fillna("").str.lower().eq("pre-queue drop").sum()
    metrics["short_missed"] = df["call_status"].fillna("").str.lower().eq("short missed").sum()
    metrics["not_connected"] = df["call_status"].fillna("").str.lower().eq("not connected").sum()

    # Direction
    metrics["inbound_calls"] = df["call_direction"].fillna("").str.lower().eq("inbound").sum()
    metrics["outbound_calls"] = df["call_direction"].fillna("").str.lower().eq("outbound").sum()

    # Contact types
    metrics["new_patients"] = df["contact_type"].fillna("").str.lower().eq("new patient").sum()
    metrics["existing_patients"] = df["contact_type"].fillna("").str.lower().eq("existing patient").sum()
    metrics["other_contact_type"] = df["contact_type"].fillna("").str.lower().isin(["others","other","unknown"]).sum()

    # Duration averages
    for dur_col in ["ring_duration","conversation_duration","voicemail_duration","total_duration"]:
        if dur_col in df.columns:
            metrics[f"avg_{dur_col}"] = df[dur_col].mean()

    # Peak hours
    if "call_hour" in df.columns:
        top3 = df["call_hour"].value_counts().head(3)
        for i, (hour, count) in enumerate(top3.items(), 1):
            metrics[f"peak_hour_{i}"] = f"{hour}:00 ({count} calls)"

    # Average calls per day
    if "call_date" in df.columns:
        calls_per_day = df.groupby("call_date").size().mean()
        metrics["avg_calls_per_day"] = round(calls_per_day, 2)

    return pd.DataFrame(list(metrics.items()), columns=["Metric", "Value"])

if __name__ == "__main__":
    path = "Assignment Dataset  .xlsx"
    df = load_and_preprocess(path)
    metrics_df = compute_metrics(df)
    print("✅ Metrics computed")
    print(metrics_df)
    metrics_df.to_csv("Quantitative_Metrics.csv", index=False)
    print("✅ Metrics saved to Quantitative_Metrics.csv")

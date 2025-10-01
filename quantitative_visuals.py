#quantitative_visuals.py

import os
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from data_preprocessing import load_and_preprocess

# NOTE: This script is adapted to work with Streamlit.
# Instead of one large function, each plot is in its own function.
# Instead of calling `plt.show()`, each function now creates and returns a figure (`fig`),
# so the main `app.py` can display it using `st.pyplot(fig)`.

def plot_calls_by_hour(df: pd.DataFrame):
    """Generates a count plot of calls by hour."""
    if "call_hour" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.countplot(x="call_hour", data=df, ax=ax, order=sorted(df["call_hour"].dropna().unique()), palette="viridis")
    ax.set_title("Calls by Hour of Day")
    ax.set_xlabel("Hour")
    ax.set_ylabel("Number of Calls")
    plt.tight_layout()
    return fig

def plot_call_status_distribution(df: pd.DataFrame):
    """Generates a bar chart of call status distribution."""
    if "call_status" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(6, 4))
    df["call_status"].value_counts().plot(kind="bar", ax=ax, color=sns.color_palette("rocket"))
    ax.set_title("Call Status Distribution")
    ax.set_xlabel("Status")
    ax.set_ylabel("Count")
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    return fig

def plot_contact_type_distribution(df: pd.DataFrame):
    """Generates a bar chart of contact type distribution."""
    if "contact_type" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(6, 4))
    df["contact_type"].value_counts().plot(kind="bar", ax=ax, color=sns.color_palette("magma"))
    ax.set_title("Contact Type Distribution")
    ax.set_xlabel("Contact Type")
    ax.set_ylabel("Count")
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    return fig

def plot_calls_per_day(df: pd.DataFrame):
    """Generates a line chart of calls per day, broken down by status."""
    if "call_date" not in df.columns or "call_status" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(10, 5))
    df_copy = df.copy()
    df_copy["call_date_dt"] = pd.to_datetime(df_copy["call_date"])
    df_copy["day_of_week"] = df_copy["call_date_dt"].dt.day_name().str[:3]
    calls_by_day = df_copy.groupby(["day_of_week", "call_status"]).size().unstack(fill_value=0)
    
    if not calls_by_day.empty:
        calls_by_day["Total"] = calls_by_day.sum(axis=1)
    
    days_order = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
    calls_by_day = calls_by_day.reindex(days_order).fillna(0)
    
    calls_by_day["Total"].plot(ax=ax, label="Total Calls", linewidth=2.5, marker='o')
    
    answered_connected_cols = [col for col in ["Answered", "Connected"] if col in calls_by_day.columns]
    if answered_connected_cols:
         answered = calls_by_day[answered_connected_cols].sum(axis=1)
         answered.plot(ax=ax, label="Answered/Connected", linewidth=2, linestyle='--', marker='s')

    if "Missed" in calls_by_day.columns:
        calls_by_day["Missed"].plot(ax=ax, label="Missed", linewidth=2, linestyle=':', marker='x')
    
    ax.set_title("Calls per Day (Answered vs Missed)")
    ax.set_xlabel("Day of Week")
    ax.set_ylabel("Number of Calls")
    ax.grid(True, linestyle='--', alpha=0.6)
    ax.legend()
    plt.tight_layout()
    return fig

def plot_conversation_duration_hist(df: pd.DataFrame):
    """Generates a histogram of conversation durations."""
    if "conversation_duration" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(8, 4))
    sns.histplot(df[df["conversation_duration"] > 0]["conversation_duration"], bins=30, kde=True, ax=ax)
    ax.set_title("Conversation Duration Distribution (for calls > 0s)")
    ax.set_xlabel("Duration (seconds)")
    ax.set_ylabel("Number of Calls")
    plt.tight_layout()
    return fig

def plot_status_by_contact_type(df: pd.DataFrame):
    """Generates a stacked bar chart of call status by contact type."""
    if "contact_type" not in df.columns or "call_status" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(8, 5))
    crosstab = pd.crosstab(df["contact_type"], df["call_status"])
    crosstab.plot(kind="bar", stacked=True, ax=ax, cmap="tab20c")
    ax.set_title("Call Status by Contact Type")
    ax.set_xlabel("Contact Type")
    ax.set_ylabel("Number of Calls")
    plt.xticks(rotation=45, ha='right')
    ax.legend(title="Call Status", bbox_to_anchor=(1.05, 1), loc='upper left')
    plt.tight_layout()
    return fig

def plot_calls_heatmap(df: pd.DataFrame):
    """Generates a heatmap of calls by hour vs. day of the week."""
    if "call_date" not in df.columns or "call_hour" not in df.columns:
        return None
    fig, ax = plt.subplots(figsize=(12, 6))
    df_copy = df.copy()
    df_copy["day_of_week"] = pd.to_datetime(df_copy["call_date"]).dt.day_name()
    heatmap_data = df_copy.groupby(["day_of_week", "call_hour"]).size().unstack(fill_value=0)
    days_order = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    heatmap_data = heatmap_data.reindex(days_order).fillna(0)
    
    # FIX: Convert data to integer type before plotting with fmt="d"
    heatmap_data = heatmap_data.astype(int)

    sns.heatmap(heatmap_data, cmap="Blues", annot=True, fmt="d", ax=ax, linewidths=.5)
    ax.set_title("Heatmap of Calls by Hour vs. Day of Week")
    ax.set_xlabel("Hour of Day")
    ax.set_ylabel("Day of Week")
    plt.tight_layout()
    return fig

if __name__ == "__main__":
    # This block is for standalone testing and is not used by the Streamlit app.
    path = "Assignment Dataset  .xlsx"
    
    if os.path.exists(path):
        print(f"Loading data from '{path}' for standalone testing...")
        
        # We need the load_and_preprocess function to test, so we import it here.
        # This will only run if you execute `python quantitative_visuals.py` directly.
        df_processed = load_and_preprocess(path)

        if not df_processed.empty:
            print("Generating plots locally (this will not open the web app)...")
            
            # Call each function and show the plot for testing
            fig1 = plot_calls_by_hour(df_processed)
            if fig1: plt.show()
            
            fig2 = plot_call_status_distribution(df_processed)
            if fig2: plt.show()

            fig3 = plot_contact_type_distribution(df_processed)
            if fig3: plt.show()
            
            fig4 = plot_calls_per_day(df_processed)
            if fig4: plt.show()
            
            fig5 = plot_conversation_duration_hist(df_processed)
            if fig5: plt.show()
            
            fig6 = plot_status_by_contact_type(df_processed)
            if fig6: plt.show()
            
            fig7 = plot_calls_heatmap(df_processed)
            if fig7: plt.show()

            print("✅ Standalone plot generation complete.")
        else:
            print("❌ Dataframe is empty after preprocessing.")
    else:
        print(f"❌ Error: Could not find the dataset at '{path}' for standalone testing.")


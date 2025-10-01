#app.py

import streamlit as st
import pandas as pd
import os
import matplotlib.pyplot as plt
from data_preprocessing import load_and_preprocess
from quantitative_metrics import compute_metrics
import quantitative_visuals as visuals

# --- Page Configuration ---
st.set_page_config(
    page_title="Voicestack Call Analytics",
    page_icon="📞",
    layout="wide"
)

# --- Data Loading and Caching ---
@st.cache_data
def load_data(file_path):
    """Loads the classified call data, caching the result for performance."""
    if not os.path.exists(file_path):
        return None
    df = pd.read_csv(file_path)
    # Ensure date columns are parsed correctly when loading from CSV
    df['call_time'] = pd.to_datetime(df['call_time'])
    df['call_date'] = pd.to_datetime(df['call_date']).dt.date
    return df

# --- Main App ---
st.title("📞 Voicestack Dental Call Analytics Dashboard")
st.markdown("An interactive dashboard for analyzing front desk call operations, based on your original scripts.")

# Load the data that was pre-analyzed by run_classification.py
CLASSIFIED_DATA_PATH = "classified_calls_detailed.csv"
data = load_data(CLASSIFIED_DATA_PATH)

if data is None:
    st.error(f"Data file not found at '{CLASSIFIED_DATA_PATH}'.")
    st.info("This dashboard requires the AI-analyzed data file. Please run the `run_classification.py` script first to generate it.")
    st.code("python run_classification.py")
    st.stop()

# --- Sidebar Filters ---
st.sidebar.header("Filter Calls")

# Date range filter
min_date = data['call_date'].min()
max_date = data['call_date'].max()
start_date, end_date = st.sidebar.date_input(
    "Select Date Range",
    [min_date, max_date],
    min_value=min_date,
    max_value=max_date
)

# Other filters from unique values in the dataset
direction = st.sidebar.multiselect("Call Direction", options=data['call_direction'].unique(), default=data['call_direction'].unique())
status = st.sidebar.multiselect("Call Status", options=data['call_status'].unique(), default=data['call_status'].unique())
contact_type = st.sidebar.multiselect("Contact Type", options=data['contact_type'].unique(), default=data['contact_type'].unique())

# Apply filters to the dataframe
filtered_df = data[
    (data['call_date'] >= start_date) &
    (data['call_date'] <= end_date) &
    (data['call_direction'].isin(direction)) &
    (data['call_status'].isin(status)) &
    (data['contact_type'].isin(contact_type))
].copy()

# --- Dashboard Tabs ---
tab1, tab2, tab3 = st.tabs(["📊 Dashboard Overview", "📈 Quantitative Analysis", "💬 Qualitative Insights"])

if filtered_df.empty:
    st.warning("No data matches the current filter settings.")
else:
    with tab1:
        metrics_df = compute_metrics(filtered_df)
        st.header("Quantitative Metrics Summary")
        st.dataframe(metrics_df, use_container_width=True)

    with tab2:
        st.header("Quantitative Visualizations")
        
        # Each plot function is now called individually and displayed with st.pyplot()
        st.pyplot(visuals.plot_calls_by_hour(filtered_df))
        st.pyplot(visuals.plot_call_status_distribution(filtered_df))
        st.pyplot(visuals.plot_contact_type_distribution(filtered_df))
        st.pyplot(visuals.plot_calls_per_day(filtered_df))
        st.pyplot(visuals.plot_conversation_duration_hist(filtered_df))
        st.pyplot(visuals.plot_status_by_contact_type(filtered_df))
        st.pyplot(visuals.plot_calls_heatmap(filtered_df))

    with tab3:
        st.header("Qualitative Call Analysis")
        st.info("These results were pre-analyzed by the `run_classification.py` script.")

        # --- High-Level KPI Cards ---
        col1, col2, col3 = st.columns(3)

        # Most common intent
        if "intent" in filtered_df.columns:
            top_intent = filtered_df["intent"].mode()[0]
            col1.metric("Most Common Intent", top_intent)

        # Overall sentiment distribution
        if "sentiment" in filtered_df.columns:
            sentiment_counts = filtered_df["sentiment"].value_counts(normalize=True) * 100
            dominant_sentiment = sentiment_counts.idxmax()
            col2.metric("Overall Sentiment", dominant_sentiment, f"{sentiment_counts.max():.1f}%")

        # Booking confirmation rate
        if "booking_confirmed" in filtered_df.columns:
            booking_rate = 100 * filtered_df["booking_confirmed"].mean()
            col3.metric("Booking Confirmation Rate", f"{booking_rate:.1f}%")

        st.markdown("---")

        # --- Interactive Charts ---
        chart_col1, chart_col2 = st.columns(2)

        # Call Intent Distribution
        if "intent" in filtered_df.columns:
            intent_counts = filtered_df["intent"].value_counts()
            chart_col1.bar_chart(intent_counts, use_container_width=True)

        # Sentiment Breakdown (Pie Chart)
        if "sentiment" in filtered_df.columns:
            sentiment_counts = filtered_df["sentiment"].value_counts()

            fig, ax = plt.subplots(figsize=(4, 4))
            sentiment_counts.plot.pie(
                autopct="%1.1f%%",
                startangle=90,
                colormap="Set2",
                ylabel="",
                ax=ax
            )
            ax.set_title("Sentiment Breakdown")
            chart_col2.pyplot(fig)
            

        st.markdown("---")

        # --- Improved Data Table ---
        st.subheader("Browse All Qualitative Insights")
        qualitative_cols = [
            "call_time", "call_direction", "contact_type",
            "summary", "intent", "sentiment", "action_required"
        ]
        st.data_editor(filtered_df[qualitative_cols], use_container_width=True)

        st.markdown("---")

        # --- Deep Dive into a Single Call ---
        st.subheader("Deep Dive into a Single Call")
        call_options = {
            f"{i}: {row['call_time']} - {row.get('summary', 'N/A')[:]}...": i
            for i, row in filtered_df.head(200).iterrows()
        }
        selected_call_str = st.selectbox(
            "Select a call to review (showing first 200 from filtered results)",
            options=call_options.keys()
        )

        if selected_call_str:
            selected_index = call_options[selected_call_str]
            selected_row = filtered_df.loc[selected_index]

            c1, c2 = st.columns([1,2])
            with c1:
                st.markdown(f"**📅 Call Time:** {selected_row['call_time']}")
                st.markdown(f"**📌 Intent:** `{selected_row['intent']}`")
                st.markdown(f"**😊 Sentiment:** `{selected_row['sentiment']}`")
                if pd.notna(selected_row.get("action_required")):
                    st.markdown("**⚡ Action Required:**")
                    st.warning(selected_row["action_required"])

            with c2:
                st.markdown("**AI Summary:**")
                st.info(selected_row.get("summary", "No summary available."))

            st.markdown("**Full Transcript:**")
            st.text_area(
                "Transcript",
                selected_row.get("transcript", "No transcript available."),
                height=300,
                disabled=True
            )

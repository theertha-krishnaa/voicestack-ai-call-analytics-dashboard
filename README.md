# Voicestack AI Call Analytics Dashboard

This project is a comprehensive call analytics solution designed for dental practices. It processes raw call logs, enriches them with AI-driven qualitative insights using the Groq API, and presents the findings in an interactive Streamlit dashboard.

The goal is to provide practice managers and front desk staff with actionable data to optimize operations, improve the patient experience, and drive business growth.

### Key Features

* **Quantitative Analysis:** Calculates and visualizes key metrics like call volumes, answer/missed rates, peak hours, and call durations.
* **AI-Powered Qualitative Insights:** Uses an LLM to analyze call transcripts for intent, sentiment, booking confirmations, and required follow-up actions.
* **Interactive Dashboard:** A user-friendly interface built with Streamlit that allows for intuitive data exploration.
* **Dynamic Filtering:** Filter the entire dataset by date range, call direction, call status, and contact type.
* **Call Deep Dive:** Select and inspect individual calls to see the AI-generated summary and the full transcript.

### Technology Stack

* **Programming Language:** Python 3.x
* **Data Manipulation:** Pandas
* **AI/LLM Integration:** Groq API (`groq` SDK) with Llama 3.1 8B Instant model
* **Data Visualization:** Matplotlib, Seaborn
* **Web Dashboard:** Streamlit

### Project Structure

carestack/

│

├── data_preprocessing.py       # Data cleaning & preprocessing

├── quantitative_metrics.py     # Computation of quantitative KPIs

├── quantitative_visuals.py     # Matplotlib & Seaborn plots

├── qualitative_metrics.py      # AI-powered transcript classification (Groq)

├── run_classification.py       # Orchestrates preprocessing + AI classification

├── app.py                      # Streamlit dashboard

├── Assignment Dataset .xlsx    # Raw dataset (input)

├── Cleaned Assignment Dataset.csv  # Preprocessed data (intermediate)

├── classified_calls_detailed.csv   # AI-enriched dataset (final output for app)

├── requirements.txt            # Project dependencies

└── README.md                   # This file

---

## Setup and Execution Guide

Follow these steps to set up and run the application locally.

### 1. Prerequisites

* Python 3.8 or newer installed.
* A Groq API Key. You can get one from the [Groq Console](https://console.groq.com/keys).
* The `Assignment Dataset .xlsx` file must be in the root directory of the project.

### 2. Installation

First, clone the project repository to your local machine.

`git clone <your-repository-url>
cd carestack`

### 3. Set Environment Variable

You must set your Groq API key as an environment variable for the application to authenticate with the service.

**On macOS or Linux:**

`export GROQ_API_KEY="your-key-here"`


**On Windows (Command Prompt):**

`set GROQ_API_KEY="your-key-here"`


> **Note:** Replace `"your-key-here"` with your actual Groq API key.

---

## How to Run the Application

The project is run in two stages: a one-time data processing script, followed by launching the interactive dashboard.

### Stage 1: Run the AI Classification Script

This script will preprocess the raw Excel data and then run the AI analysis on the call transcripts to generate the `classified_calls_detailed.csv` file. This file is required for the dashboard to run.

Execute the script from your terminal:

`python run_classification.py`


This may take a few minutes, depending on the number of calls to analyze. You will see progress updates in the terminal.

### Stage 2: Launch the Streamlit Dashboard

Once the classification script has finished successfully, you can launch the interactive dashboard.

`streamlit run app.py`


Your default web browser will automatically open a new tab with the dashboard running locally. You can now explore the call analytics!

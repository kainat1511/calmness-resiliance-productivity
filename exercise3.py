"""
Exercise 3: Keeping Your Focus
A self-reflection form for personal well-being and focus.
Saves responses to exercise3_focus.csv
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import csv
import os

CSV_FILENAME = "exercise3_focus.csv"

# --- Helper Functions ---
def ensure_csv_exists():
    if not os.path.exists(CSV_FILENAME):
        with open(CSV_FILENAME, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header = [
                "timestamp",
                "happy_things",
                "unhappy_things",
                "impact_on_wellbeing",
                "self_care_activities",
                "custom_self_care"
            ]
            writer.writerow(header)

def append_response(record):
    ensure_csv_exists()
    with open(CSV_FILENAME, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        row = [
            record["timestamp"],
            record["happy_things"],
            record["unhappy_things"],
            record["impact_on_wellbeing"],
            "|".join(record["self_care_activities"]),
            record["custom_self_care"]
        ]
        writer.writerow(row)

def load_responses():
    if os.path.exists(CSV_FILENAME):
        return pd.read_csv(CSV_FILENAME)
    return pd.DataFrame()

# --- Streamlit UI ---
st.set_page_config(page_title="Exercise 3: Keeping Your Focus", layout="centered")
st.title("🌱 Exercise 3: Keeping Your Focus")
st.write("_Reflect on what influences your focus, well-being, and emotional balance._")

with st.form("exercise3_form"):
    st.header("Step 1: Self-Awareness")

    happy_things = st.text_area(
        "1. List down the things which make you **happy**:",
        height=100,
        placeholder="Example: Spending time with family, listening to music, helping others..."
    )

    unhappy_things = st.text_area(
        "2. List down the things which make you **unhappy**:",
        height=100,
        placeholder="Example: Arguments, heavy workload, feeling ignored..."
    )

    st.header("Step 2: Reflection")
    impact_on_wellbeing = st.text_area(
        "3. How can these activities impact your **well-being**, decision-making power, and passion for work?",
        height=120,
        placeholder="Describe how positive and negative activities influence your motivation, energy, and decisions."
    )

    st.header("Step 3: Taking Care of Yourself")
    st.write("4. What activities can you do to better care for yourself — physically, emotionally, or mentally?")

    self_care_activities = st.multiselect(
        "Select from the following options:",
        options=[
            "Talk to someone",
            "Go out for a walk",
            "Spend time with friends",
            "Exercise or stretch",
            "Meditate or pray",
            "Listen to music",
            "Take short breaks",
            "Get enough sleep",
            "Eat healthy meals"
        ]
    )

    custom_self_care = st.text_input(
        "Other self-care activity you'd like to add (optional):"
    )

    submit_btn = st.form_submit_button("Submit Reflection")

if submit_btn:
    if not happy_things.strip() or not unhappy_things.strip():
        st.error("Please fill in both what makes you happy and unhappy.")
    else:
        record = {
            "timestamp": datetime.now().isoformat(sep=" ", timespec="seconds"),
            "happy_things": happy_things.strip(),
            "unhappy_things": unhappy_things.strip(),
            "impact_on_wellbeing": impact_on_wellbeing.strip(),
            "self_care_activities": self_care_activities,
            "custom_self_care": custom_self_care.strip()
        }
        append_response(record)
        st.success("✅ Your Exercise 3 response has been recorded successfully!")
        st.balloons()

# --- Admin / download section ---
st.markdown("---")
if st.checkbox("📊 Show collected responses (admin view)"):
    df = load_responses()
    if df.empty:
        st.info("No responses recorded yet.")
    else:
        st.write(f"Total responses: {len(df)}")
        st.dataframe(df)
        st.download_button(
            label="Download responses as CSV",
            data=df.to_csv(index=False).encode("utf-8"),
            file_name="exercise3_focus.csv",
            mime="text/csv"
        )

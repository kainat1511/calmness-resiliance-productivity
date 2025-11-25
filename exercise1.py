"""
Session Feedback & Personal Reflection - Streamlit form
Saves responses to a local CSV file (responses.csv) and allows downloading the CSV.
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import csv
import os

# --- Config ---
st.set_page_config(page_title="Exercise 1: Session Feedback & Personal Reflection", layout="centered")

CSV_FILENAME = "responses.csv"
REQUIRED_FIELDS = ["main_challenges", "impact_leadership", "impact_physical", "impact_mental", "stress_methods", "session_needed", "commit_technique"]

# --- Helpers ---
def ensure_csv_exists(filename):
    if not os.path.exists(filename):
        with open(filename, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header = [
                "timestamp",
                "main_challenges",
                "impact_leadership",
                "impact_physical",
                "impact_mental",
                "personal_story",
                "recent_stress_example",
                "stress_methods",  # will store as pipe-separated
                "successful_methods",
                "unsuccessful_methods",
                "learned_helpful",
                "missing_points",
                "session_needed",
                "preferred_learning",
                "what_was_good",
                "what_was_difficult",
                "commit_technique"
            ]
            writer.writerow(header)

def append_response_to_csv(filename, record: dict):
    ensure_csv_exists(filename)
    with open(filename, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        row = [
            record.get("timestamp", ""),
            record.get("main_challenges", ""),
            record.get("impact_leadership", ""),
            record.get("impact_physical", ""),
            record.get("impact_mental", ""),
            record.get("personal_story", ""),
            record.get("recent_stress_example", ""),
            "|".join(record.get("stress_methods", [])),
            record.get("successful_methods", ""),
            record.get("unsuccessful_methods", ""),
            record.get("learned_helpful", ""),
            record.get("missing_points", ""),
            record.get("session_needed", ""),
            record.get("preferred_learning", ""),
            record.get("what_was_good", ""),
            record.get("what_was_difficult", ""),
            record.get("commit_technique", "")
        ]
        writer.writerow(row)

def load_responses(filename):
    if os.path.exists(filename):
        return pd.read_csv(filename)
    return pd.DataFrame()

# --- UI ---
st.title("Session Feedback & Personal Reflection")
st.write("_Thank you for participating in our session on challenges and stress management. Your feedback is anonymous and valuable._")

with st.form(key="feedback_form"):
    st.header("Section 1: Your Personal Challenges")
    main_challenges = st.text_area("1. What do you consider to be the main challenges you face in your current environment (e.g., in Pakistan)?", height=120)
    
    st.write("2. How significantly do you feel these challenges affect the following areas? (1 = Not at all, 5 = Extremely)")
    col1, col2, col3 = st.columns(3)
    with col1:
        impact_leadership = st.slider("Leadership ability", 1, 5, 3, key="leadership")
    with col2:
        impact_physical = st.slider("Physical health", 1, 5, 3, key="physical")
    with col3:
        impact_mental = st.slider("Mental health", 1, 5, 3, key="mental")
    
    personal_story = st.text_area("3. (Optional) Share a brief personal story that illustrates one of these challenges.", height=100)
    
    st.header("Section 2: Managing Stress")
    recent_stress_example = st.text_area("4. Recall a recent example of a time you felt stressed. What happened and how did you feel?", height=120)
    
    st.write("5. How do you usually deal with stressful conditions? (select all that apply)")
    stress_methods = st.multiselect(
        "", 
        options=[
            "Talking with friends or family",
            "Praying or spiritual practice",
            "Physical activity/exercise",
            "Music or entertainment",
            "Avoiding the situation",
            "Seeking professional help",
            "Other"
        ]
    )
    if "Other" in stress_methods:
        other_method = st.text_input("If you selected 'Other', please specify:")
        # ensure other appears in the list to save
    else:
        other_method = ""
    
    successful_methods = st.text_area("6. Which stress-management methods have been successful for you, and why?", height=100)
    unsuccessful_methods = st.text_area("7. Which stress-management methods have been unsuccessful for you, and why?", height=100)
    
    st.header("Section 3: Feedback on This Session")
    learned_helpful = st.text_area("8. What is one thing you learned or were reminded of today that has been helpful?", height=80)
    missing_points = st.text_area("9. Was there any important point or topic that you feel was missing?", height=80)
    
    session_needed = st.radio("10. Do you feel that sessions like this are needed?", options=["Yes, definitely", "Maybe occasionally", "Not really"])
    preferred_learning = st.text_area("11. Are there other ways you would prefer to learn or practice these skills?", height=80)
    what_was_good = st.text_area("12. What did you find good about this exercise or discussion?", height=80)
    what_was_difficult = st.text_area("13. What did you find difficult about this exercise or discussion?", height=80)
    commit_technique = st.text_input("14. What is one stress-management technique you will try to practice regularly?")
    
    # Required field validation note for the user
    st.markdown("**Note:** Questions 1, 2, 5, 10, and 14 are treated as required.")
    
    submit_btn = st.form_submit_button("Submit Response")

if submit_btn:
    # Validate required fields
    missing = []
    if not main_challenges.strip():
        missing.append("Question 1 (Main challenges)")
    if not stress_methods:
        missing.append("Question 5 (Stress management methods)")
    if not commit_technique.strip():
        missing.append("Question 14 (Commit technique)")
    # session_needed is always present due to radio default, sliders always have values
    
    if missing:
        st.error("Please complete the required fields: " + "; ".join(missing))
    else:
        # include other_method if provided and 'Other' selected
        if other_method.strip():
            # replace the 'Other' entry with the detailed text
            stress_methods = [m for m in stress_methods if m != "Other"] + [f"Other: {other_method.strip()}"]
        
        record = {
            "timestamp": datetime.now().isoformat(sep=" ", timespec="seconds"),
            "main_challenges": main_challenges.strip(),
            "impact_leadership": impact_leadership,
            "impact_physical": impact_physical,
            "impact_mental": impact_mental,
            "personal_story": personal_story.strip(),
            "recent_stress_example": recent_stress_example.strip(),
            "stress_methods": stress_methods,
            "successful_methods": successful_methods.strip(),
            "unsuccessful_methods": unsuccessful_methods.strip(),
            "learned_helpful": learned_helpful.strip(),
            "missing_points": missing_points.strip(),
            "session_needed": session_needed,
            "preferred_learning": preferred_learning.strip(),
            "what_was_good": what_was_good.strip(),
            "what_was_difficult": what_was_difficult.strip(),
            "commit_technique": commit_technique.strip()
        }
        
        append_response_to_csv(CSV_FILENAME, record)
        st.success("Thank you — your response has been recorded.")
        st.balloons()

# --- Admin / Download responses (optional, shown with a toggle) ---
st.markdown("---")
if st.checkbox("Show collected responses (admin view)"):
    df = load_responses(CSV_FILENAME)
    if df.empty:
        st.info("No responses collected yet.")
    else:
        st.write(f"Total responses: {len(df)}")
        st.dataframe(df)
        # download button
        csv_bytes = df.to_csv(index=False).encode("utf-8")
        st.download_button(label="Download responses as CSV", data=csv_bytes, file_name="responses.csv", mime="text/csv")

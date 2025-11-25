"""
Exercise 2: Managing Stress
Guided self-reflection and action planning form.
Saves responses to exercise2_stress_management.csv
"""

import streamlit as st
import pandas as pd
from datetime import datetime
import csv
import os

CSV_FILENAME = "exercise2_stress_management.csv"

# --- Helper functions ---
def ensure_csv_exists():
    if not os.path.exists(CSV_FILENAME):
        with open(CSV_FILENAME, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            header = [
                "timestamp",
                "problems_list",
                "selected_problems",
                "problems_in_control",
                "problems_out_of_control",
                "major_problem_in_control",
                "problem_explanation",
                "root_causes",
                "problem_tree_description",
                "observations_cause_effect",
                "objective_tree_description",
                "possible_solutions",
                "defined_activities",
                "chosen_solution",
                "implementation_plan"
            ]
            writer.writerow(header)

def append_response(record):
    ensure_csv_exists()
    with open(CSV_FILENAME, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        row = [
            record["timestamp"],
            record["problems_list"],
            "|".join(record["selected_problems"]),
            record["problems_in_control"],
            record["problems_out_of_control"],
            record["major_problem_in_control"],
            record["problem_explanation"],
            record["root_causes"],
            record["problem_tree_description"],
            record["observations_cause_effect"],
            record["objective_tree_description"],
            record["possible_solutions"],
            record["defined_activities"],
            record["chosen_solution"],
            record["implementation_plan"]
        ]
        writer.writerow(row)

def load_responses():
    if os.path.exists(CSV_FILENAME):
        return pd.read_csv(CSV_FILENAME)
    return pd.DataFrame()

# --- UI ---
st.set_page_config(page_title="Exercise 2: Managing Stress", layout="centered")
st.title("🧘 Exercise 2: Managing Stress")
st.write("_Reflect on the problems you face and prepare a personal action plan using the problem and objective tree analysis._")

with st.form("exercise2_form"):
    st.header("Step 1: Listing Problems")
    problems_list = st.text_area(
        "List down all the problems you are currently facing (personal or professional).",
        height=120
    )
    selected_problems = st.multiselect(
        "Select problems that you personally face:",
        options=[p.strip() for p in problems_list.split("\n") if p.strip()] or ["(Enter problems above first)"]
    )

    st.write("Now divide your problems into two categories:")
    col1, col2 = st.columns(2)
    with col1:
        problems_in_control = st.text_area("1️⃣ Problems **within your control**", height=100)
    with col2:
        problems_out_of_control = st.text_area("2️⃣ Problems **out of your control**", height=100)

    major_problem_in_control = st.text_input(
        "Select one **major problem within your control** to analyze further."
    )

    st.header("Step 2: Problem Tree Analysis")
    st.markdown("""
    *In a problem tree, the **trunk** represents the main problem,  
    the **roots** represent its causes,  
    and the **branches** represent its effects.*
    """)
    problem_explanation = st.text_area("Explain the selected problem in detail:", height=100)
    root_causes = st.text_area("Define the root causes of the problem:", height=100)
    problem_tree_description = st.text_area(
        "Describe your **Problem Tree** (you may draw it on paper and summarize the structure here):",
        height=100
    )
    observations_cause_effect = st.text_area(
        "Observe your problem tree through cause and effect analysis — what patterns do you notice?",
        height=100
    )

    st.header("Step 3: Objective Tree")
    st.markdown("""
    *Now convert your **Problem Tree** into an **Objective Tree** by turning causes into positive statements (outputs).  
    Tip: Turn your problem tree upside down!*
    """)
    objective_tree_description = st.text_area(
        "Describe your **Objective Tree** and list its key objectives:",
        height=100
    )

    st.header("Step 4: Preparing an Action Plan")
    possible_solutions = st.text_area(
        "List down all possible solutions (change root causes into outputs and activities):",
        height=100
    )
    defined_activities = st.text_area("Define specific activities to achieve your objectives:", height=100)
    chosen_solution = st.text_input("Choose the best suitable solution:")
    implementation_plan = st.text_area("Make a plan to implement your chosen solution:", height=100)

    submit_btn = st.form_submit_button("Submit Exercise")

if submit_btn:
    # Validation
    if not problems_list.strip() or not major_problem_in_control.strip():
        st.error("Please fill in at least your problems list and major problem in control.")
    else:
        record = {
            "timestamp": datetime.now().isoformat(sep=" ", timespec="seconds"),
            "problems_list": problems_list.strip(),
            "selected_problems": selected_problems,
            "problems_in_control": problems_in_control.strip(),
            "problems_out_of_control": problems_out_of_control.strip(),
            "major_problem_in_control": major_problem_in_control.strip(),
            "problem_explanation": problem_explanation.strip(),
            "root_causes": root_causes.strip(),
            "problem_tree_description": problem_tree_description.strip(),
            "observations_cause_effect": observations_cause_effect.strip(),
            "objective_tree_description": objective_tree_description.strip(),
            "possible_solutions": possible_solutions.strip(),
            "defined_activities": defined_activities.strip(),
            "chosen_solution": chosen_solution.strip(),
            "implementation_plan": implementation_plan.strip()
        }
        append_response(record)
        st.success("✅ Your Exercise 2 response has been recorded successfully!")
        st.balloons()

# --- Admin / download responses ---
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
            file_name="exercise2_stress_management.csv",
            mime="text/csv"
        )

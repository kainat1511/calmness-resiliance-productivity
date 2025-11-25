# app.py
import os
import csv
import time
from datetime import datetime

import pandas as pd
import streamlit as st

st.set_page_config(page_title="CPR E-Learning Workshops", layout="wide")

# ------------------ Workshop definitions ------------------
workshops = [
    {
        "title": "1. Managing Stress",
        "desc": (
            "Learn how to identify stress triggers, understand their impact on your body and emotions, "
            "and apply relaxation and breathing techniques to restore calmness."
        ),
        "file": "managing_stress.mp4",
        "exercise_id": 1
    },
    {
        "title": "2. Managing Problems",
        "desc": (
            "Discover step-by-step strategies for approaching everyday challenges calmly and logically. "
            "Transform problems into manageable goals using practical coping methods."
        ),
        "file": "managing_problem.mp4",
        "exercise_id": 2
    },
    {
        "title": "3. Get Going, Keep Doing",
        "desc": (
            "Stay motivated and consistent. Learn how to overcome procrastination, set realistic goals, "
            "and maintain momentum even when you feel low on energy."
        ),
        "file": "get_going_keep_doing.mp4",
        "exercise_id": 3
    },
    {
        "title": "4. Strengthening Social Network",
        "desc": (
            "Understand how meaningful social connections improve resilience. "
            "Explore techniques to build trust, empathy, and a strong support system."
        ),
        "file": "strengthening_social_network.mp4",
        "exercise_id": 4
    },
    {
        "title": "5. Staying Calm and Looking Forward",
        "desc": (
            "Conclude your journey with mindfulness and hope. "
            "Practice gratitude, visualization, and future-focused thinking to sustain inner peace."
        ),
        "file": "staying_calm_and_looking_forward.mp4",
        "exercise_id": 5
    }
]

MASTER_CSV = "workshop_responses.csv"

# ------------------ Session state ------------------
if "completed" not in st.session_state:
    st.session_state.completed = [False] * len(workshops)

if "submitted_ex" not in st.session_state:
    st.session_state.submitted_ex = {i+1: 0 for i in range(len(workshops))}

# ------------------ Utilities ------------------
def ensure_master_csv_exists():
    if not os.path.exists(MASTER_CSV):
        with open(MASTER_CSV, mode="w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "workshop_title", "exercise_id", "question", "answer"])

def append_to_master_csv(workshop_title: str, exercise_id: int, answers: dict):
    ensure_master_csv_exists()
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(MASTER_CSV, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        for q, a in answers.items():
            if isinstance(a, (list, tuple)):
                a_to_save = "|".join([str(x) for x in a])
            else:
                a_to_save = "" if a is None else str(a)
            writer.writerow([timestamp, workshop_title, exercise_id, q, a_to_save])

def load_master_as_df():
    if os.path.exists(MASTER_CSV):
        try:
            return pd.read_csv(MASTER_CSV)
        except Exception:
            return pd.DataFrame()
    return pd.DataFrame()

def mark_completed_for_index(index: int):
    st.session_state.completed[index] = True

# ------------------ Breathing exercise helper ------------------
def guided_breathing(idx: int, rounds: int = 3, inhale: int = 4, hold: int = 4, exhale: int = 4):
    """Run a short breathing sequence inside the app using placeholders."""
    placeholder = st.empty()
    try:
        for r in range(1, rounds + 1):
            # Inhale
            for t in range(inhale, 0, -1):
                placeholder.markdown(f"### 🌬️ Round {r}/{rounds} — **Inhale**: {t} s")
                time.sleep(1)
            # Hold
            for t in range(hold, 0, -1):
                placeholder.markdown(f"### 🤚 Round {r}/{rounds} — **Hold**: {t} s")
                time.sleep(1)
            # Exhale
            for t in range(exhale, 0, -1):
                placeholder.markdown(f"### 😮‍💨 Round {r}/{rounds} — **Exhale**: {t} s")
                time.sleep(1)
        placeholder.markdown("### ✅ Breathing exercise complete — take a moment to notice how you feel.")
    except Exception:
        # If Streamlit reruns mid-sequence or user navigates away, fail gracefully
        placeholder.markdown("**Breathing exercise interrupted. Try again if you'd like.**")

# ------------------ Page header ------------------
st.header("🎓 CPR E-Learning Workshops")
st.markdown("Enhance your **Calmness, Productivity & Resilience** through these guided learning sessions.")
st.markdown("---")

# ------------------ Main loop (workshops) ------------------
for idx, w in enumerate(workshops):
    ex_id = w["exercise_id"]

    with st.expander(w["title"], expanded=False):
        st.write(w["desc"])

        col1, col2, col3 = st.columns([2, 3, 1])

        # ------------------ LEFT: Exercise Form (one form per workshop) ------------------
        with col1:
            # Use a unique form key per workshop
            with st.form(key=f"exercise_form_{idx}"):
                answers = {}

                # ---------- Exercise 1 ----------
                if ex_id == 1:
                    st.title("Session Feedback & Personal Reflection")
                    st.write("_Thank you for participating in our session on challenges and stress management. Your feedback is anonymous and valuable._")

                    st.header("Section 1: Your Personal Challenges")
                    main_challenges = st.text_area("1. What do you consider to be the main challenges you face in your current environment (e.g., in Pakistan)?", height=120, key=f"ex1_main_{idx}")
                    answers["main_challenges"] = main_challenges

                    st.write("2. How significantly do you feel these challenges affect the following areas? (1 = Not at all, 5 = Extremely)")
                    col1a, col1b, col1c = st.columns(3)
                    with col1a:
                        impact_leadership = st.slider("Leadership ability", 1, 5, 3, key=f"ex1_lead_{idx}")
                    with col1b:
                        impact_physical = st.slider("Physical health", 1, 5, 3, key=f"ex1_phys_{idx}")
                    with col1c:
                        impact_mental = st.slider("Mental health", 1, 5, 3, key=f"ex1_ment_{idx}")
                    answers["impact_leadership"] = impact_leadership
                    answers["impact_physical"] = impact_physical
                    answers["impact_mental"] = impact_mental

                    personal_story = st.text_area("3. (Optional) Share a brief personal story that illustrates one of these challenges.", height=100, key=f"ex1_personal_{idx}")
                    answers["personal_story"] = personal_story

                    st.header("Section 2: Managing Stress")
                    recent_stress_example = st.text_area("4. Recall a recent example of a time you felt stressed. What happened and how did you feel?", height=120, key=f"ex1_recent_{idx}")
                    answers["recent_stress_example"] = recent_stress_example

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
                        ],
                        key=f"ex1_methods_{idx}"
                    )
                    if "Other" in stress_methods:
                        other_method = st.text_input("If you selected 'Other', please specify:", key=f"ex1_other_{idx}")
                    else:
                        other_method = ""
                    methods_to_save = stress_methods.copy()
                    if other_method and "Other" in stress_methods:
                        methods_to_save = [m for m in methods_to_save if m != "Other"] + [f"Other: {other_method.strip()}"]
                    answers["stress_methods"] = methods_to_save

                    successful_methods = st.text_area("6. Which stress-management methods have been successful for you, and why?", height=100, key=f"ex1_succ_{idx}")
                    unsuccessful_methods = st.text_area("7. Which stress-management methods have been unsuccessful for you, and why?", height=100, key=f"ex1_unsucc_{idx}")
                    answers["successful_methods"] = successful_methods
                    answers["unsuccessful_methods"] = unsuccessful_methods

                    st.header("Section 3: Feedback on This Session")
                    learned_helpful = st.text_area("8. What is one thing you learned or were reminded of today that has been helpful?", height=80, key=f"ex1_learned_{idx}")
                    missing_points = st.text_area("9. Was there any important point or topic that you feel was missing?", height=80, key=f"ex1_missing_{idx}")
                    answers["learned_helpful"] = learned_helpful
                    answers["missing_points"] = missing_points

                    session_needed = st.radio("10. Do you feel that sessions like this are needed?", options=["Yes, definitely", "Maybe occasionally", "Not really"], key=f"ex1_needed_{idx}")
                    preferred_learning = st.text_area("11. Are there other ways you would prefer to learn or practice these skills?", height=80, key=f"ex1_pref_{idx}")
                    what_was_good = st.text_area("12. What did you find good about this exercise or discussion?", height=80, key=f"ex1_good_{idx}")
                    what_was_difficult = st.text_area("13. What did you find difficult about this exercise or discussion?", height=80, key=f"ex1_diff_{idx}")
                    commit_technique = st.text_input("14. What is one stress-management technique you will try to practice regularly?", key=f"ex1_commit_{idx}")

                    answers["session_needed"] = session_needed
                    answers["preferred_learning"] = preferred_learning
                    answers["what_was_good"] = what_was_good
                    answers["what_was_difficult"] = what_was_difficult
                    answers["commit_technique"] = commit_technique

                    st.markdown("**Note:** Questions 1, 2, 5, 10, and 14 are treated as required.")

                # ---------- Exercise 2 ----------
                if ex_id == 2:
                    st.title("🧘 Exercise 2: Managing Problems (Problem & Objective Tree)")
                    st.write("_Reflect on the problems you face and prepare a personal action plan using the problem and objective tree analysis._")

                    st.header("Step 1: Listing Problems")
                    problems_list = st.text_area(
                        "List down all the problems you are currently facing (personal or professional).",
                        height=120,
                        key=f"ex2_list_{idx}"
                    )
                    answers["problems_list"] = problems_list

                    selected_problems = st.multiselect(
                        "Select problems that you personally face:",
                        options=[p.strip() for p in problems_list.split("\n") if p.strip()] or ["(Enter problems above first)"],
                        key=f"ex2_selected_{idx}"
                    )
                    answers["selected_problems"] = selected_problems

                    st.write("Now divide your problems into two categories:")
                    col2a, col2b = st.columns(2)
                    with col2a:
                        problems_in_control = st.text_area("1️⃣ Problems **within your control**", height=100, key=f"ex2_incontrol_{idx}")
                    with col2b:
                        problems_out_of_control = st.text_area("2️⃣ Problems **out of your control**", height=100, key=f"ex2_out_{idx}")
                    answers["problems_in_control"] = problems_in_control
                    answers["problems_out_of_control"] = problems_out_of_control

                    major_problem_in_control = st.text_input(
                        "Select one **major problem within your control** to analyze further.",
                        key=f"ex2_major_{idx}"
                    )
                    answers["major_problem_in_control"] = major_problem_in_control

                    st.header("Step 2: Problem Tree Analysis")
                    problem_explanation = st.text_area("Explain the selected problem in detail:", height=100, key=f"ex2_explain_{idx}")
                    root_causes = st.text_area("Define the root causes of the problem:", height=100, key=f"ex2_root_{idx}")
                    problem_tree_description = st.text_area(
                        "Describe your **Problem Tree** (you may draw it on paper and summarize the structure here):",
                        height=100,
                        key=f"ex2_ptree_{idx}"
                    )
                    observations_cause_effect = st.text_area(
                        "Observe your problem tree through cause and effect analysis — what patterns do you notice?",
                        height=100,
                        key=f"ex2_obs_{idx}"
                    )
                    answers["problem_explanation"] = problem_explanation
                    answers["root_causes"] = root_causes
                    answers["problem_tree_description"] = problem_tree_description
                    answers["observations_cause_effect"] = observations_cause_effect

                    st.header("Step 3: Objective Tree")
                    objective_tree_description = st.text_area(
                        "Describe your **Objective Tree** and list its key objectives:",
                        height=100,
                        key=f"ex2_otree_{idx}"
                    )
                    answers["objective_tree_description"] = objective_tree_description

                    st.header("Step 4: Preparing an Action Plan")
                    possible_solutions = st.text_area(
                        "List down all possible solutions (change root causes into outputs and activities):",
                        height=100,
                        key=f"ex2_solutions_{idx}"
                    )
                    defined_activities = st.text_area("Define specific activities to achieve your objectives:", height=100, key=f"ex2_activities_{idx}")
                    chosen_solution = st.text_input("Choose the best suitable solution:", key=f"ex2_chosen_{idx}")
                    implementation_plan = st.text_area("Make a plan to implement your chosen solution:", height=100, key=f"ex2_plan_{idx}")

                    answers["possible_solutions"] = possible_solutions
                    answers["defined_activities"] = defined_activities
                    answers["chosen_solution"] = chosen_solution
                    answers["implementation_plan"] = implementation_plan

                # ---------- Exercise 3 ----------
                if ex_id == 3:
                    st.title("🌱 Exercise 3: Keeping Your Focus")
                    st.write("_Reflect on what influences your focus, well-being, and emotional balance._")

                    st.header("Step 1: Self-Awareness")
                    happy_things = st.text_area(
                        "1. List down the things which make you **happy**:",
                        height=100,
                        placeholder="Example: Spending time with family, listening to music, helping others...",
                        key=f"ex3_happy_{idx}"
                    )
                    answers["happy_things"] = happy_things

                    unhappy_things = st.text_area(
                        "2. List down the things which make you **unhappy**:",
                        height=100,
                        placeholder="Example: Arguments, heavy workload, feeling ignored...",
                        key=f"ex3_unhappy_{idx}"
                    )
                    answers["unhappy_things"] = unhappy_things

                    st.header("Step 2: Reflection")
                    impact_on_wellbeing = st.text_area(
                        "3. How can these activities impact your **well-being**, decision-making power, and passion for work?",
                        height=120,
                        placeholder="Describe how positive and negative activities influence your motivation, energy, and decisions.",
                        key=f"ex3_impact_{idx}"
                    )
                    answers["impact_on_wellbeing"] = impact_on_wellbeing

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
                        ],
                        key=f"ex3_selfcare_{idx}"
                    )
                    custom_self_care = st.text_input(
                        "Other self-care activity you'd like to add (optional):",
                        key=f"ex3_custom_{idx}"
                    )
                    answers["self_care_activities"] = self_care_activities
                    answers["custom_self_care"] = custom_self_care

                # ---------- Exercise 4 ----------
                if ex_id == 4:
                    st.title("Exercise 4: Teamwork for Well-Being")
                    st.write("""
                    This exercise helps you reflect on teamwork, social support, and stress management.
                    Please answer the following questions thoughtfully.
                    """)

                    st.header("1. Source of Stress")
                    stress_source = st.text_area("What was the source of stress for you last week?", key=f"ex4_source_{idx}")
                    answers["stress_source"] = stress_source

                    st.header("2. Pleasurable Activities")
                    activities_continued = st.radio(
                        "Did you continue your pleasurable activities or give them up?",
                        ["Continued them", "Gave them up", "Partially continued", "Not applicable"],
                        key=f"ex4_activities_{idx}"
                    )
                    answers["activities_continued"] = activities_continued

                    st.header("3. Social Support Reflection")
                    social_support_thoughts = st.text_area("When you think about social support, what comes to your mind?", key=f"ex4_socialthoughts_{idx}")
                    answers["social_support_thoughts"] = social_support_thoughts

                    st.header("4. Received Support")
                    support_received_from = st.text_input("Whom did you receive social support from?", key=f"ex4_received_{idx}")
                    support_type = st.text_area("What sort of support did they provide you in addressing your problem?", key=f"ex4_supporttype_{idx}")
                    answers["support_received_from"] = support_received_from
                    answers["support_type"] = support_type

                    st.header("5. Ways to Seek Support")
                    support_ways = st.text_area(
                        "Write down as many ways of seeking support as you can think of. "
                        "Be specific (e.g., instead of 'get support from friends', write 'ask a friend for advice about workload').",
                        key=f"ex4_supportways_{idx}"
                    )
                    answers["support_ways"] = support_ways

                # ---------- Exercise 5 ----------
                if ex_id == 5:
                    st.title("Exercise 5: Staying Well")
                    st.write("""
                    This exercise helps you reflect on how to maintain your well-being, stay calm in adversity,
                    and plan for a balanced and peaceful life.
                    """)

                    st.header("1. Look Back and Feel Proud")
                    achievements = st.text_area("List some achievements you feel proud of from the recent past.", key=f"ex5_ach_{idx}")
                    answers["achievements"] = achievements

                    st.header("2. Preparing for Future Problems")
                    future_response = st.text_area("How can you continue to stay well by preparing better responses to future problems?", key=f"ex5_future_{idx}")
                    answers["future_response"] = future_response

                    st.header("3. Calmness in Adversity")
                    calmness_methods = st.text_area("What helps you remain calm when facing adversity?", key=f"ex5_calm_{idx}")
                    answers["calmness_methods"] = calmness_methods

                    st.header("4. Helping and Mobilizing Support")
                    support_plan = st.text_area("How can you help others and mobilize support in critical circumstances?", key=f"ex5_supportplan_{idx}")
                    answers["support_plan"] = support_plan

                    st.header("5. Plan of Action")
                    action_plan = st.text_area(
                        "Describe your plan of action to stay balanced — how will you manage your energy, time, and emotions?",
                        key=f"ex5_action_{idx}"
                    )
                    answers["action_plan"] = action_plan

                    st.header("6. Self-Care and Burnout Prevention")
                    self_care_activities = st.text_area(
                        "List some self-care activities that help you recharge (e.g., spending time with family, going for a walk, enjoying your favorite meal, etc.).",
                        key=f"ex5_selfcare_{idx}"
                    )
                    answers["self_care_activities"] = self_care_activities

                    st.header("7. Triangle of Peace")
                    triangle_peace = st.text_input("List your three elements of peace (separated by commas):", key=f"ex5_triangle_{idx}")
                    answers["triangle_peace"] = triangle_peace

                    st.header("8. Reviewing and Setting Goals")
                    old_goals = st.text_area("Review your previous personal goals that were not achieved during the workshops.", key=f"ex5_old_{idx}")
                    new_goals = st.text_area("What new goals will you set to keep improving yourself?", key=f"ex5_new_{idx}")
                    answers["old_goals"] = old_goals
                    answers["new_goals"] = new_goals

                # ---------- Submit button ----------
                submit_btn = st.form_submit_button("Submit Report", key=f"submit_{idx}")

                if submit_btn:
                    # required field checks (preserve your earlier logic)
                    missing = []
                    if ex_id == 1:
                        if not (answers.get("main_challenges") or "").strip():
                            missing.append("Question 1 (Main challenges)")
                        if not answers.get("stress_methods"):
                            missing.append("Question 5 (Stress management methods)")
                        if not (answers.get("commit_technique") or "").strip():
                            missing.append("Question 14 (Commit technique)")
                    if ex_id == 2:
                        if not (answers.get("problems_list") or "").strip() or not (answers.get("major_problem_in_control") or "").strip():
                            missing.append("Please fill in at least your problems list and major problem in control.")
                    if ex_id == 3:
                        if not (answers.get("happy_things") or "").strip() or not (answers.get("unhappy_things") or "").strip():
                            missing.append("Please fill in both what makes you happy and unhappy.")

                    if missing:
                        st.error("Please complete the required fields: " + "; ".join(missing))
                    else:
                        append_to_master_csv(w["title"], ex_id, answers)
                        st.success("✅ Your responses have been saved successfully!")
                        st.balloons()
                        st.session_state.submitted_ex[ex_id] += 1
                        mark_completed_for_index(idx)

        # ------------------ CENTER: video and breathing ------------------
        with col2:
            st.subheader("🎥 Workshop Video")
            try:
                st.video(w["file"])
            except Exception:
                st.info(f"(Video file '{w['file']}' not found — add it in the app folder.)")

            # Manual Breathing Exercise button (unique key)
            if st.button("🌬️ Manual Breathing Exercise", key=f"breath_btn_{idx}"):
                # run a short guided breathing sequence (blocking; short)
                guided_breathing(idx, rounds=3, inhale=4, hold=4, exhale=4)

        # ------------------ RIGHT: progress and mark complete ------------------
        with col3:
            st.subheader("📊 Progress")
            if not st.session_state.completed[idx]:
                if st.button(f"Mark '{w['title']}' as Completed", key=f"mark_complete_{idx}"):
                    mark_completed_for_index(idx)
                    st.success(f"{w['title']} marked as completed!")
            else:
                st.success("Completed ✅")

            # overall progress metric
            completed_count = sum(st.session_state.completed)
            total = len(workshops)
            progress_pct = int((completed_count / total) * 100) if total else 0
            st.metric(label="Overall Progress", value=f"{progress_pct}%")

        st.markdown("---")

        # update sidebar after each block (keeps consistent view)
        # (we call completion_sidebar logic inline here instead of separate function to ensure unique IDs)
        # Sidebar content below (but we will render it after the loop to avoid repeated button registration)

# ------------------ Sidebar (progress and download) ------------------
st.sidebar.markdown("---")
st.sidebar.subheader("📊 Learning Progress")
completed_count = sum(st.session_state.completed)
total = len(workshops)
progress_pct = int((completed_count / total) * 100) if total else 0
st.sidebar.write(f"**Completed:** {completed_count}/{total}")
st.sidebar.progress(progress_pct / 100)
st.sidebar.write(f"**Completion Rate:** {progress_pct}%")
st.sidebar.markdown("---")
st.sidebar.write("Tips:")
st.sidebar.write("- Complete each workshop and its exercise to mark progress.")
st.sidebar.write("- Use admin view below to download responses.")
st.sidebar.markdown("---")

# unique-keyed sidebar download button
if os.path.exists(MASTER_CSV := MASTER_CSV):
    # show download button only when file exists
    if st.sidebar.button("📥 Download all responses (CSV)", key="download_all_csv"):
        df = load_master_as_df()
        if df.empty:
            st.sidebar.info("No responses yet.")
        else:
            csv_bytes = df.to_csv(index=False).encode("utf-8")
            st.sidebar.download_button("Download CSV", data=csv_bytes, file_name=MASTER_CSV, mime="text/csv", key="csv_download_button")

# ------------------ Admin view at bottom ------------------
st.markdown("### Admin: Collected Responses")
if st.checkbox("Show all collected responses (admin)", key="admin_show_all"):
    df_all = load_master_as_df()
    if df_all.empty:
        st.info("No responses collected yet.")
    else:
        st.write(f"Total question-answer rows: {len(df_all)}")
        st.dataframe(df_all)
        csv_bytes = df_all.to_csv(index=False).encode("utf-8")
        st.download_button("Download all responses (CSV)", data=csv_bytes, file_name=MASTER_CSV, mime="text/csv", key="admin_csv_dl")

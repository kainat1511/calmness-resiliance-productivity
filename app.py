# =========================================================
# PART 1: CORE SETUP + SESSION STATE + NAVIGATION
# =========================================================

import streamlit as st
import pandas as pd
import numpy as np
from datetime import datetime

# ---------------------------------------------------------
# App Config
# ---------------------------------------------------------
st.set_page_config(
    page_title="Stress Management Platform",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ---------------------------------------------------------
# MENU OPTIONS (single source of truth)
# ---------------------------------------------------------
menu_options = [
    "Dashboard",
    "E-Learning",
    "Assessment",
    "Breathing",
    "Problem Solver",
    "Teamwork",
    "Progress",
    "End"
]

# ---------------------------------------------------------
# SESSION STATE INITIALIZATION (CLEAN & SAFE)
# ---------------------------------------------------------
def init_session_state():
    defaults = {
        "main_menu": menu_options[0],
        "selected_workshop": "1",
        "completed_workshops": set(),
        "assessment_scores": {},
        "breathing_sessions": [],
        "user_progress": {},
    }

    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


init_session_state()

# ---------------------------------------------------------
# STABLE SIDEBAR NAVIGATION (REFINED)
# ---------------------------------------------------------
if st.session_state["main_menu"] not in menu_options:
    st.session_state["main_menu"] = menu_options[0]

current_index = menu_options.index(st.session_state["main_menu"])

selected_page = st.sidebar.radio(
    "Select a page",
    menu_options,
    index=current_index,
    key="main_menu"
)

# ---------------------------------------------------------
# GLOBAL NAVIGATION HELPERS
# ---------------------------------------------------------
def render_prev_next(menu_list):
    """Previous / Next buttons for module navigation."""
    current = st.session_state.get("main_menu", menu_list[0])

    if current not in menu_list:
        return

    idx = menu_list.index(current)

    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        if idx > 0:
            if st.button("◀ Previous Module", key=f"prev_{current}"):
                st.session_state["main_menu"] = menu_list[idx - 1]
                st.experimental_rerun()

    with col2:
        if idx < len(menu_list) - 1:
            if st.button("Next Module ▶", key=f"next_{current}"):
                st.session_state["main_menu"] = menu_list[idx + 1]
                st.experimental_rerun()


def workshop_nav_buttons(next_workshop_id=None):
    """
    Buttons inside each E-Learning workshop.
    Keeps Manual Breathing + Next Workshop logic centralized.
    """
    st.divider()
    col1, col2 = st.columns(2)

    with col1:
        st.button("🌬️ Manual Breathing")

    with col2:
        if next_workshop_id:
            if st.button("➡ Move to Next Workshop"):
                st.session_state["selected_workshop"] = str(next_workshop_id)
                st.experimental_rerun()


def mark_workshop_complete(workshop_id):
    """Marks workshop as completed and unlocks next."""
    st.session_state.completed_workshops.add(str(workshop_id))


def is_workshop_unlocked(workshop_id):
    """Controls workshop locking logic."""
    if workshop_id == "1":
        return True
    prev_id = str(int(workshop_id) - 1)
    return prev_id in st.session_state.completed_workshops
# =========================================================
# PART 2: DASHBOARD + ASSESSMENT + BREATHING
# =========================================================

# ---------------------------------------------------------
# DASHBOARD MODULE
# ---------------------------------------------------------
if st.session_state["main_menu"] == "Dashboard":
    st.title("📊 Dashboard")

    st.markdown("""
    Welcome to the **Stress Management Platform**.
    Track your learning, practice breathing, and monitor progress.
    """)

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            label="Workshops Completed",
            value=len(st.session_state.completed_workshops)
        )

    with col2:
        st.metric(
            label="Assessments Taken",
            value=len(st.session_state.assessment_scores)
        )

    with col3:
        st.metric(
            label="Breathing Sessions",
            value=len(st.session_state.breathing_sessions)
        )

    st.info("Use the sidebar or Next / Previous buttons to navigate.")

    render_prev_next(menu_options)


# ---------------------------------------------------------
# ASSESSMENT MODULE
# ---------------------------------------------------------
elif st.session_state["main_menu"] == "Assessment":
    st.title("📝 Assessment")

    st.markdown("""
    This assessment helps evaluate your current stress level.
    Your responses are saved for progress tracking.
    """)

    # Example assessment (placeholder – your existing questions remain elsewhere)
    q1 = st.radio(
        "How often do you feel stressed?",
        ["Rarely", "Sometimes", "Often", "Almost Always"],
        key="assess_q1"
    )

    q2 = st.radio(
        "How well do you manage stress?",
        ["Very Well", "Moderately", "Poorly"],
        key="assess_q2"
    )

    if st.button("Submit Assessment"):
        score = {
            "q1": q1,
            "q2": q2,
            "submitted_at": datetime.now()
        }
        st.session_state.assessment_scores[len(st.session_state.assessment_scores) + 1] = score
        st.success("Assessment submitted successfully!")

    render_prev_next(menu_options)


# ---------------------------------------------------------
# BREATHING MODULE
# ---------------------------------------------------------
elif st.session_state["main_menu"] == "Breathing":
    st.title("🌬️ Breathing Exercises")

    st.markdown("""
    Practice guided breathing to calm your mind and body.
    """)

    breathing_type = st.selectbox(
        "Choose a breathing technique",
        ["Box Breathing", "4-7-8 Breathing", "Deep Breathing"]
    )

    if breathing_type == "Box Breathing":
        st.write("Inhale 4s → Hold 4s → Exhale 4s → Hold 4s")

    elif breathing_type == "4-7-8 Breathing":
        st.write("Inhale 4s → Hold 7s → Exhale 8s")

    elif breathing_type == "Deep Breathing":
        st.write("Slow inhale through nose → Slow exhale through mouth")

    if st.button("Start Breathing Session"):
        st.session_state.breathing_sessions.append({
            "type": breathing_type,
            "time": datetime.now()
        })
        st.success("Breathing session recorded.")

    render_prev_next(menu_options)
# =========================================================
# PART 3: E-LEARNING MODULE (5 WORKSHOPS + 5 EXERCISES)
# =========================================================

elif st.session_state["main_menu"] == "E-Learning":
    st.title("🎓 E-Learning: Stress Management Workshops")

    # -----------------------------------------------------
    # WORKSHOP DEFINITIONS (SINGLE SOURCE OF TRUTH)
    # -----------------------------------------------------
    workshops = [
        {
            "id": "1",
            "title": "Managing your stress",
            "video": "E:\DOWNLOADS\cpr final\step1.mp4"
        },
        {
            "id": "2",
            "title": "Managing your problem",
            "video": "step2.mp4"
        },
        {
            "id": "3",
            "title": "Keeping Your Focus",
            "video": "step3.mp4"
        },
        {
            "id": "4",
            "title": "Teamwork For Well-Being",
            "video": "step4.mp4"
        },
        {
            "id": "5",
            "title": "Staying Well",
            "video": "step5.mp4"
        },
    ]

    # -----------------------------------------------------
    # WORKSHOP SELECTOR (LOCKED BY PROGRESS)
    # -----------------------------------------------------
    unlocked_workshops = [
        w for w in workshops if is_workshop_unlocked(w["id"])
    ]

    workshop_titles = [w["title"] for w in unlocked_workshops]
    workshop_lookup = {w["title"]: w for w in workshops}

    selected_title = st.selectbox(
        "Select a Workshop",
        workshop_titles
    )

    workshop = workshop_lookup[selected_title]
    workshop_id = workshop["id"]
    st.session_state["selected_workshop"] = workshop_id

    # -----------------------------------------------------
    # WORKSHOP HEADER
    # -----------------------------------------------------
    st.header(f"Workshop {workshop_id}: {workshop['title']}")

    # -----------------------------------------------------
    # WORKSHOP VIDEO
    # -----------------------------------------------------
    st.subheader("📺 Workshop Video")
    st.markdown(
        f"""
        <iframe width="100%" height="400"
        src="{workshop['video']}"
        frameborder="0"
        allowfullscreen></iframe>
        """,
        unsafe_allow_html=True
    )

    # -----------------------------------------------------
    # WORKSHOP EXERCISE (ONE PER WORKSHOP)
    # -----------------------------------------------------
    st.subheader("✍️ Exercise")

    if workshop_id == "1":
        st.markdown("### Exercise 1: Understanding Stress")
        # 🔽 PASTE YOUR ORIGINAL EXERCISE 1 QUESTIONS HERE (UNCHANGED)

    elif workshop_id == "2":
        st.markdown("### Exercise 2: Identifying Stress Triggers")
        # 🔽 PASTE YOUR ORIGINAL EXERCISE 2 QUESTIONS HERE (UNCHANGED)

    elif workshop_id == "3":
        st.markdown("### Exercise 3: Healthy Coping Strategies")
        # 🔽 PASTE YOUR ORIGINAL EXERCISE 3 QUESTIONS HERE (UNCHANGED)

    elif workshop_id == "4":
        st.markdown("### Exercise 4: Relaxation Techniques")
        # 🔽 PASTE YOUR ORIGINAL EXERCISE 4 QUESTIONS HERE (UNCHANGED)

    elif workshop_id == "5":
        st.markdown("### Exercise 5: Building Long-Term Resilience")
        # 🔽 PASTE YOUR ORIGINAL EXERCISE 5 QUESTIONS HERE (UNCHANGED)

    # -----------------------------------------------------
    # PROGRESS / COMPLETE BUTTON
    # -----------------------------------------------------
    st.subheader("✅ Progress")

    if workshop_id not in st.session_state.completed_workshops:
        if st.button("Mark Workshop as Complete"):
            mark_workshop_complete(workshop_id)
            st.success("Workshop marked as complete!")
    else:
        st.success("You have already completed this workshop.")

    # -----------------------------------------------------
    # WORKSHOP NAVIGATION BUTTONS
    # -----------------------------------------------------
    next_workshop_id = None
    if int(workshop_id) < len(workshops):
        next_workshop_id = str(int(workshop_id) + 1)

    workshop_nav_buttons(next_workshop_id=next_workshop_id)

    # -----------------------------------------------------
    # MODULE LEVEL NAVIGATION
    # -----------------------------------------------------
    render_prev_next(menu_options)

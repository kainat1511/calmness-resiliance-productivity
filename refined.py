# ------------------------------- IMPORTS -------------------------------
import streamlit as st
import pandas as pd
import time
from datetime import datetime
import os

# ------------------------------- PAGE CONFIG -------------------------------
st.set_page_config(page_title="CPR Learning Dashboard", layout="wide")

# ------------------------------- UI THEME AND CSS -------------------------------
st.markdown("""
    <style>
    .big-text {
        font-size: 18px;
        line-height: 1.6;
        color: #f0f0f0;
    }
    .card-title {
        font-size: 22px;
        font-weight: bold;
        color: #2f9e44;
    }
    .accent-text {
        color: #ffd43b;
        font-weight: bold;
    }
    .small-muted {
        font-size: 13px;
        color: #aaaaaa;
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------- BREATHING EXERCISE FUNCTION -----------------------
def show_breathing_exercise(prefix_key=""):
    if "breathing_active" not in st.session_state:
        st.session_state.breathing_active = False
    st.markdown("<div style='padding:8px;border-radius:8px;background:rgba(255,255,255,0.02);'>", unsafe_allow_html=True)
    col1, col2 = st.columns([1,1])
    with col1:
        if st.button("▶ Start Breathing", key=f"start_breath_{prefix_key}"):
            st.session_state.breathing_active = True
    with col2:
        if st.button("⏹ Stop", key=f"stop_breath_{prefix_key}"):
            st.session_state.breathing_active = False
    if st.session_state.breathing_active:
        placeholder = st.empty()
        for i in range(4):
            if not st.session_state.breathing_active:
                break
            for phase, seconds in [("Inhale", 4), ("Hold", 4), ("Exhale", 4), ("Pause",4)]:
                for t in range(seconds, 0, -1):
                    placeholder.markdown(f"<h3 style='text-align:center;color:#2a9d8f;'>{phase}... {t}</h3>", unsafe_allow_html=True)
                    time.sleep(1)
        st.session_state.breathing_active = False
        placeholder.markdown("<h4 style='text-align:center;color:#457b9d;'>Session Complete 🌿</h4>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# ------------------------------- SIDEBAR MENU -------------------------------
menu = st.sidebar.radio("Go to", 
    ["Dashboard", "E-Learning", "Assessment", "Breathing", "Problem Solver", "Teamwork", "Progress"], 
    index=0
)
# ------------------------------- DASHBOARD -------------------------------
if menu == "Dashboard":
    # Dashboard content (user-provided)
    st.markdown("""
    <div class='big-text'>
    Workplace stress is an important issue. Young people in particular are struggling with stress, with a staggering
    <span class="accent-text">48% of Gen Z</span> and <span class="accent-text">44% of Millennials</span> reporting that they feel stressed most or all of the time.
    This not only impacts the communities in which we live, but also the places where we work. These rising numbers,
    coupled with the costs associated with lost productivity, highlight the need for urgent action by business leaders.
    <span class='small-muted'>(Deloitte Global Millennial Survey 2020)</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div class='big-text'>
    The <strong>Lancet–World Psychiatric Association Commission (2022)</strong> underscores that protecting mental health in the workplace
    is no longer optional but essential for national resilience.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)

    st.markdown("""
    <div class='big-text'>
    This application is based upon <strong>interactive learning models</strong> and provides an opportunity for learning in an informal and confidential way,
    improving your skills and confidence according to a schedule that suits you. It takes into account your cultural and professional ecosystem,
    which at times is the source of psychosocial pressures but can also provide useful clues to address these issues.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div class='big-text'>
    The application is loosely based on principles of <strong>Cognitive Behaviour Therapy (CBT)</strong>, <strong>adaptive leadership</strong>,
    and <strong>problem-solving practices</strong>.
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div class='card-title'>📘 This tool will provide you:</div>
    <ul class='big-text'>
        <li>Orientation about adversity and stress, and training to manage stress.</li>
        <li>Strategies for practical problems (e.g., stressful work environments, career changes, family conflict).</li>
        <li>Behavioural activation and encouragement of a positive mindset to avoid cyclical adversity.</li>
        <li>Strengthening of social support to promote psychological wellbeing.</li>
    </ul>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div class='card-title'>💡 What makes this application unique?</div>
    <ul class='big-text'>
        <li>Based on <strong>world-class research</strong> authenticated by major international organisations.</li>
        <li>Integrates organisational psychology, management, public administration, and CBT.</li>
        <li>Considers cultural, societal and professional ecosystems and lessons from traditional wisdom.</li>
        <li>Enriched by iterative learning from previous cohorts and training institutions.</li>
    </ul>
    """, unsafe_allow_html=True)

    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("""
    <div class='card-title'>🌟 Expected Takeaways</div>
    <div class='big-text'>
    CPR for work will bring back life and purpose to our professional lives — just like the CPR procedure restores a struggling human body.
    The application has been developed by psychologists, managers and developers with field experience across many countries and sectors.
    </div>
    """, unsafe_allow_html=True)

# ------------------------------- E-LEARNING MODULE -------------------------------
# Define the five modules and their exercises (titles you confirmed)
workshops = [
    {"id": 1, "title": "1. Managing Your Stress", "desc": "Learn how to identify stress triggers and practical coping techniques.", "file": "managing_stress.mp4", "exercise": "Exercise 1: Personal stress triggers"},
    {"id": 2, "title": "2. Managing Your Problem", "desc": "Strategies for approaching everyday challenges and action planning.", "file": "managing_problem.mp4", "exercise": "Exercise 2: Problem tree and small steps"},
    {"id": 3, "title": "3. Keeping Your Focus", "desc": "Stay motivated, manage distractions and keep doing the important tasks.", "file": "keeping_focus.mp4", "exercise": "Exercise 3: Focus plan and distraction log"},
    {"id": 4, "title": "4. Teamwork for Well-being", "desc": "Tools for better team support, role clarity and shared problem solving.", "file": "teamwork_wellbeing.mp4", "exercise": "Exercise 4: Team action and listening practice"},
    {"id": 5, "title": "5. Staying Well", "desc": "Sustaining wellbeing through routines and social support.", "file": "staying_well.mp4", "exercise": "Exercise 5: Personal wellbeing checklist"},
]

# Initialize session state trackers for progress
if "watched_videos" not in st.session_state:
    st.session_state.watched_videos = {str(w["id"]): False for w in workshops}
if "submitted_exercises" not in st.session_state:
    st.session_state.submitted_exercises = {str(w["id"]): False for w in workshops}
if "module_completed" not in st.session_state:
    st.session_state.module_completed = {str(w["id"]): False for w in workshops}

# Utility to compute overall progress
def compute_progress():
    total = len(workshops)
    completed = sum(1 for v in st.session_state.module_completed.values() if v)
    return int((completed / total) * 100) if total else 0

# E-Learning page
if menu == "E-Learning":
    st.header("🎓 E-Learning — CPR modules")
    st.markdown("Choose a module, watch the short video, do the breathing exercise, and submit the short exercise below each video.")
    st.markdown("---")

    # Show overall progress bar at top of E-Learning page
    prog = compute_progress()
    st.subheader(f"Overall learning progress: {prog}%")
    st.progress(prog / 100)

    for w in workshops:
        wid = str(w["id"])
        with st.expander(w["title"], expanded=False):
            st.subheader(w["title"])
            st.write(w["desc"])

            # Show video if file exists, else placeholder info
            if os.path.exists(w["file"]):
                try:
                    st.video(w["file"])
                except Exception:
                    st.info("Video could not be played — file might be corrupted.")
            else:
                st.info(f"Video file not found: {w['file']} (you can upload it to the app folder).")

            # Provide a manual 'Mark as watched' control (browsers don't provide playback hooks reliably)
            if not st.session_state.watched_videos.get(wid, False):
                if st.button("Mark video as watched", key=f"mark_watched_{wid}"):
                    st.session_state.watched_videos[wid] = True
                    st.success("Marked as watched. Now complete the exercise below to finish the module.")
            else:
                st.info("✅ Video marked as watched.")

            # Breathing exercise for this module
            try:
                show_breathing_exercise(prefix_key=f"module_{wid}")
            except Exception:
                pass

            st.markdown("---")
            st.markdown(f"**{w['exercise']}**")

            # Exercise form (short)
            form_key = f"exercise_form_{wid}"
            with st.form(key=form_key):
                answer = st.text_area("Your answer / notes (short):", height=120, key=f"ans_{wid}")
                submitted = st.form_submit_button("Submit exercise")
                if submitted:
                    # mark exercise submitted
                    st.session_state.submitted_exercises[wid] = True
                    st.success("Exercise submitted. Well done!")

                    # If both watched + submitted -> mark module complete automatically
                    if st.session_state.watched_videos.get(wid, False) and st.session_state.submitted_exercises.get(wid, False):
                        if not st.session_state.module_completed.get(wid, False):
                            st.session_state.module_completed[wid] = True
                            st.success("🎉 Great work — you have completed this module! Keep up the momentum.")
                            # motivational text
                            st.markdown("> 🌟 Keep building your calm and confidence — small daily steps add up.")
                            # rerun to update overall progress UI (use st.rerun as requested)
                            try:
                                st.rerun()
                            except Exception:
                                # in some contexts rerun may be restricted; ignore safely
                                pass

    # After listing modules, show detailed progress table
    st.markdown("### Module status")
    status_rows = []
    for w in workshops:
        wid = str(w["id"])
        status = "Completed" if st.session_state.module_completed.get(wid) else ("Watched" if st.session_state.watched_videos.get(wid) else "Not started")
        status_rows.append({"Module": w["title"], "Status": status})
    st.table(pd.DataFrame(status_rows))
# ------------------------------- ASSESSMENT PAGE -------------------------------
if menu == "Assessment":
    st.header("🧠 Self-Reflection & Assessment")
    st.markdown("""
    Use this short self-assessment to reflect on your current stress level and coping ability.
    Your responses are private and meant for self-awareness only.
    """)
    st.markdown("---")

    with st.form("assessment_form"):
        q1 = st.slider("How often do you feel stressed at work?", 0, 10, 5)
        q2 = st.slider("How confident are you in managing difficult situations?", 0, 10, 5)
        q3 = st.slider("How supported do you feel by your team or manager?", 0, 10, 5)
        q4 = st.slider("How often do you take breaks to recharge?", 0, 10, 5)
        submitted = st.form_submit_button("View Feedback")

        if submitted:
            score = (q2 + q3 + q4) - q1
            st.markdown("---")
            if score >= 20:
                st.success("🌿 You appear to have a **healthy coping balance**. Continue maintaining supportive routines.")
            elif 10 <= score < 20:
                st.warning("⚖️ You have a **moderate balance** — you may benefit from consistent stress management practices.")
            else:
                st.error("💭 Your responses show **signs of strain**. Try using breathing exercises and discuss concerns with peers or mentors.")
            st.markdown("> Remember: It’s okay to pause, reflect, and ask for help when you need it.")


# ------------------------------- BREATHING PAGE -------------------------------
if menu == "Breathing":
    st.header("🌬️ Guided Breathing Exercises")
    st.markdown("Take a few minutes to breathe and calm your nervous system. Click **Start Breathing** to begin the animation.")
    st.markdown("---")
    show_breathing_exercise(prefix_key="main_page")
    st.markdown("<br/>", unsafe_allow_html=True)
    st.markdown("> 🌿 *Tip:* Even 1–2 minutes of deep breathing can lower stress and help you refocus.*")


# ------------------------------- PROBLEM SOLVER -------------------------------
if menu == "Problem Solver":
    st.header("🧩 Problem-Solving Practice")
    st.markdown("""
    This space helps you organize a challenge you’re facing using **structured reflection**.
    Write freely — the goal is clarity, not perfection.
    """)

    with st.form("problem_form"):
        problem = st.text_area("1️⃣ Describe your main problem or challenge:", height=120)
        causes = st.text_area("2️⃣ What do you think causes or worsens it?", height=100)
        actions = st.text_area("3️⃣ What small actions could you take to begin addressing it?", height=100)
        support = st.text_area("4️⃣ Who could support or guide you?", height=80)
        submitted = st.form_submit_button("Save Reflection")

        if submitted:
            if problem.strip():
                st.success("✅ Your reflection has been saved for this session.")
                st.markdown("> 🌟 *Great work! You’ve taken the first step toward practical problem-solving.*")
            else:
                st.warning("Please describe your problem before saving.")

    st.markdown("<br/>", unsafe_allow_html=True)
    st.info("💡 *Remember: identifying the real problem often brings you halfway to the solution.*")


# ------------------------------- TEAMWORK FOR WELLBEING -------------------------------
if menu == "Teamwork":
    st.header("🤝 Teamwork for Well-being")
    st.markdown("""
    Building supportive relationships is essential for mental health and workplace productivity.
    Explore the prompts below to strengthen your teamwork mindset.
    """)
    st.markdown("---")

    with st.expander("💬 Reflective Prompts"):
        st.markdown("""
        - How do you usually respond to a colleague in distress?
        - What’s one way you can make your team environment safer or kinder?
        - What communication habits could be improved for better collaboration?
        """)

    st.markdown("<br/>", unsafe_allow_html=True)

    st.markdown("### Mini Team Practice")
    team_goal = st.text_input("Set one small action for your team this week:")
    if st.button("Save Team Goal"):
        if team_goal.strip():
            st.success(f"✅ Team goal saved: *{team_goal}*")
            st.markdown("> 🌟 *Team support begins with one caring action. Great start!*")
        else:
            st.warning("Please enter a goal before saving.")

    st.markdown("<br/>", unsafe_allow_html=True)
    st.info("💡 *Stronger teams create safer spaces for everyone — emotional safety fuels performance.*")
# ------------------------------- PROGRESS PAGE -------------------------------
if menu == "Progress":
    st.header("📊 Your Learning Progress Overview")
    st.markdown("""
    Review how far you’ve come in your CPR learning journey.  
    Modules marked as completed include both a watched video and a submitted exercise.
    """)
    st.markdown("---")

    # Compute updated progress values
    prog = 0
    if "module_completed" in st.session_state:
        total = len(st.session_state.module_completed)
        done = sum(1 for v in st.session_state.module_completed.values() if v)
        prog = int((done / total) * 100) if total else 0

    st.subheader(f"Overall Completion: {prog}%")
    st.progress(prog / 100)

    # Detailed table
    if "module_completed" in st.session_state:
        details = []
        for k, v in st.session_state.module_completed.items():
            title = next((w["title"] for w in workshops if str(w["id"]) == k), f"Module {k}")
            status = "✅ Completed" if v else "⏳ In Progress" if st.session_state.watched_videos.get(k) else "Not started"
            details.append({"Module": title, "Status": status})
        st.table(pd.DataFrame(details))

    # Motivational feedback
    if prog == 100:
        st.success("🎉 Congratulations! You’ve completed all modules — keep practicing mindfulness daily.")
        st.markdown("> 🌈 *Well done! Consistent small efforts build long-term resilience.*")
    elif prog >= 60:
        st.info("💪 You’re making great progress! Keep going — you’re over halfway there.")
    elif prog > 0:
        st.warning("📘 You’ve started — now aim to complete a few more modules this week!")
    else:
        st.markdown("🚀 Ready to begin? Head to the **E-Learning** section to start your first module.")

# ------------------------------- END OF APP -------------------------------
st.markdown("<br/><hr/>", unsafe_allow_html=True)
st.markdown(
    "<div style='text-align:center;font-size:14px;color:#888;'>"
    "© 2025 CPR Learning Dashboard — Developed for interactive workplace wellbeing."
    "</div>",
    unsafe_allow_html=True
)
# practice2_fixed.py - Part 4/4
# ------------------------------- PROGRESS PAGE -------------------------------
if menu == "Progress":
    st.header("📊 Your Learning Progress Overview")
    st.markdown("Modules marked completed have: watched video, passed the quiz, and submitted the exercise.")
    st.markdown("---")

    prog = compute_progress()
    st.subheader(f"Overall Completion: {prog}%")
    st.progress(prog / 100)

    # Detailed breakdown
    rows = []
    for w in workshops:
        wid = str(w["id"])
        title = w["title"]
        completed = st.session_state.module_completed.get(wid, False)
        watched = st.session_state.watched_videos.get(wid, False)
        quiz = st.session_state.quiz_scores.get(wid, 0)
        ex_sub = st.session_state.submitted_exercises.get(wid, False)
        status = "✅ Completed" if completed else ("🟡 In progress" if watched or ex_sub else "Not started")
        rows.append({"Module": title, "Status": status, "Quiz": f"{quiz}%", "Exercise submitted": ex_sub})
    st.table(pd.DataFrame(rows))

    # Motivational message
    if prog == 100:
        st.success("🎉 Amazing — you've completed the full program. Keep practicing daily!")
    elif prog >= 60:
        st.info("💪 Very good progress — you are over halfway through.")
    elif prog > 0:
        st.warning("📘 You have started — try completing one more module this week.")
    else:
        st.markdown("🚀 Ready to start? Go to E-Learning to begin your first module.")

# ------------------------------- END -------------------------------
st.markdown("<br/><hr/>", unsafe_allow_html=True)
st.markdown("<div style='text-align:center;color:#d6e6f2;font-size:12px;'>© 2025 CPR Learning — interactive workplace wellbeing</div>", unsafe_allow_html=True)

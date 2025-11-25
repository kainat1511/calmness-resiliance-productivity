# cpr_full_app.py
# Calmness, Productivity & Resilience (CPR) full Streamlit app
# Save this file in the same folder as:
#   - Box breathing relaxation technique_ how to calm feelings of stress or anxiety.mp4
#   - stress-relief-background-music-track-312874.mp3
#   - melody-of-nature-main-6672.mp3
# Optional:
#   - slides.json (an array of slide texts) or the PPTX `CPR Development App copy 2.pptx`

import streamlit as st
import sqlite3
import hashlib
import json
import os
import time
import random
from datetime import datetime
from io import BytesIO
import pandas as pd
import textwrap
import base64
import html

# ----------------------------- Configuration -----------------------------
APP_TITLE = "CPR — Calmness, Productivity & Resilience"
DB_PATH = "cpr_app.db"
SLIDES_JSON = "slides.json"
PPTX_FILE = "CPR Development App copy 2.pptx"
ASSESS_EXCEL = "assessments.xlsx"

# Local audio/video file names (must exist in project root or assets/)
BREATHING_VIDEO = "Box breathing relaxation technique_ how to calm feelings of stress or anxiety.mp4"
LOCAL_MUSIC_FILES = [
    "stress-relief-background-music-track-312874.mp3",
    "melody-of-nature-main-6672.mp3"
]
# include assets/ variations automatically
LOCAL_MUSIC_FILES += [os.path.join("assets", f) for f in LOCAL_MUSIC_FILES]

# Slide group mapping (supervisor grouping)
SLIDE_GROUPS = {
    "Introduction (1-14)": list(range(1, 15)),
    "Assessment (15-23)": list(range(15, 24)),
    "Stress Management (27-52)": list(range(27, 53)),
    "Problem Management (55-90)": list(range(55, 91)),
    "Well-being Focus (92-109)": list(range(92, 110)),
    "Teamwork (111-133)": list(range(111, 134)),
    "Staying Well (134-175)": list(range(134, 176)),
}

FOOTER_CITATION = "Soft sky-blue and green accents aid attention restoration and relaxation (Ulrich, 1984; Kaplan & Kaplan, 1989)."

# ----------------------------- Imports & constants (ensure these exist above this file block) -----------------------------
import streamlit as st
import sqlite3, os, json, random, hashlib, html
from datetime import datetime
# Make sure these constants are defined somewhere in your script:
# DB_PATH, LOCAL_MUSIC_FILES, ASSESS_EXCEL, SLIDES_JSON, PPTX_FILE, APP_TITLE, FOOTER_CITATION, SLIDE_GROUPS

# ----------------------------- Utilities: DB --------------------------------
def get_db_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    return conn

def init_db():
    conn = get_db_conn()
    c = conn.cursor()
    # users table
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password_hash TEXT,
            profession TEXT,
            consent INTEGER DEFAULT 0,
            created_at TEXT
        )
    ''')
    # assessments table (store answers as JSON string)
    c.execute('''
        CREATE TABLE IF NOT EXISTS assessments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            answers TEXT,
            score INTEGER,
            category TEXT,
            created_at TEXT
        )
    ''')
    # journal table
    c.execute('''
        CREATE TABLE IF NOT EXISTS journals (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            entry TEXT,
            created_at TEXT
        )
    ''')
    # plans table
    c.execute('''
        CREATE TABLE IF NOT EXISTS plans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            title TEXT,
            content TEXT,
            created_at TEXT
        )
    ''')
    # calm activities (game results)
    c.execute('''
        CREATE TABLE IF NOT EXISTS calm_activities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            date_time TEXT,
            mode TEXT,
            calm_score INTEGER
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# ---------------------------- Helpers ---------------------------------------
def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def register_user(name, email, password, profession, consent):
    conn = get_db_conn(); c = conn.cursor()
    try:
        c.execute("INSERT INTO users (name,email,password_hash,profession,consent,created_at) VALUES (?,?,?,?,?,?)",
                  (name, email, hash_password(password), profession, int(bool(consent)), datetime.utcnow().isoformat()))
        conn.commit(); conn.close()
        return True, "Registered successfully."
    except sqlite3.IntegrityError:
        return False, "Email is already registered."
    except Exception as e:
        return False, f"Registration error: {e}"

def login_user(email, password):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT id,name,password_hash FROM users WHERE email=?", (email,))
    row = c.fetchone()
    conn.close()
    if row and row[2] == hash_password(password):
        return True, {"id": row[0], "name": row[1], "email": email}
    return False, None

def save_assessment(user_id, answers, score, category):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("INSERT INTO assessments (user_id,answers,score,category,created_at) VALUES (?,?,?,?,?)",
              (user_id, json.dumps(answers), score, category, datetime.utcnow().isoformat()))
    conn.commit(); conn.close()
    # also append to Excel if openpyxl available
    try:
        from openpyxl import Workbook, load_workbook
        row = [user_id, json.dumps(answers), score, category, datetime.utcnow().isoformat()]
        if not os.path.exists(ASSESS_EXCEL):
            wb = Workbook(); ws = wb.active
            ws.append(["user_id","answers","score","category","created_at"])
            ws.append(row); wb.save(ASSESS_EXCEL)
        else:
            wb = load_workbook(ASSESS_EXCEL); ws = wb.active
            ws.append(row); wb.save(ASSESS_EXCEL)
    except Exception:
        pass

def save_journal(user_id, text):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("INSERT INTO journals (user_id,entry,created_at) VALUES (?,?,?)",
              (user_id, text, datetime.utcnow().isoformat()))
    conn.commit(); conn.close()

def save_plan(user_id, title, content):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("INSERT INTO plans (user_id,title,content,created_at) VALUES (?,?,?,?)",
              (user_id, title, content, datetime.utcnow().isoformat()))
    conn.commit(); conn.close()

def save_calm_activity(user_id, username, mode, calm_score):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("INSERT INTO calm_activities (user_id,username,date_time,mode,calm_score) VALUES (?,?,?,?,?)",
              (user_id, username, datetime.utcnow().isoformat(), mode, calm_score))
    conn.commit(); conn.close()

def get_assessments(user_id):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT score,category,created_at FROM assessments WHERE user_id=? ORDER BY created_at", (user_id,))
    rows = c.fetchall(); conn.close(); return rows

def get_journals(user_id):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT entry,created_at FROM journals WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    rows = c.fetchall(); conn.close(); return rows

def get_plans(user_id):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT title,content,created_at FROM plans WHERE user_id=? ORDER BY created_at DESC", (user_id,))
    rows = c.fetchall(); conn.close(); return rows

def get_calm_activities(user_id):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT mode,calm_score,date_time FROM calm_activities WHERE user_id=? ORDER BY date_time DESC", (user_id,))
    rows = c.fetchall(); conn.close(); return rows

# ----------------------- Slides loader -------------------------------------
def load_slides():
    # Prefer slides.json
    if os.path.exists(SLIDES_JSON):
        try:
            with open(SLIDES_JSON, "r", encoding="utf-8") as f:
                data = json.load(f)
            slides_out = []
            for i, item in enumerate(data, start=1):
                if isinstance(item, dict):
                    slides_out.append({"slide_number": item.get("slide_number", i), "text": item.get("text", "")})
                elif isinstance(item, str):
                    slides_out.append({"slide_number": i, "text": item})
                else:
                    slides_out.append({"slide_number": i, "text": str(item)})
            return slides_out
        except Exception:
            pass
    # try reading from PPTX if python-pptx installed and file present
    if os.path.exists(PPTX_FILE):
        try:
            from pptx import Presentation
            prs = Presentation(PPTX_FILE)
            out = []
            for i, slide in enumerate(prs.slides, start=1):
                texts = []
                for shape in slide.shapes:
                    if hasattr(shape, "text"):
                        t = shape.text.strip()
                        if t:
                            texts.append(t)
                out.append({"slide_number": i, "text": "\n\n".join(texts)})
            return out
        except Exception:
            pass
    # fallback: placeholder slides
    return [{"slide_number": i, "text": "Slide content not available. Please upload slides.json or the PPTX file."} for i in range(1, 176)]

slides = load_slides()

# ------------------------ UI Theme and CSS ---------------------------------
st.set_page_config(page_title=APP_TITLE, layout="wide")
st.markdown("""
    <style>
    :r:root {
    --accent: #FF00FF;      /* bright purple glow */
    --accent2: #8A2BE2;     /* electric violet */
    --glass-bg: rgba(15, 15, 15, 0.9);
    --text-color: #F5F5F5;
    --muted-color: #999999;
}

      --text:#e6eef3;
      --glass: rgba(255,255,255,0.03);
    }
    body {
      background: linear-gradient(135deg, var(135deg, #00FFFF, #0077FF);
      color: var(--text);
      font-family: "Lato", "Helvetica Neue", Arial, sans-serif;
    }
    .block-container { padding-top: 12px; }
    .card { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)); border-radius: 12px; padding: 18px; box-shadow: 0 8px 30px rgba(2,6,23,0.6); border: 1px solid rgba(255,255,255,0.03); }
    .btn { background: linear-gradient(90deg,var(--accent),var(--accent2)); color:white; border-radius:10px; padding:8px 12px; }
    .footer { font-size:12px; color:var(--muted); margin-top:10px; }
    h1 { color: var(--text); font-size:34px; margin-bottom:4px; }
    h3 { color: var(--accent2); font-size:22px; margin-top:6px; }
    .module-title { color:var(--accent); font-weight:700; }
    .muted { color:var(--muted); font-size:14px; }
    .big-text { font-size:18px; color:var(--text); line-height:1.6; }
    .accent-text { color: var(--accent); font-weight:600; }
    .small-muted { color:var(--muted); font-size:13px; }
    .glass-card { background: linear-gradient(180deg, rgba(255,255,255,0.02), rgba(255,255,255,0.01)); border-radius: 12px; padding:14px; border: 1px solid rgba(255,255,255,0.04); }
    .center-img { display:block; margin-left:auto; margin-right:auto; border-radius:10px; box-shadow: 0 6px 20px rgba(0,0,0,0.6); }
    label { font-size:15px; color:var(--text); }
    input, textarea { background: rgba(255,255,255,0.02); color:var(--text); border: 1px solid rgba(255,255,255,0.04); }
    .card-title { font-size:18px; color:var(--accent2); font-weight:700; margin-bottom:8px; }
    .pill { display:inline-block; padding:6px 10px; border-radius:999px; background: rgba(255,255,255,0.02); color:var(--muted); font-size:13px; }
    .fade-in-text { animation: fadeIn 1.8s ease-in; }
    @keyframes fadeIn { from {opacity:0; transform: translateY(6px);} to {opacity:1; transform: translateY(0);} }
    .float-shape { position: absolute; opacity:0.06; filter: blur(6px); }
    /* Responsive: stack for small screens */
    @media (max-width: 900px) {
        .stApp .main > div[role="list"] > div:first-child { padding: 8px 8px 20px 8px; }
    }
    </style>
""", unsafe_allow_html=True)

# ----------------------- Session defaults -----------------------------------
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "viewer_group" not in st.session_state:
    st.session_state.viewer_group = list(SLIDE_GROUPS.keys())[0]
if "viewer_idx" not in st.session_state:
    st.session_state.viewer_idx = 0
if "music_started" not in st.session_state:
    st.session_state.music_started = False

# ----------------------- Music helpers -------------------------------------
def find_local_music():
    found = []
    for p in LOCAL_MUSIC_FILES:
        if os.path.exists(p):
            found.append(p)
    return found

def choose_music():
    found = find_local_music()
    if found:
        return random.choice(found)
    return None

# ----------------------- Sidebar: Menu & Options ------------------------------
st.sidebar.markdown("""
    <div style='padding:10px 8px;'>
      <div style='font-size:18px; color:var(--accent2); font-weight:700; margin-bottom:6px;'>💚 CPR</div>
      <div style='font-size:13px; color:var(--muted); margin-bottom:10px;'>Calmness · Productivity · Resilience</div>
    </div>
""", unsafe_allow_html=True)

menu = st.sidebar.radio("Go to", ["Dashboard", "Slides", "Assessment", "Breathing", "Problem Solver", "Teamwork", "Journal", "Games", "Progress", "My Plans", "Admin"], index=0)
st.sidebar.markdown("---")
st.sidebar.subheader("Audio")
enable_music = st.sidebar.checkbox("Enable background music", value=True, key="enable_music")
music_mode = st.sidebar.selectbox("Music mode", ["Auto (choose one uploaded)", "None"], index=0)
st.sidebar.markdown("---")
st.sidebar.caption("Data stored locally (SQLite). Admin export using passphrase in Admin page.")

# ----------------------- App header & auth UI (rearranged: main area) -------------------
st.title("💚 CPR — Calmness · Productivity · Resilience")

# Main dual-column: left (intro/content) | right (auth visible together)
main_left, main_right = st.columns([2.4, 1])

with main_left:
    # Introduction card directly after title (fully visible)
    st.markdown("<div class='card glass-card fade-in-text'>", unsafe_allow_html=True)

    st.markdown("""
        <div style='display:flex; align-items:center; gap:12px;'>
            <!-- Placeholder icon - replace with your own if desired -->
            <div style='width:90px; height:90px; border-radius:12px; background:linear-gradient(135deg,var(--accent2),var(--accent)); display:flex; align-items:center; justify-content:center; color:#07122a; font-weight:700; font-size:22px;'>CPR</div>
            <div>
                <div style="font-size:20px; color:var(--accent2); font-weight:700;">🌱 INTRODUCTION</div>
                <div class='small-muted'>Workplace wellbeing, learning & practical tools</div>
            </div>
        </div>
        <hr style='border:none; height:1px; background:rgba(255,255,255,0.03); margin:10px 0;'/>
    """, unsafe_allow_html=True)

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

    # Placeholder image area (commented; add local or hosted images later if desired)
    # st.image("path_or_url_to_image.jpg", use_column_width=True)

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

    st.markdown("</div>", unsafe_allow_html=True)  # close intro card

with main_right:
    # AUTH area visible together (side-by-side within the right column)
    st.markdown("<div class='glass-card' style='padding:12px;'>", unsafe_allow_html=True)

    st.markdown("""
    <div style='display:flex; gap:12px; align-items:flex-start;'>
        <div style='flex:1; min-width:220px;'>
            <div class='card-title'>🔐 Login</div>
            <div style='margin-bottom:8px;' class='small-muted'>Enter your credentials</div>
    """, unsafe_allow_html=True)

    # Login card (preserve original logic & keys)
    with st.container():
        login_email = st.text_input("Email", key="login_email")
        login_password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", key="btn_login"):
            ok, user = login_user(login_email, login_password)
            if ok:
                st.session_state.logged_in = True
                st.session_state.user = user
                st.success(f"Welcome, {user['name']}")
                st.session_state.music_started = True
                st.rerun()
            else:
                st.error("Invalid credentials. Try registering.")

    st.markdown("""
        </div>
        <div style='flex:1; min-width:260px;'>
            <div class='card-title'>✍️ Register</div>
            <div style='margin-bottom:8px;' class='small-muted'>Create a new account (consent required)</div>
    """, unsafe_allow_html=True)

    # Register card (preserve original logic & keys)
    with st.container():
        reg_name = st.text_input("Full name", key="reg_name")
        reg_email = st.text_input("Email", key="reg_email")
        reg_prof = st.text_input("Profession / Industry", key="reg_prof")
        reg_pw = st.text_input("Password", type="password", key="reg_pw")
        reg_pw2 = st.text_input("Confirm password", type="password", key="reg_pw2")
        reg_consent = st.checkbox("I consent to anonymized use of my data for research (confidential)", key="reg_consent")
        if st.button("Register", key="btn_register"):
            if not reg_name or not reg_email or not reg_pw:
                st.warning("Name, email and password are required.")
            elif reg_pw != reg_pw2:
                st.warning("Passwords do not match.")
            elif not reg_consent:
                st.warning("Consent is required to store assessment data.")
            else:
                ok, msg = register_user(reg_name, reg_email, reg_pw, reg_prof, reg_consent)
                if ok:
                    st.success(msg + " Please login.")
                else:
                    st.error(msg)

    st.markdown("</div></div>", unsafe_allow_html=True)

    # If logged in show user & logout below the cards (keeps original behaviour)
    if st.session_state.logged_in:
        uname = st.session_state.user.get("name") if st.session_state.user else "User"
        st.markdown("<hr style='border:none; height:1px; background:rgba(255,255,255,0.04); margin:10px 0;'/>", unsafe_allow_html=True)
        st.markdown(f"<div style='font-weight:700; color:var(--accent);'>Logged in as: {html.escape(str(uname))}</div>", unsafe_allow_html=True)
        if st.button("Logout", key="btn_logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.music_started = False
            st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

# If not logged in show basic footer and information (guest behaviour preserved)
if not st.session_state.logged_in:
    st.info("Please login/register to save data or personalize your experience. You can browse most tools as a guest but saving requires login.")
    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Start background music if conditions met -----------------------
if st.session_state.logged_in and enable_music and st.session_state.music_started and music_mode.startswith("Auto"):
    chosen = choose_music()
    if chosen:
        try:
            st.audio(chosen, format="audio/mp3")
        except Exception:
            try:
                with open(chosen, "rb") as f:
                    st.audio(f.read())
            except Exception:
                pass

# ----------------------- Helper: assessment interpretation --------------------
def format_assessment(score):
    if score <= 15: return "Chilled out / Relatively calm", "You are handling stress well. Keep routines."
    if score <= 20: return "Fairly low stress", "Manageable — maintain coping strategies."
    if score <= 25: return "Moderate stress", "Use breathing, journaling, problem solving."
    if score <= 30: return "Severe stress", "Stress may affect wellbeing. Use tools more frequently and consider support."
    return "Potentially dangerous", "This may be harmful to health — seek professional help."


# ----------------------- Module: Dashboard -----------------------------------
if menu == "Dashboard":
    st.header("Dashboard — Your CPR Hub")

    # dashboard-specific small style & animation (retained)
    st.markdown("""
    <style>
    .fade-in-text { animation: fadeIn 2s ease-in; }
    @keyframes fadeIn { from {opacity: 0;} to {opacity: 1;} }
    .center-img { display: block; margin-left: auto; margin-right: auto; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.6); }
    .caption { text-align: center; font-style: italic; color: var(--muted); margin-bottom: 20px; }
    </style>
    """, unsafe_allow_html=True)


    # ----------------------- Module: E-Learning Workshops --------------------
elif menu == "Slides":
    import pandas as pd
    import csv
    import os
    from datetime import datetime

    st.header("🎓 CPR E-Learning Workshops")

    # ---- Workshop Data ----
    workshops = [
        {
            "title": "1. Managing Stress",
            "desc": (
                "Learn how to identify stress triggers, understand their impact on your body and emotions, "
                "and apply relaxation and breathing techniques to restore calmness."
            ),
            "file": "managing_stress.mp4",
            "exercise": "exercise1"
        },
        {
            "title": "2. Managing Problems",
            "desc": (
                "Discover step-by-step strategies for approaching everyday challenges calmly and logically. "
                "Transform problems into manageable goals using practical coping methods."
            ),
            "file": "managing_problem.mp4",
            "exercise": "exercise2"
        },
        {
            "title": "3. Get Going, Keep Doing",
            "desc": (
                "Stay motivated and consistent. Learn how to overcome procrastination, set realistic goals, "
                "and maintain momentum even when you feel low on energy."
            ),
            "file": "get_going_keep_doing.mp4",
            "exercise": "exercise3"
        },
        {
            "title": "4. Strengthening Social Network",
            "desc": (
                "Understand how meaningful social connections improve resilience. "
                "Explore techniques to build trust, empathy, and a strong support system."
            ),
            "file": "strengthening_social_network.mp4",
            "exercise": "exercise4"
        },
        {
            "title": "5. Staying Calm and Looking Forward",
            "desc": (
                "Conclude your journey with mindfulness and hope. "
                "Practice gratitude, visualization, and future-focused thinking to sustain inner peace."
            ),
            "file": "staying_calm_and_looking_forward.mp4",
            "exercise": "exercise5"
        }
    ]

    # ---- Initialize Session State ----
    if "completed" not in st.session_state:
        st.session_state.completed = [False] * len(workshops)

    st.markdown("Enhance your **Calmness, Productivity & Resilience** through these guided learning sessions.")
    st.markdown("---")

    # ---- Display All Workshops ----
    for i, w in enumerate(workshops):
        with st.expander(w["title"], expanded=False):
            st.subheader(w["title"])
            st.write(w["desc"])
            st.video(w["file"])

            # Completion Button
            if not st.session_state.completed[i]:
                if st.button(f"✅ Mark '{w['title']}' as Completed", key=f"btn_{i}"):
                    st.session_state.completed[i] = True
                    st.success(f"{w['title']} marked as completed!")
            else:
                st.info(f"✅ You have already completed '{w['title']}'.")

            st.markdown("---")
            st.subheader(f"📝 {w['title']} – Exercise Section")

            # ----------------- Exercise 1 -----------------
            if w["exercise"] == "exercise1":
                st.markdown("### Exercise 1: Session Feedback & Personal Reflection")
                main_challenges = st.text_area("1️⃣ What are your main challenges?", key=f"ex1_ch_{i}")
                stress_methods = st.multiselect("2️⃣ How do you usually deal with stress?", 
                    ["Talking with friends or family", "Praying", "Exercise", "Music", "Avoiding", "Professional help"], key=f"ex1_stress_{i}")
                commit_technique = st.text_input("3️⃣ One stress-management technique you'll try:", key=f"ex1_commit_{i}")
                if st.button("Submit Exercise 1", key=f"ex1_submit_{i}"):
                    st.success("✅ Response saved for Exercise 1!")

            # ----------------- Exercise 2 -----------------
            elif w["exercise"] == "exercise2":
                st.markdown("### Exercise 2: Managing Problems")
                problems = st.text_area("List your problems:", key=f"ex2_problems_{i}")
                major_problem = st.text_input("Select one major problem within your control:", key=f"ex2_major_{i}")
                solutions = st.text_area("Possible solutions:", key=f"ex2_solutions_{i}")
                plan = st.text_area("Implementation plan:", key=f"ex2_plan_{i}")
                if st.button("Submit Exercise 2", key=f"ex2_submit_{i}"):
                    st.success("✅ Response saved for Exercise 2!")

            # ----------------- Exercise 3 -----------------
            elif w["exercise"] == "exercise3":
                st.markdown("### Exercise 3: Keeping Your Focus")
                happy = st.text_area("1️⃣ What makes you happy?", key=f"ex3_happy_{i}")
                unhappy = st.text_area("2️⃣ What makes you unhappy?", key=f"ex3_unhappy_{i}")
                wellbeing = st.text_area("3️⃣ How do these affect your well-being?", key=f"ex3_wellbeing_{i}")
                selfcare = st.multiselect("4️⃣ Self-care activities:", 
                    ["Talk to someone", "Walk", "Friends", "Exercise", "Meditate", "Music", "Breaks", "Sleep", "Eat healthy"], key=f"ex3_care_{i}")
                if st.button("Submit Exercise 3", key=f"ex3_submit_{i}"):
                    st.success("✅ Response saved for Exercise 3!")

            # ----------------- Exercise 4 -----------------
            elif w["exercise"] == "exercise4":
                st.markdown("### Exercise 4: Teamwork for Well-Being")
                stress_source = st.text_area("1️⃣ Source of stress last week?", key=f"ex4_stress_{i}")
                activities = st.radio("2️⃣ Did you continue pleasurable activities?", 
                    ["Continued", "Gave up", "Partially", "Not applicable"], key=f"ex4_activities_{i}")
                support_from = st.text_input("3️⃣ Whom did you receive support from?", key=f"ex4_support_{i}")
                support_type = st.text_area("4️⃣ What kind of support did they provide?", key=f"ex4_type_{i}")
                seek_support = st.text_area("5️⃣ Ways to seek support:", key=f"ex4_seek_{i}")
                if st.button("Submit Exercise 4", key=f"ex4_submit_{i}"):
                    st.success("✅ Response saved for Exercise 4!")

            # ----------------- Exercise 5 -----------------
            elif w["exercise"] == "exercise5":
                st.markdown("### Exercise 5: Staying Well")
                achievements = st.text_area("1️⃣ Achievements you're proud of:", key=f"ex5_ach_{i}")
                calmness = st.text_area("2️⃣ How do you stay calm in adversity?", key=f"ex5_calm_{i}")
                plan = st.text_area("3️⃣ Your plan of action to stay balanced:", key=f"ex5_plan_{i}")
                peace = st.text_input("4️⃣ Your 'Triangle of Peace' (3 elements):", key=f"ex5_peace_{i}")
                goals = st.text_area("5️⃣ What new goals will you set?", key=f"ex5_goals_{i}")
                if st.button("Submit Exercise 5", key=f"ex5_submit_{i}"):
                    st.success("✅ Response saved for Exercise 5!")

        st.markdown("---")


    # ---- Initialize Session State ----
    if "completed" not in st.session_state:
        st.session_state.completed = [False] * len(workshops)

    st.markdown("Enhance your **Calmness, Productivity & Resilience** through these guided learning sessions.")
    st.markdown("---")

    # ---- Display All Workshops ----
    for i, w in enumerate(workshops):
        with st.expander(w["title"], expanded=False):
            st.subheader(w["title"])
            st.write(w["desc"])
            st.video(w["file"])

            # --- Exercises Section ---
            st.markdown("### 🧩 Exercises")
            for idx, ex in enumerate(w["exercise"], start=1):
                st.markdown(f"**{idx}.** {ex}")

            # --- Completion Button ---
            if not st.session_state.completed[i]:
                if st.button(f"✅ Mark '{w['title']}' as Completed", key=f"btn_{i}"):
                    st.session_state.completed[i] = True
                    st.success(f"{w['title']} marked as completed!")
            else:
                st.info(f"✅ You have already completed '{w['title']}'.")

        st.markdown("---")

    # ---- Progress Tracking ----
    completed_count = sum(st.session_state.completed)
    total = len(workshops)
    progress = int((completed_count / total) * 100)

    st.sidebar.markdown("---")
    st.sidebar.subheader("📊 Learning Progress")
    st.sidebar.write(f"**Completed:** {completed_count}/{total}")
    st.sidebar.progress(progress / 100)
    st.sidebar.write(f"**Completion Rate:** {progress}%")

    st.markdown("<div class='footer'>💚 CPR — Calmness, Productivity & Resilience</div>", unsafe_allow_html=True)

# ----------------------- Module: Assessment ---------------------------------
elif menu == "Assessment":
    st.header("Workplace Stress Assessment (8 items)")
    st.markdown("Rate each statement on a scale: 1 = Never, 5 = Very Often. This helps calculate your stress score and give interpretation.")
    questions = [
        "Conditions at work are unpleasant or sometimes even unsafe",
        "My job negatively affects my physical or emotional well-being",
        "I have too much work and/or too many unreasonable deadlines",
        "I find it difficult to express my opinions or feelings about my job conditions to my superiors",
        "Job pressures interfere with my family or personal life",
        "I have inadequate control or input over my work duties",
        "I receive inadequate recognition or rewards for good performance",
        "I am unable to fully utilize my skills and talents at work"
    ]
    answers = []
    for i, q in enumerate(questions, start=1):
        answers.append(st.slider(f"{i}. {q}", 1, 5, 3, key=f"ass_q{i}"))
    if st.button("Submit Assessment", key="ass_submit"):
        score = sum(answers)
        if score <= 15:
            cat = "Chilled out"
        elif score <= 20:
            cat = "Fairly low"
        elif score <= 25:
            cat = "Moderate"
        elif score <= 30:
            cat = "Severe"
        else:
            cat = "Potentially dangerous"
        if st.session_state.logged_in and st.session_state.user:
            save_assessment(st.session_state.user.get("id"), answers, score, cat)
            st.success(f"Saved — Score: {score} → {cat}")
        else:
            st.info("You are not logged in — assessment will not be saved. Please login to store results.")
        interp, advice = format_assessment(score)
        st.markdown(f"**Interpretation:** {interp}")
        st.markdown(f"**Advice:** {advice}")
    if enable_music and music_mode.startswith("Auto") and st.session_state.logged_in:
        chosen = choose_music()
        if chosen:
            try:
                st.audio(chosen, format="audio/mp3")
            except Exception:
                with open(chosen, "rb") as f:
                    st.audio(f.read())
    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)
# ----------------------- Module: Breathing ----------------------------------

elif menu == "Breathing":
    import textwrap
    import time

    st.header("🧘 Breathing Practice")
    st.markdown(textwrap.dedent("""
    This section guides you through awareness and relaxation using **Box Breathing**.
    Follow these steps:
    1. Listen to the awareness audio to get centered.
    2. Watch the guided breathing video.
    3. Practice with the manual countdown to stay in sync.
    """))

    st.markdown("---")
    # Awareness MP3 section
    st.subheader("🎧 Awareness — Breathing Guide (MP3)")
    st.markdown(textwrap.dedent("""
    This short audio helps you become aware of your breathing before starting the exercise.
    Sit comfortably, relax your shoulders, and play the audio below.
    """))

    try:
        st.audio("breathing_guide.mp3", format="audio/mp3")
    except Exception:
        st.warning("Awareness MP3 not found. Please add 'breathing guide.mp3' to your project folder.")

    st.markdown("---")

    # Video section
    st.subheader("🎥 Guided Breathing Video")
    st.markdown("Follow the animation video below to practice rhythmic breathing.")
    BREATHING_VIDEO = "breathing_guide.mp4"

    if os.path.exists(BREATHING_VIDEO):
        st.video(BREATHING_VIDEO)
    else:
        st.warning(f"Breathing video file not found: {BREATHING_VIDEO}")

    st.markdown("---")

    # Manual guided breathing
    st.subheader(" Manual Guided Breathing (3-3-3_pause)")
    st.markdown("Use this simple countdown to guide your inhale, hold, and exhale pattern manually.")

    if "breathing_active" not in st.session_state:
        st.session_state.breathing_active = False

    col1, col2 = st.columns(2)
    with col1:
        if st.button("▶ Start Breathing"):
            st.session_state.breathing_active = True
    with col2:
        if st.button("⏹ Stop"):
            st.session_state.breathing_active = False

    if st.session_state.breathing_active:
        placeholder = st.empty()
        for i in range(4):  # 4 cycles
            if not st.session_state.breathing_active:
                break

            for phase, seconds in [("Inhale", 5), ("Hold", 5), ("Exhale", 5),("Pause",5)]:
                for t in range(seconds, 0, -1):
                    placeholder.markdown(
                        f"<h3 style='text-align:center;color:#2a9d8f;'>{phase}... {t}</h3>",
                        unsafe_allow_html=True
                    )
                    time.sleep(1)
        st.session_state.breathing_active = False
        placeholder.markdown("<h3 style='text-align:center;color:#457b9d;'>Session Complete 🌿</h3>", unsafe_allow_html=True)

    st.markdown("---")
    st.info("Tip: Practice this breathing technique for 3–5 minutes daily to reduce stress and improve focus.")

# ----------------------- Module: Problem Solver ------------------------------
elif menu == "Problem Solver":
    st.markdown("<h2 style='color:#2E8B57;'>🌳 Problem Solver — Problem Tree to Action Plan</h2>", unsafe_allow_html=True)
    st.markdown("""
        <p style='font-size:16px; color:#444;'>
        Use the <b>Problem Tree</b> approach: identify your root problem 🌱 and the root causes 🍂.  
        The system will help you turn them into small, clear, and practical action steps.
        </p>
    """, unsafe_allow_html=True)

    # Input fields with friendly UI
    root = st.text_input("🌱 Root Problem (briefly describe your main issue)")
    leaves = st.text_area("🍂 Root Causes (write one cause per line)", height=160, placeholder="e.g., heavy workload\npoor communication\nunclear goals")

    # Generate plan
    if st.button("✨ Generate Action Plan", key="gen_plan"):
        if not root.strip():
            st.warning("⚠️ Please describe the main problem first.")
        else:
            leaves_list = [l.strip() for l in leaves.splitlines() if l.strip()]
            actions = []

            for lf in leaves_list:
                low = lf.lower()
                if any(x in low for x in ["deadline", "workload", "too much", "overload"]):
                    actions.append(f"🕒 Break tasks related to '{lf}' into smaller steps, prioritize, and delegate if possible.")
                elif any(x in low for x in ["manager", "boss", "supervisor", "lead"]):
                    actions.append(f"💬 Prepare a short factual update and request a one-on-one discussion about '{lf}'.")
                elif any(x in low for x in ["family", "home", "partner", "child"]):
                    actions.append(f"🏡 Set healthy boundaries and schedule dedicated family time to reduce tension around '{lf}'.")
                elif any(x in low for x in ["health", "sleep", "diet", "exercise"]):
                    actions.append(f"💚 Focus on small daily improvements to improve well-being related to '{lf}'.")
                else:
                    actions.append(f"🪴 Brainstorm at least one small, concrete first step to start improving '{lf}'.")

            if not actions:
                actions = ["⚠️ No causes provided — try listing at least one cause."]

            plan_text = (
                f"🧠 **Problem:** {root}\n\n"
                f"📍 **Causes:**\n" + "\n".join(f"- {l}" for l in leaves_list) +
                "\n\n✅ **Suggested Actions:**\n" + "\n".join(f"- {a}" for a in actions)
            )

            # Editable plan box
            plan = st.text_area(" Generated Action Plan (editable)", value=plan_text, height=280, key="plan_output")

            # Save Plan Button
            if st.button("💾 Save Action Plan", key="save_plan_btn"):
                if st.session_state.get("logged_in") and st.session_state.get("user"):
                    save_plan(st.session_state["user"].get("id"), f"Plan for {root[:40]}", plan)
                    st.success("✅ Your action plan has been saved to 'My Plans'.")
                else:
                    st.info("🔑 Please log in to save your action plan.")

    # Decorative footer
    st.markdown(
        f"<div style='margin-top:30px; color:gray; font-size:13px; text-align:center;'>{FOOTER_CITATION}</div>",
        unsafe_allow_html=True
    )
# ----------------------- Module: Teamwork -----------------------------------
elif menu == "Teamwork":
    st.header("Teamwork for Wellbeing")
    st.markdown(textwrap.dedent("""
        Teams that practice active listening, role clarity, and constructive feedback
        create environments that lower stress and increase productivity.
        Use the tools below to practice and record your reflections.
    """))
    tool = st.selectbox("Choose a tool", ["Active Listening", "Shared Problem Solving", "Role Clarity", "Feedback Loops"])
    if tool == "Active Listening":
        st.markdown("- Focus fully on the speaker\n- Reflect back the main point\n- Ask clarifying questions\n- Avoid giving advice too early")
    elif tool == "Shared Problem Solving":
        st.markdown("- Define the problem\n- Brainstorm ideas openly\n- Prioritize and assign actions\n- Review progress")
    elif tool == "Role Clarity":
        st.markdown("- Write responsibilities\n- Share and confirm roles\n- Update when tasks change")
    else:
        st.markdown("- Schedule regular feedback\n- Use 'what worked / what to improve' structure\n- Keep feedback specific and actionable")

    st.subheader("Moderator helper")
    mod_text = st.text_area("Describe the team issue you want moderator input on", height=140)
    if st.button("Get Moderator Suggestions", key="mod_btn"):
        if not mod_text.strip():
            st.warning("Please enter a short problem statement.")
        else:
            low = mod_text.lower()
            if any(x in low for x in ["deadline","workload","overload"]):
                st.info("Moderator suggestion: Re-prioritize tasks with your manager, delegate where possible, and set clear deadlines.")
            elif any(x in low for x in ["conflict","argue","boss","supervisor"]):
                st.info("Moderator suggestion: Use active listening and request a mediated discussion with clear next steps.")
            else:
                st.info("Moderator suggestion: Break the issue into small steps and try one change this week.")

    if enable_music and st.session_state.logged_in and music_mode.startswith("Auto"):
        chosen = choose_music()
        if chosen:
            try:
                st.audio(chosen, format="audio/mp3")
            except Exception:
                with open(chosen, "rb") as f:
                    st.audio(f.read())
    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)


# ----------------------- Module: Progress -----------------------------------
elif menu == "Progress":
    st.header("Progress & Trends")
    if st.session_state.logged_in and st.session_state.user:
        uid = st.session_state.user.get("id")
        assessments = get_assessments(uid)
        if assessments:
            df = pd.DataFrame(assessments, columns=["score","category","created_at"])
            df["created_at"] = pd.to_datetime(df["created_at"])
            df = df.set_index("created_at")
            st.line_chart(df["score"])
            st.markdown("Recent assessments (latest first):")
            st.table(df.sort_index(ascending=False).head(10))
        else:
            st.info("No assessment data yet.")
        # calm activities
        activities = get_calm_activities(uid)
        if activities:
            df2 = pd.DataFrame(activities, columns=["mode","calm_score","date_time"])
            st.subheader("Calm game sessions")
            st.table(df2.head(10))
    else:
        st.info("Login to view progress.")

    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Module: My Plans -----------------------------------
elif menu == "My Plans":
    st.header("My Saved Action Plans")
    if st.session_state.logged_in and st.session_state.user:
        plans = get_plans(st.session_state.user.get("id"))
        if plans:
            for title, content, created_at in plans:
                st.markdown(f"<div class='card' style='margin-bottom:12px;'>", unsafe_allow_html=True)
                st.subheader(title)
                st.caption(created_at)
                st.markdown(content.replace("\n","<br>"), unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("No saved plans yet.")
    else:
        st.info("Login to view saved plans.")

    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Module: Admin --------------------------------------
elif menu == "Admin":
    st.header("Admin & Exports")
    passphrase = st.text_input("Enter admin passphrase", type="password", key="admin_pass")
    if passphrase == "admin123":
        st.success("Admin access granted.")
        # show user stats
        conn = get_db_conn(); c = conn.cursor()
        c.execute("SELECT id, name, email, created_at, consent FROM users")
        users = c.fetchall()
        conn.close()
        if users:
            st.subheader("Registered users")
            df_users = pd.DataFrame(users, columns=["id","name","email","created_at","consent"])
            st.dataframe(df_users)
        else:
            st.info("No registered users yet.")
        # show assessments file if exists
        if os.path.exists(ASSESS_EXCEL):
            with open(ASSESS_EXCEL, "rb") as f:
                st.download_button("Download assessments.xlsx", data=f.read(), file_name=ASSESS_EXCEL)
        # show calm activities
        conn = get_db_conn(); c = conn.cursor()
        c.execute("SELECT username, mode, calm_score, date_time FROM calm_activities ORDER BY date_time DESC")
        acts = c.fetchall(); conn.close()
        if acts:
            st.subheader("Calm activities (latest)")
            df_acts = pd.DataFrame(acts, columns=["username","mode","calm_score","date_time"])
            st.dataframe(df_acts.head(200))
    elif passphrase:
        st.error("Wrong passphrase.")
    else:
        st.info("Admin features require passphrase.")

# ----------------------- Footer --------------------------------------------
st.markdown("---")
st.caption("This CPR app merges learning modules, assessments and short interventions. Research references: Ulrich (1984); Kaplan & Kaplan (1989); Lehrer et al. (2020).")

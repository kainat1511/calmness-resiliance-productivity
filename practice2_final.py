# background music helper
def try_play_background_music():
    path = 'background_music.mp3'
    if os.path.exists(path):
        try:
            with open(path, 'rb') as f:
                data = f.read()
            b64 = base64.b64encode(data).decode('utf-8')
            st.markdown(f"""<audio autoplay loop style='display:none'>
                <source src='data:audio/mp3;base64,{b64}' type='audio/mp3'>
                </audio>""", unsafe_allow_html=True)
        except Exception:
            try:
                st.audio(path)
            except Exception:
                pass

# try to play music (non-fatal)
try:
    try_play_background_music()
except Exception:
    pass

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
import streamlit as st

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

"Soft sky-blue and green accents aid attention restoration and relaxation (Ulrich, 1984; Kaplan & Kaplan, 1989)."

# ----------------------------- Imports & constants (ensure these exist above this file block) -----------------------------
import streamlit as st
import sqlite3, os, json, random, hashlib, html
from datetime import datetime
# Make sure these constants are defined somewhere in your script:
# DB_PATH, LOCAL_MUSIC_FILES, ASSESS_EXCEL, SLIDES_JSON, PPTX_FILE, APP_TITLE, , SLIDE_GROUPS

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

def get_assessments(user_id):
    conn = get_db_conn(); c = conn.cursor()
    c.execute("SELECT score,category,created_at FROM assessments WHERE user_id=? ORDER BY created_at", (user_id,))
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

menu = st.sidebar.radio("Go to", ["Dashboard", "E_learning", "Assessment", "Breathing", "Problem Solver", "Teamwork", "Admin"], index=0)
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



# --- File setup ---
USER_FILE = "users.csv"
if not os.path.exists(USER_FILE):
    pd.DataFrame(columns=["name", "email", "password", "profession", "consent"]).to_csv(USER_FILE, index=False)

# --- Helper functions ---
def register_user(name, email, password, profession, consent):
    users = pd.read_csv(USER_FILE)
    if email in users["email"].values:
        return False, "Email already registered."
    new_user = pd.DataFrame([[name, email, password, profession, consent]], 
                            columns=["name", "email", "password", "profession", "consent"])
    users = pd.concat([users, new_user], ignore_index=True)
    users.to_csv(USER_FILE, index=False)
    return True, "Registration successful!"

def login_user(email, password):
    users = pd.read_csv(USER_FILE)
    user = users.loc[(users["email"] == email) & (users["password"] == password)]
    if not user.empty:
        return True, user.iloc[0].to_dict()
    return False, None

# --- Session state setup ---
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None

# --- Layout ---
st.title("🔐 Login / Register Portal")

col1, col2 = st.columns(2)

# --- LOGIN CARD ---
with col1:
    st.subheader("Login")
    login_email = st.text_input("Email", key="login_email")
    login_password = st.text_input("Password", type="password", key="login_password")

    if st.button("Login", key="btn_login"):
        ok, user = login_user(login_email, login_password)
        if ok:
            st.session_state.logged_in = True
            st.session_state.user = user
            st.success(f"Welcome, {user['name']} 👋")
            st.experimental_rerun()
        else:
            st.error("Invalid credentials. Please try again or register below.")

# --- REGISTER CARD ---
with col2:
    st.subheader("Register")
    reg_name = st.text_input("Full Name", key="reg_name")
    reg_email = st.text_input("Email", key="reg_email")
    reg_prof = st.text_input("Profession / Industry", key="reg_prof")
    reg_pw = st.text_input("Password", type="password", key="reg_pw")
    reg_pw2 = st.text_input("Confirm Password", type="password", key="reg_pw2")
    reg_consent = st.checkbox("I consent to anonymized data use for research (confidential)", key="reg_consent")

    if st.button("Register", key="btn_register"):
        if not reg_name or not reg_email or not reg_pw:
            st.warning("All required fields must be filled.")
        elif reg_pw != reg_pw2:
            st.warning("Passwords do not match.")
        elif not reg_consent:
            st.warning("Consent is required to register.")
        else:
            ok, msg = register_user(reg_name, reg_email, reg_pw, reg_prof, reg_consent)
            if ok:
                st.success(msg + " Please login.")
            else:
                st.error(msg)

# --- USER INFO & LOGOUT ---
if st.session_state.logged_in:
    uname = st.session_state.user.get("name") if st.session_state.user else "User"
    st.markdown("---")
    st.markdown(f"### ✅ Logged in as: **{html.escape(str(uname))}**")
    if st.button("Logout", key="btn_logout"):
        st.session_state.logged_in = False
        st.session_state.user = None
        st.experimental_rerun()

# --- Guest Info ---
if not st.session_state.logged_in:
    st.info("Please login/register to save progress or access personalized features.")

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
    # e_learning_workshops.py
    import streamlit as st
    import pandas as pd
    import csv
    import os
    from datetime import datetime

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

    # ------------------ Session state initialization ------------------
    if "completed" not in st.session_state:
        st.session_state.completed = [False] * len(workshops)

    # Optionally track submissions counts in session state
    if "submitted_ex" not in st.session_state:
        st.session_state.submitted_ex = {i+1: 0 for i in range(len(workshops))}

    # ------------------ Utilities ------------------
    def ensure_csv_exists_generic(filename: str, header: list):
        if not os.path.exists(filename):
            with open(filename, mode="w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                writer.writerow(header)

    def append_row_to_csv(filename: str, row: list, header: list = None):
        if header:
            ensure_csv_exists_generic(filename, header)
        with open(filename, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(row)

    def load_csv_as_df(filename: str):
        if os.path.exists(filename):
            try:
                return pd.read_csv(filename)
            except Exception:
                # If reading fails (e.g., from malformed file), return empty df but not crash
                return pd.DataFrame()
        return pd.DataFrame()

    def mark_completed_for_index(index: int):
        # index is 0-based
        st.session_state.completed[index] = True

    def completion_sidebar():
        completed_count = sum(st.session_state.completed)
        total = len(workshops)
        progress_pct = int((completed_count / total) * 100)
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 Learning Progress")
        st.sidebar.write(f"**Completed:** {completed_count}/{total}")
        st.sidebar.progress(progress_pct / 100)
        st.sidebar.write(f"**Completion Rate:** {progress_pct}%")
        st.sidebar.markdown("---")
        st.sidebar.write("Tips:")
        st.sidebar.write("- Complete each workshop and its exercise to mark progress.")
        st.sidebar.write("- Use admin views below to download responses.")

    # ------------------ Page header ------------------
    st.header("🎓 CPR E-Learning Workshops")
    st.markdown("Enhance your **Calmness, Productivity & Resilience** through these guided learning sessions.")
    st.markdown("---")

    # ------------------ Render each workshop and its exercise ------------------
    for idx, w in enumerate(workshops):
        ex_id = w["exercise_id"]
        st.subheader(w["title"])
        st.write(w["desc"])
        # show video if file exists else skip silently
        try:
            st.video(w["file"])
        except Exception:
            st.info(f"(Video file '{w['file']}' not found in app folder — add it if you want to play it.)")

        # Completion button for the workshop (unique key)
        colc1, colc2 = st.columns([3, 1])
        with colc2:
            if not st.session_state.completed[idx]:
                if st.button(f"✅ Mark '{w['title']}' as Completed", key=f"mark_complete_{idx}"):
                    mark_completed_for_index(idx)
                    st.success(f"{w['title']} marked as completed!")
            else:
                st.info(f"✅ You have already completed '{w['title']}'.")

        st.markdown("---")
        st.markdown(f"### 📝 {w['title']} – Exercise {ex_id} (Full Form)")

        # ---------------------------------------------------------
        # Exercise 1 (Managing Stress) - exercise_id == 1
        # ---------------------------------------------------------
        if ex_id == 1:
            CSV_FILE = "responses_ex1.csv"
            HEADER = [
                "timestamp",
                "main_challenges",
                "impact_leadership",
                "impact_physical",
                "impact_mental",
                "personal_story",
                "recent_stress_example",
                "stress_methods",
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
            ensure_csv_exists_generic(CSV_FILE, HEADER)

            with st.form(key=f"ex1_form_{idx}"):
                st.title("Session Feedback & Personal Reflection")
                st.write("_Thank you for participating in our session on challenges and stress management. Your feedback is anonymous and valuable._")

                st.header("Section 1: Your Personal Challenges")
                main_challenges = st.text_area("1. What do you consider to be the main challenges you face in your current environment (e.g., in Pakistan)?", height=120, key=f"ex1_main_{idx}")
                
                st.write("2. How significantly do you feel these challenges affect the following areas? (1 = Not at all, 5 = Extremely)")
                col1, col2, col3 = st.columns(3)
                with col1:
                    impact_leadership = st.slider("Leadership ability", 1, 5, 3, key=f"ex1_lead_{idx}")
                with col2:
                    impact_physical = st.slider("Physical health", 1, 5, 3, key=f"ex1_phys_{idx}")
                with col3:
                    impact_mental = st.slider("Mental health", 1, 5, 3, key=f"ex1_ment_{idx}")
                
                personal_story = st.text_area("3. (Optional) Share a brief personal story that illustrates one of these challenges.", height=100, key=f"ex1_personal_{idx}")
                
                st.header("Section 2: Managing Stress")
                recent_stress_example = st.text_area("4. Recall a recent example of a time you felt stressed. What happened and how did you feel?", height=120, key=f"ex1_recent_{idx}")
                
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

                successful_methods = st.text_area("6. Which stress-management methods have been successful for you, and why?", height=100, key=f"ex1_succ_{idx}")
                unsuccessful_methods = st.text_area("7. Which stress-management methods have been unsuccessful for you, and why?", height=100, key=f"ex1_unsucc_{idx}")
                
                st.header("Section 3: Feedback on This Session")
                learned_helpful = st.text_area("8. What is one thing you learned or were reminded of today that has been helpful?", height=80, key=f"ex1_learned_{idx}")
                missing_points = st.text_area("9. Was there any important point or topic that you feel was missing?", height=80, key=f"ex1_missing_{idx}")
                
                session_needed = st.radio("10. Do you feel that sessions like this are needed?", options=["Yes, definitely", "Maybe occasionally", "Not really"], key=f"ex1_needed_{idx}")
                preferred_learning = st.text_area("11. Are there other ways you would prefer to learn or practice these skills?", height=80, key=f"ex1_pref_{idx}")
                what_was_good = st.text_area("12. What did you find good about this exercise or discussion?", height=80, key=f"ex1_good_{idx}")
                what_was_difficult = st.text_area("13. What did you find difficult about this exercise or discussion?", height=80, key=f"ex1_diff_{idx}")
                commit_technique = st.text_input("14. What is one stress-management technique you will try to practice regularly?", key=f"ex1_commit_{idx}")
                
                st.markdown("**Note:** Questions 1, 2, 5, 10, and 14 are treated as required.")
                submit_btn = st.form_submit_button("Submit Response")

            if submit_btn:
                missing = []
                if not main_challenges.strip():
                    missing.append("Question 1 (Main challenges)")
                if not stress_methods:
                    missing.append("Question 5 (Stress management methods)")
                if not commit_technique.strip():
                    missing.append("Question 14 (Commit technique)")
                if missing:
                    st.error("Please complete the required fields: " + "; ".join(missing))
                else:
                    # include other_method if provided and 'Other' selected
                    methods_to_save = stress_methods.copy()
                    if other_method and "Other" in stress_methods:
                        methods_to_save = [m for m in methods_to_save if m != "Other"] + [f"Other: {other_method.strip()}"]

                    row = [
                        datetime.now().isoformat(sep=" ", timespec="seconds"),
                        main_challenges.strip(),
                        impact_leadership,
                        impact_physical,
                        impact_mental,
                        personal_story.strip(),
                        recent_stress_example.strip(),
                        "|".join(methods_to_save),
                        successful_methods.strip(),
                        unsuccessful_methods.strip(),
                        learned_helpful.strip(),
                        missing_points.strip(),
                        session_needed,
                        preferred_learning.strip(),
                        what_was_good.strip(),
                        what_was_difficult.strip(),
                        commit_technique.strip()
                    ]
                    append_row_to_csv(CSV_FILE, row)
                    st.success("Thank you — your response has been recorded.")
                    st.balloons()
                    st.session_state.submitted_ex[ex_id] += 1
                    # Optionally mark completed after submission
                    mark_completed_for_index(idx)

            st.markdown("---")
            if st.checkbox(f"Show collected responses for Exercise {ex_id} (admin view)", key=f"ex1_admin_{idx}"):
                df = load_csv_as_df(CSV_FILE)
                if df.empty:
                    st.info("No responses collected yet.")
                else:
                    st.write(f"Total responses: {len(df)}")
                    st.dataframe(df)
                    st.download_button(label="Download responses as CSV", data=df.to_csv(index=False).encode("utf-8"), file_name=CSV_FILE, mime="text/csv")

        # ---------------------------------------------------------
        # Exercise 2 (Managing Problems) - exercise_id == 2
        # ---------------------------------------------------------
        if ex_id == 2:
            CSV_FILE = "responses_ex2.csv"
            HEADER = [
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
            ensure_csv_exists_generic(CSV_FILE, HEADER)

            st.title("🧘 Exercise 2: Managing Stress (Problem & Objective Tree)")
            st.write("_Reflect on the problems you face and prepare a personal action plan using the problem and objective tree analysis._")

            with st.form(key=f"ex2_form_{idx}"):
                st.header("Step 1: Listing Problems")
                problems_list = st.text_area(
                    "List down all the problems you are currently facing (personal or professional).",
                    height=120,
                    key=f"ex2_list_{idx}"
                )
                selected_problems = st.multiselect(
                    "Select problems that you personally face:",
                    options=[p.strip() for p in problems_list.split("\n") if p.strip()] or ["(Enter problems above first)"],
                    key=f"ex2_selected_{idx}"
                )

                st.write("Now divide your problems into two categories:")
                col1, col2 = st.columns(2)
                with col1:
                    problems_in_control = st.text_area("1️⃣ Problems **within your control**", height=100, key=f"ex2_incontrol_{idx}")
                with col2:
                    problems_out_of_control = st.text_area("2️⃣ Problems **out of your control**", height=100, key=f"ex2_out_{idx}")

                major_problem_in_control = st.text_input(
                    "Select one **major problem within your control** to analyze further.",
                    key=f"ex2_major_{idx}"
                )

                st.header("Step 2: Problem Tree Analysis")
                st.markdown("""
                *In a problem tree, the **trunk** represents the main problem,  
                the **roots** represent its causes,  
                and the **branches** represent its effects.*
                """)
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

                st.header("Step 3: Objective Tree")
                st.markdown("""
                *Now convert your **Problem Tree** into an **Objective Tree** by turning causes into positive statements (outputs).  
                Tip: Turn your problem tree upside down!*
                """)
                objective_tree_description = st.text_area(
                    "Describe your **Objective Tree** and list its key objectives:",
                    height=100,
                    key=f"ex2_otree_{idx}"
                )

                st.header("Step 4: Preparing an Action Plan")
                possible_solutions = st.text_area(
                    "List down all possible solutions (change root causes into outputs and activities):",
                    height=100,
                    key=f"ex2_solutions_{idx}"
                )
                defined_activities = st.text_area("Define specific activities to achieve your objectives:", height=100, key=f"ex2_activities_{idx}")
                chosen_solution = st.text_input("Choose the best suitable solution:", key=f"ex2_chosen_{idx}")
                implementation_plan = st.text_area("Make a plan to implement your chosen solution:", height=100, key=f"ex2_plan_{idx}")

                submit_btn = st.form_submit_button("Submit Exercise")

            if submit_btn:
                if not problems_list.strip() or not major_problem_in_control.strip():
                    st.error("Please fill in at least your problems list and major problem in control.")
                else:
                    row = [
                        datetime.now().isoformat(sep=" ", timespec="seconds"),
                        problems_list.strip(),
                        "|".join(selected_problems),
                        problems_in_control.strip(),
                        problems_out_of_control.strip(),
                        major_problem_in_control.strip(),
                        problem_explanation.strip(),
                        root_causes.strip(),
                        problem_tree_description.strip(),
                        observations_cause_effect.strip(),
                        objective_tree_description.strip(),
                        possible_solutions.strip(),
                        defined_activities.strip(),
                        chosen_solution.strip(),
                        implementation_plan.strip()
                    ]
                    append_row_to_csv(CSV_FILE, row)
                    st.success("✅ Your Exercise 2 response has been recorded successfully!")
                    st.balloons()
                    st.session_state.submitted_ex[ex_id] += 1
                    mark_completed_for_index(idx)

            st.markdown("---")
            if st.checkbox(f"📊 Show collected responses for Exercise {ex_id} (admin view)", key=f"ex2_admin_{idx}"):
                df = load_csv_as_df(CSV_FILE)
                if df.empty:
                    st.info("No responses recorded yet.")
                else:
                    st.write(f"Total responses: {len(df)}")
                    st.dataframe(df)
                    st.download_button(
                        label="Download responses as CSV",
                        data=df.to_csv(index=False).encode("utf-8"),
                        file_name=CSV_FILE,
                        mime="text/csv"
                    )

        # ---------------------------------------------------------
        # Exercise 3 (Keeping Your Focus) - exercise_id == 3
        # ---------------------------------------------------------
        if ex_id == 3:
            CSV_FILE = "responses_ex3.csv"
            HEADER = [
                "timestamp",
                "happy_things",
                "unhappy_things",
                "impact_on_wellbeing",
                "self_care_activities",
                "custom_self_care"
            ]
            ensure_csv_exists_generic(CSV_FILE, HEADER)

            st.title("🌱 Exercise 3: Keeping Your Focus")
            st.write("_Reflect on what influences your focus, well-being, and emotional balance._")

            with st.form(key=f"ex3_form_{idx}"):
                st.header("Step 1: Self-Awareness")
                happy_things = st.text_area(
                    "1. List down the things which make you **happy**:",
                    height=100,
                    placeholder="Example: Spending time with family, listening to music, helping others...",
                    key=f"ex3_happy_{idx}"
                )

                unhappy_things = st.text_area(
                    "2. List down the things which make you **unhappy**:",
                    height=100,
                    placeholder="Example: Arguments, heavy workload, feeling ignored...",
                    key=f"ex3_unhappy_{idx}"
                )

                st.header("Step 2: Reflection")
                impact_on_wellbeing = st.text_area(
                    "3. How can these activities impact your **well-being**, decision-making power, and passion for work?",
                    height=120,
                    placeholder="Describe how positive and negative activities influence your motivation, energy, and decisions.",
                    key=f"ex3_impact_{idx}"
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
                    ],
                    key=f"ex3_selfcare_{idx}"
                )

                custom_self_care = st.text_input(
                    "Other self-care activity you'd like to add (optional):",
                    key=f"ex3_custom_{idx}"
                )

                submit_btn = st.form_submit_button("Submit Reflection")

            if submit_btn:
                if not happy_things.strip() or not unhappy_things.strip():
                    st.error("Please fill in both what makes you happy and unhappy.")
                else:
                    row = [
                        datetime.now().isoformat(sep=" ", timespec="seconds"),
                        happy_things.strip(),
                        unhappy_things.strip(),
                        impact_on_wellbeing.strip(),
                        "|".join(self_care_activities),
                        custom_self_care.strip()
                    ]
                    append_row_to_csv(CSV_FILE, row)
                    st.success("✅ Your Exercise 3 response has been recorded successfully!")
                    st.balloons()
                    st.session_state.submitted_ex[ex_id] += 1
                    mark_completed_for_index(idx)

            st.markdown("---")
            if st.checkbox(f"📊 Show collected responses for Exercise {ex_id} (admin view)", key=f"ex3_admin_{idx}"):
                df = load_csv_as_df(CSV_FILE)
                if df.empty:
                    st.info("No responses recorded yet.")
                else:
                    st.write(f"Total responses: {len(df)}")
                    st.dataframe(df)
                    st.download_button(
                        label="Download responses as CSV",
                        data=df.to_csv(index=False).encode("utf-8"),
                        file_name=CSV_FILE,
                        mime="text/csv"
                    )

        # ---------------------------------------------------------
        # Exercise 4 (Teamwork for Well-Being) - exercise_id == 4
        # ---------------------------------------------------------
        if ex_id == 4:
            CSV_FILE = "responses_ex4.csv"
            HEADER = [
                "timestamp",
                "stress_source",
                "activities_continued",
                "social_support_thoughts",
                "support_received_from",
                "support_type",
                "support_ways"
            ]
            ensure_csv_exists_generic(CSV_FILE, HEADER)

            st.title("Exercise 4: Teamwork for Well-Being")
            st.write("""
            This exercise helps you reflect on teamwork, social support, and stress management.
            Please answer the following questions thoughtfully.
            """)

            with st.form(key=f"ex4_form_{idx}"):
                st.header("1. Source of Stress")
                stress_source = st.text_area("What was the source of stress for you last week?", key=f"ex4_source_{idx}")

                st.header("2. Pleasurable Activities")
                activities_continued = st.radio(
                    "Did you continue your pleasurable activities or give them up?",
                    ["Continued them", "Gave them up", "Partially continued", "Not applicable"],
                    key=f"ex4_activities_{idx}"
                )

                st.header("3. Social Support Reflection")
                social_support_thoughts = st.text_area("When you think about social support, what comes to your mind?", key=f"ex4_socialthoughts_{idx}")

                st.header("4. Received Support")
                support_received_from = st.text_input("Whom did you receive social support from?", key=f"ex4_received_{idx}")
                support_type = st.text_area("What sort of support did they provide you in addressing your problem?", key=f"ex4_supporttype_{idx}")

                st.header("5. Ways to Seek Support")
                support_ways = st.text_area(
                    "Write down as many ways of seeking support as you can think of. "
                    "Be specific (e.g., instead of 'get support from friends', write 'ask a friend for advice about workload').",
                    key=f"ex4_supportways_{idx}"
                )

                submit_btn = st.form_submit_button("Submit Responses")

            if submit_btn:
                row = [
                    datetime.now().isoformat(sep=" ", timespec="seconds"),
                    stress_source.strip(),
                    activities_continued,
                    social_support_thoughts.strip(),
                    support_received_from.strip(),
                    support_type.strip(),
                    support_ways.strip()
                ]
                append_row_to_csv(CSV_FILE, row)
                st.success("✅ Thank you for sharing your responses!")
                st.write("### Your Answers Summary")
                st.write("**Source of Stress:**", stress_source)
                st.write("**Pleasurable Activities:**", activities_continued)
                st.write("**Social Support Thoughts:**", social_support_thoughts)
                st.write("**Support Received From:**", support_received_from)
                st.write("**Type of Support:**", support_type)
                st.write("**Ways to Seek Support:**", support_ways)
                st.balloons()
                st.session_state.submitted_ex[ex_id] += 1
                mark_completed_for_index(idx)

            st.markdown("---")
            if st.checkbox(f"Show collected responses for Exercise {ex_id} (admin view)", key=f"ex4_admin_{idx}"):
                df = load_csv_as_df(CSV_FILE)
                if df.empty:
                    st.info("No responses recorded yet.")
                else:
                    st.write(f"Total responses: {len(df)}")
                    st.dataframe(df)
                    st.download_button(
                        label="Download responses as CSV",
                        data=df.to_csv(index=False).encode("utf-8"),
                        file_name=CSV_FILE,
                        mime="text/csv"
                    )

        # ---------------------------------------------------------
        # Exercise 5 (Staying Well) - exercise_id == 5
        # ---------------------------------------------------------
        if ex_id == 5:
            CSV_FILE = "responses_ex5.csv"
            HEADER = [
                "timestamp",
                "achievements",
                "future_response",
                "calmness_methods",
                "support_plan",
                "action_plan",
                "self_care_activities",
                "triangle_peace",
                "old_goals",
                "new_goals"
            ]
            ensure_csv_exists_generic(CSV_FILE, HEADER)

            st.title("Exercise 5: Staying Well")
            st.write("""
            This exercise helps you reflect on how to maintain your well-being, stay calm in adversity,
            and plan for a balanced and peaceful life.
            """)

            with st.form(key=f"ex5_form_{idx}"):
                st.header("1. Look Back and Feel Proud")
                achievements = st.text_area("List some achievements you feel proud of from the recent past.", key=f"ex5_ach_{idx}")

                st.header("2. Preparing for Future Problems")
                future_response = st.text_area("How can you continue to stay well by preparing better responses to future problems?", key=f"ex5_future_{idx}")

                st.header("3. Calmness in Adversity")
                calmness_methods = st.text_area("What helps you remain calm when facing adversity?", key=f"ex5_calm_{idx}")

                st.header("4. Helping and Mobilizing Support")
                support_plan = st.text_area("How can you help others and mobilize support in critical circumstances?", key=f"ex5_supportplan_{idx}")

                st.header("5. Plan of Action")
                action_plan = st.text_area(
                    "Describe your plan of action to stay balanced — how will you manage your energy, time, and emotions?",
                    key=f"ex5_action_{idx}"
                )

                st.header("6. Self-Care and Burnout Prevention")
                st.write("""
                > Instead of working to exhaustion, take care of yourself and stay calm.  
                > Taking care of yourself helps you stay aligned with your goals.
                """)
                self_care_activities = st.text_area(
                    "List some self-care activities that help you recharge (e.g., spending time with family, going for a walk, enjoying your favorite meal, etc.).",
                    key=f"ex5_selfcare_{idx}"
                )

                st.header("7. Triangle of Peace")
                st.write("Reflect on your personal 'Triangle of Peace' — the three key elements that bring you peace and stability in life.")
                triangle_peace = st.text_input("List your three elements of peace (separated by commas):", key=f"ex5_triangle_{idx}")

                st.header("8. Reviewing and Setting Goals")
                old_goals = st.text_area("Review your previous personal goals that were not achieved during the workshops.", key=f"ex5_old_{idx}")
                new_goals = st.text_area("What new goals will you set to keep improving yourself?", key=f"ex5_new_{idx}")

                submit_btn = st.form_submit_button("Submit Responses")

            if submit_btn:
                row = [
                    datetime.now().isoformat(sep=" ", timespec="seconds"),
                    achievements.strip(),
                    future_response.strip(),
                    calmness_methods.strip(),
                    support_plan.strip(),
                    action_plan.strip(),
                    self_care_activities.strip(),
                    triangle_peace.strip(),
                    old_goals.strip(),
                    new_goals.strip()
                ]
                append_row_to_csv(CSV_FILE, row)
                st.success("✅ Thank you for completing Exercise 5: Staying Well!")
                st.write("### Your Responses Summary")
                st.write("**Achievements:**", achievements)
                st.write("**Future Problem Responses:**", future_response)
                st.write("**Calmness Methods:**", calmness_methods)
                st.write("**Support Plan:**", support_plan)
                st.write("**Action Plan:**", action_plan)
                st.write("**Self-Care Activities:**", self_care_activities)
                st.write("**Triangle of Peace:**", triangle_peace)
                st.write("**Old Goals:**", old_goals)
                st.write("**New Goals:**", new_goals)
                st.balloons()
                st.session_state.submitted_ex[ex_id] += 1
                mark_completed_for_index(idx)

            st.markdown("---")
            if st.checkbox(f"Show collected responses for Exercise {ex_id} (admin view)", key=f"ex5_admin_{idx}"):
                df = load_csv_as_df(CSV_FILE)
                if df.empty:
                    st.info("No responses recorded yet.")
                else:
                    st.write(f"Total responses: {len(df)}")
                    st.dataframe(df)
                    st.download_button(
                        label="Download responses as CSV",
                        data=df.to_csv(index=False).encode("utf-8"),
                        file_name=CSV_FILE,
                        mime="text/csv"
                    )

        # after each workshop block show divider and update sidebar progress
        st.markdown("---")
        completion_sidebar()

    # End of app
    st.markdown("")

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
    st.markdown(f"", unsafe_allow_html=True)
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


    # Decorative footer
    st.markdown(
        "<div style='margin-top:30px; color:gray; font-size:13px; text-align:center;'>© 2025 CPR Learning Dashboard</div>",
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
    st.markdown(f"", unsafe_allow_html=True)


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

    st.markdown(f"", unsafe_allow_html=True)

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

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
    :root{
      --bg1: #e3f6ff;
      --bg2: #dff7ee;
      --card:#ffffff;
      --accent:#2e7d32;
      --accent2:#4facfe;
      --text:#002b5b;
    }
    body {
      background: linear-gradient(180deg,var(--bg1),var(--bg2));
      color: var(--text);
      font-family: "Times New Roman", serif;
    }
    .block-container { padding-top: 12px; }
    .card { background: var(--card); border-radius: 12px; padding: 16px; box-shadow: 0 6px 18px rgba(10,40,30,0.06); }
    .btn { background: linear-gradient(90deg,var(--accent2),var(--accent)); color:white; border-radius:10px; padding:8px 12px; }
    .footer { font-size:12px; color:#2f6f56; margin-top:10px; }
    h1 { color: #114b44; }
    .module-title { color:#2e7d32; font-weight:700; }
    .muted { color:#4b5563; font-size:13px; }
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

# ----------------------- App header & auth UI --------------------------------
st.title("Calmness · Productivity · Resilience — CPR")
st.write("A workplace well-being toolkit: guided breathing, assessment, teamwork, journaling and games.")

left_col, right_col = st.columns([1, 2])
with left_col:
    if not st.session_state.logged_in:
        auth_choice = st.radio("Choose", ("Login", "Register"), key="auth_choice")
        if auth_choice == "Login":
            email = st.text_input("Email", key="login_email")
            password = st.text_input("Password", type="password", key="login_password")
            if st.button("Login", key="btn_login"):
                ok, user = login_user(email, password)
                if ok:
                    st.session_state.logged_in = True
                    st.session_state.user = user
                    st.success(f"Welcome, {user['name']}")
                    # start music automatically after login if available
                    st.session_state.music_started = True
                    st.rerun()
                else:
                    st.error("Invalid credentials. Try registering.")
        else:
            st.header("Create account")
            name = st.text_input("Full name", key="reg_name")
            email_r = st.text_input("Email", key="reg_email")
            profession = st.text_input("Profession / Industry", key="reg_prof")
            pw = st.text_input("Password", type="password", key="reg_pw")
            pw2 = st.text_input("Confirm password", type="password", key="reg_pw2")
            consent = st.checkbox("I consent to anonymized use of my data for research (confidential)", key="reg_consent")
            if st.button("Register", key="btn_register"):
                if not name or not email_r or not pw:
                    st.warning("Name, email and password are required.")
                elif pw != pw2:
                    st.warning("Passwords do not match.")
                elif not consent:
                    st.warning("Consent is required to store assessment data.")
                else:
                    ok, msg = register_user(name, email_r, pw, profession, consent)
                    if ok:
                        st.success(msg + " Please login.")
                    else:
                        st.error(msg)
    else:
        # safe display for logged-in user
        uname = st.session_state.user.get("name") if st.session_state.user else "User"
        st.markdown(f"**Logged in as:** {html.escape(str(uname))}")
        if st.button("Logout", key="btn_logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.music_started = False
            st.rerun()
with right_col:
    st.write("Navigate modules using the sidebar. If you'd like all slides slide-by-slide, use Slides → choose a section → Next/Prev or auto-play.")

# If not logged in show basic footer and stop (allow browsing if you want; here we let them view some modules)
if not st.session_state.logged_in:
    st.info("Please login/register to save data or personalize your experience. You can browse most tools as a guest but saving requires login.")
    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Sidebar: Menu & Options ------------------------------
st.sidebar.header("Menu")
menu = st.sidebar.radio("Go to", ["Dashboard", "Slides", "Assessment", "Breathing", "Problem Solver", "Teamwork", "Journal", "Games", "Progress", "My Plans", "Admin"], index=0)
st.sidebar.markdown("---")
st.sidebar.subheader("Audio")
enable_music = st.sidebar.checkbox("Enable background music", value=True, key="enable_music")
music_mode = st.sidebar.selectbox("Music mode", ["Auto (choose one uploaded)", "None"], index=0)
st.sidebar.markdown("---")
st.sidebar.caption("Data stored locally (SQLite). Admin export using passphrase in Admin page.")


# Start background music if user logged in and music not started
if st.session_state.logged_in and enable_music and st.session_state.music_started and music_mode.startswith("Auto"):
    chosen = choose_music()
    if chosen:
        try:
            # attempt to stream the file path
            st.audio(chosen, format="audio/mp3")
        except Exception:
            # fallback: open and play bytes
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
    # merged intro from slides 1-13 with light edits
    st.subheader("What is CPR?")
    st.markdown(textwrap.dedent("""
        Calmness, Productivity & Resilience (CPR) is a practical approach to workplace well-being.
        This application brings together guided breathing, evidence-based assessment, problem-solving tools,
        teamwork exercises, and short mindful games — all designed to protect mental health at work,
        improve concentration, and build sustainable coping strategies.
    """))
    st.subheader("Why use CPR?")
    st.markdown(textwrap.dedent("""
        Continuous exposure to workplace stressors can degrade performance and wellbeing.
        CPR provides short, actionable interventions (breathing, micro-games, journaling, problem trees)
        that restore focus, reduce arousal, and help users translate stress into manageable action.
    """))

    # Latest stress score (if available)
    if st.session_state.logged_in and st.session_state.user:
        uid = st.session_state.user.get("id")
        rows = get_assessments(uid)
        if rows:
            latest_score = rows[-1][0]
            lbl, adv = format_assessment(latest_score)
            col1, col2 = st.columns([1,2])
            col1.metric("Latest stress score", latest_score)
            col2.write("Interpretation:"); col2.write(lbl)
            st.write("Advice:", adv)
        else:
            st.info("No assessments yet. Use Assessment to begin tracking.")
    else:
        st.info("Sign in to see personalized progress and saved activities.")

    st.markdown("---")
    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Module: E-Learning Workshops --------------------
elif menu == "Slides":
    st.header("🎓 CPR E-Learning Workshops")

    # ---- Workshop Data ----
    workshops = [
        {
            "title": "1. Managing Stress",
            "desc": (
                "Learn how to identify stress triggers, understand their impact on your body and emotions, "
                "and apply relaxation and breathing techniques to restore calmness."
            ),
            "file": "managing_stress.mp4"
        },
        {
            "title": "2. Managing Problems",
            "desc": (
                "Discover step-by-step strategies for approaching everyday challenges calmly and logically. "
                "Transform problems into manageable goals using practical coping methods."
            ),
            "file": "managing_problem.mp4"
        },
        {
            "title": "3. Get Going, Keep Doing",
            "desc": (
                "Stay motivated and consistent. Learn how to overcome procrastination, set realistic goals, "
                "and maintain momentum even when you feel low on energy."
            ),
            "file": "get_going_keep_doing.mp4"
        },
        {
            "title": "4. Strengthening Social Network",
            "desc": (
                "Understand how meaningful social connections improve resilience. "
                "Explore techniques to build trust, empathy, and a strong support system."
            ),
            "file": "strengthening_social_network.mp4"
        },
        {
            "title": "5. Staying Calm and Looking Forward",
            "desc": (
                "Conclude your journey with mindfulness and hope. "
                "Practice gratitude, visualization, and future-focused thinking to sustain inner peace."
            ),
            "file": "staying_calm_and_looking_forward.mp4"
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
    st.header("Guided Breathing — Box Breathing (play video)")
    st.markdown(textwrap.dedent("""
        Box breathing is a simple but powerful technique: inhale — hold — exhale — pause.
        It increases parasympathetic tone, lowers heart rate and improves focus.
        Follow the short video below; click Play to begin. Background music will continue if enabled.
    """))

    # Show the video with a Play button (Streamlit's st.video shows a player)
    if os.path.exists(BREATHING_VIDEO):
        st.video(BREATHING_VIDEO, start_time=0)
    else:
        st.warning(f"Breathing video file not found: {BREATHING_VIDEO}. Please add it to the project folder.")

    st.markdown("---")
    st.subheader("Visual guide & voice")
    st.write("Use the Start / Stop controls below to run an animated visual cue plus browser voice guidance. (Click Start and then Stop when done.)")

    # breathing pattern choices
    pattern = st.selectbox("Choose pattern", ["3-3-3 (recommended)", "4-7-8 (relaxing)", "Custom"], index=0, key="breath_pattern")
    if pattern == "Custom":
        inh = st.number_input("Inhale seconds", min_value=1, max_value=10, value=3, key="inh_custom")
        hold = st.number_input("Hold seconds", min_value=0, max_value=15, value=3, key="hold_custom")
        exh = st.number_input("Exhale seconds", min_value=1, max_value=15, value=3, key="exh_custom")
    else:
        if pattern.startswith("3-3-3"):
            inh, hold, exh = 3, 3, 3
        else:
            inh, hold, exh = 4, 7, 8

    cycles = st.number_input("Number of cycles", min_value=1, max_value=20, value=4, key="breath_cycles")

    # simple CSS + JS animated pulsing circle and speak via SpeechSynthesis
    total = inh + hold + exh
    # Build the HTML for visual + JS
    breath_html = f"""
    <div style="display:flex;flex-direction:column;align-items:center;justify-content:center;">
      <svg id="breath_svg" width="220" height="220" viewBox="0 0 100 100">
        <circle id="breath_circle" cx="50" cy="50" r="20" fill="#7fbfff" opacity="0.95"></circle>
      </svg>
      <div id="breath_text" style="font-family:'Times New Roman',serif;font-size:20px;color:#023047;margin-top:8px;">Ready</div>
    </div>
    <script>
    (function(){{
      const cycles = {cycles};
      const inh = {inh} * 1000;
      const hold = {hold} * 1000;
      const exh = {exh} * 1000;
      const total = inh + hold + exh;
      let running = false;
      window.startBreath = async function() {{
        if (running) return;
        running = true;
        for (let c=0; c<cycles; c++) {{
          if (!running) break;
          document.getElementById('breath_text').innerText = 'Inhale';
          // scale up
          document.getElementById('breath_circle').setAttribute('r', 38);
          if (window.speechSynthesis) {{
            window.speechSynthesis.cancel();
            window.speechSynthesis.speak(new SpeechSynthesisUtterance('Inhale'));
          }}
          await new Promise(r=>setTimeout(r, inh));
          if (!running) break;
          document.getElementById('breath_text').innerText = 'Hold';
          if (window.speechSynthesis) window.speechSynthesis.speak(new SpeechSynthesisUtterance('Hold'));
          await new Promise(r=>setTimeout(r, hold));
          if (!running) break;
          document.getElementById('breath_text').innerText = 'Exhale';
          document.getElementById('breath_circle').setAttribute('r', 18);
          if (window.speechSynthesis) window.speechSynthesis.speak(new SpeechSynthesisUtterance('Exhale'));
          await new Promise(r=>setTimeout(r, exh));
        }}
        document.getElementById('breath_text').innerText = 'Session complete';
        if (window.speechSynthesis) window.speechSynthesis.speak(new SpeechSynthesisUtterance('Session complete. Notice how you feel.'));
        running = false;
      }};
      window.stopBreath = function() {{
        running = false;
        if (window.speechSynthesis) try{{ window.speechSynthesis.cancel(); }}catch(e){{console.error(e);}}
        document.getElementById('breath_text').innerText = 'Stopped';
      }};
    }})();
    </script>
    """

    components_html = st.components.v1.html
    components_html(breath_html, height=350)

    if st.button("Start Guided Breathing", key="start_breath_btn"):
        st.components.v1.html("<script>if(window.startBreath) window.startBreath();</script>", height=0)
    if st.button("Stop Guided Breathing", key="stop_breath_btn"):
        st.components.v1.html("<script>if(window.stopBreath) window.stopBreath();</script>", height=0)

    # Subtle music while breathing
    if enable_music and st.session_state.logged_in and music_mode.startswith("Auto"):
        chosen = choose_music()
        if chosen:
            try:
                st.audio(chosen, format="audio/mp3")
            except Exception:
                with open(chosen, "rb") as f:
                    st.audio(f.read())

    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

# ----------------------- Module: Problem Solver ------------------------------
elif menu == "Problem Solver":
    st.header("Problem Solver — Problem Tree to Action Plan")
    st.markdown(textwrap.dedent("""
        Use the Problem Tree approach: describe a root problem and list the causes (leaves).
        The app will propose small actionable steps and save any plan to 'My Plans'.
    """))
    root = st.text_input("Root problem (brief)")
    leaves = st.text_area("Root causes (one per line)", height=160)
    if st.button("Generate Action Plan", key="gen_plan"):
        if not root.strip():
            st.warning("Please describe the main problem.")
        else:
            leaves_list = [l.strip() for l in leaves.splitlines() if l.strip()]
            actions = []
            for lf in leaves_list:
                low = lf.lower()
                if any(x in low for x in ["deadline","workload","too much","overload"]):
                    actions.append(f"Break tasks related to '{lf}' into smaller pieces; negotiate deadlines; delegate.")
                elif any(x in low for x in ["manager","boss","supervisor","lead"]):
                    actions.append(f"Prepare a short factual update and request a one-to-one re: '{lf}'.")
                elif any(x in low for x in ["family","home","partner","child"]):
                    actions.append(f"Set boundaries and schedule dedicated family time to reduce conflict around '{lf}'.")
                else:
                    actions.append(f"List small first steps for '{lf}' and identify who can help.")
            if not actions:
                actions = ["No causes provided — try listing at least one cause."]
            plan_text = f"Problem: {root}\n\nCauses:\n" + "\n".join(f"- {l}" for l in leaves_list) + "\n\nSuggested actions:\n" + "\n".join(f"- {a}" for a in actions)
            st.text_area("Generated Action Plan (editable)", value=plan_text, height=280, key="plan_output")
            if st.button("Save Action Plan", key="save_plan_btn"):
                if st.session_state.logged_in and st.session_state.user:
                    save_plan(st.session_state.user.get("id"), f"Plan for {root[:40]}", plan_text)
                    st.success("Plan saved to My Plans.")
                else:
                    st.info("Login to save your action plan.")

    st.markdown(f"<div class='footer'>{FOOTER_CITATION}</div>", unsafe_allow_html=True)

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

# ----------------------- Module: Journal ------------------------------------
elif menu == "Journal":
    st.header("Journal — Reflect & Release")
    st.markdown("Write about your day, your gratitude, or a short reflection. Journaling improves emotional clarity and resilience.")
    entry = st.text_area("Write your reflection here:", height=220, key="journal_entry")
    if st.button("Save Entry", key="save_journal"):
        if entry.strip():
            if st.session_state.logged_in and st.session_state.user:
                save_journal(st.session_state.user.get("id"), entry.strip())
                st.success("Journal saved.")
                # clear input
                st.session_state.journal_entry = ""
                st.rerun()
            else:
                st.info("Login to save your journal entries.")
        else:
            st.warning("Write something before saving.")
    st.markdown("---")
    st.subheader("Recent entries")
    if st.session_state.logged_in and st.session_state.user:
        entries = get_journals(st.session_state.user.get("id"))
        if entries:
            for e, dt in entries[:10]:
                st.markdown(f"<div class='card' style='margin-bottom:10px;'><div style='font-size:13px;color:#3b6b5b;'>Saved: {dt}</div><div style='margin-top:8px'>{html.escape(e).replace(chr(10),'<br>')}</div></div>", unsafe_allow_html=True)
        else:
            st.info("No entries yet.")
    else:
        st.info("Login to see saved journal entries.")
    if enable_music and st.session_state.logged_in and music_mode.startswith("Auto"):
        chosen = choose_music()
        if chosen:
            st.audio(chosen, format="audio/mp3")

# ----------------------- Module: Games (combined) ---------------------------
elif menu == "Games":
    st.header("Calm Focus Challenge — Combined Games")
    st.markdown("Choose one of the two game modes. Manual control: Start / Stop / Restart.")
    gamemode = st.selectbox("Game mode", ["Tap to Calm (Breathing Rhythm)", "Focus Drop (Attention)"], key="game_mode_select")
    # ensure user has a name for storing results; allow guest mode
    username = st.session_state.user.get("name") if (st.session_state.user and "name" in st.session_state.user) else "Guest"
    user_id = st.session_state.user.get("id") if (st.session_state.user and "id" in st.session_state.user) else 0

    # play music
    if enable_music and st.session_state.logged_in and music_mode.startswith("Auto"):
        chosen = choose_music()
        if chosen:
            try:
                st.audio(chosen, format="audio/mp3")
            except Exception:
                with open(chosen, "rb") as f:
                    st.audio(f.read())

    # ----- Tap to Calm: rhythm tapping -----
    if gamemode.startswith("Tap"):
        st.subheader("Tap to Calm — synchronize with the pulse")
        st.write("A pulsing circle animates inhale→hold→exhale. Tap 'Tap' when the circle is largest (end of inhale). Each correct tap increases your Calm Score.")
        # parameters
        inhale = st.slider("Inhale seconds", 2, 6, 3, key="game_inhale")
        hold = st.slider("Hold seconds", 0, 4, 1, key="game_hold")
        exhale = st.slider("Exhale seconds", 2, 6, 3, key="game_exhale")
        rounds = st.number_input("Rounds (taps)", min_value=3, max_value=30, value=8, key="game_rounds")

        # game state initializers
        if "tap_running" not in st.session_state:
            st.session_state.tap_running = False
        if "tap_round" not in st.session_state:
            st.session_state.tap_round = 0
        if "tap_score" not in st.session_state:
            st.session_state.tap_score = 0

        col1, col2, col3 = st.columns([1,1,1])
        if col1.button("Start Tap Game", key="start_tap"):
            st.session_state.tap_running = True
            st.session_state.tap_round = 0
            st.session_state.tap_score = 0
            st.experimental_rerun()
        if col2.button("Stop Tap Game", key="stop_tap"):
            st.session_state.tap_running = False
            st.experimental_rerun()
        if col3.button("Reset Tap Score", key="reset_tap"):
            st.session_state.tap_score = 0
            st.session_state.tap_round = 0
            st.success("Tap score reset.")

        # display pulsing circle and Tap button
        # We'll implement timing and judging using JS: pulse cycles and a small window for correctness
        game_js = f"""
        <div style="text-align:center;">
            <svg width="200" height="200" id="tap_svg">
                <circle id="tap_circle" cx="100" cy="100" r="30" fill="#7fbfff"></circle>
            </svg>
            <div style="margin-top:8px;"><button id="tap_btn" style="padding:12px 24px;border-radius:8px;background:linear-gradient(90deg,#4facfe,#43e97b);color:#fff;border:none;font-weight:700;">Tap</button></div>
            <div id="tap_status" style="margin-top:6px;font-family: 'Times New Roman', serif;color:#023047;"></div>
        </div>
        <script>
        (function(){{
            let inhale = {inhale} * 1000;
            let hold = {hold} * 1000;
            let exhale = {exhale} * 1000;
            let rounds = {rounds};
            let total = inhale + hold + exhale;
            let running = {str(st.session_state.get('tap_running', False)).lower()};
            window.tapRound = {st.session_state.get('tap_round', 0)};
            window.tapScore = {st.session_state.get('tap_score', 0)};
            const circle = document.getElementById('tap_circle');
            const status = document.getElementById('tap_status');
            const btn = document.getElementById('tap_btn');

            function setRadius(r) {{
                circle.setAttribute('r', r);
            }}

            let currentCycleStart = Date.now();
            let cycleTimer;

            function startCycle() {{
                let cnum = window.tapRound;
                if (cnum >= rounds) {{
                    status.innerText = 'Game complete. Score: ' + window.tapScore;
                    running = false;
                    clearInterval(cycleTimer);
                    // send results to Streamlit by creating a hidden link to change location (Streamlit will catch)
                    const result = {{score: window.tapScore, round: window.tapRound}};
                    // store in localStorage to be read by Streamlit if needed
                    localStorage.setItem('tap_result', JSON.stringify(result));
                    return;
                }}
                // Inhale: expand (end of inhale is the target)
                setRadius(60);
                status.innerText = 'Round ' + (cnum+1) + ': Inhale';
                currentCycleStart = Date.now();
                setTimeout(()=>{{
                    // Hold
                    status.innerText = 'Hold';
                }}, inhale);
                setTimeout(()=>{{
                    // Exhale: contract
                    setRadius(25);
                    status.innerText = 'Exhale';
                }}, inhale + hold);
                // schedule next cycle
                window.tapRound = window.tapRound + 1;
            }}

            btn.onclick = function() {{
                // user tapped — judge whether the tap falls within 'target window' (end of inhale ± 700ms)
                let now = Date.now();
                // compute position in current cycle relative to cycle start
                let elapsed = (now - currentCycleStart) % (total);
                let target = inhale; // expected target
                let delta = Math.abs(elapsed - target);
                // allow window 900ms
                if (delta <= 900) {{
                    window.tapScore += 1;
                    status.innerText = 'Good timing! (+1)';
                }} else {{
                    window.tapScore = Math.max(0, window.tapScore - 1);
                    status.innerText = 'Off timing (−1). Try again.';
                }}
                // store each tap state to localStorage
                localStorage.setItem('tap_round', window.tapRound);
                localStorage.setItem('tap_score', window.tapScore);
            }};

            if (running) {{
                // start cycles repeatedly
                startCycle();
                cycleTimer = setInterval(startCycle, total);
            }} else {{
                status.innerText = 'Press Start to begin the Tap to Calm game.';
            }}
        }})();
        </script>
        """
        st.components.v1.html(game_js, height=320)

        # Read results from browser localStorage by injecting JS that writes into a temporary element and read via st.experimental_get_query_params is not available.
        # Instead, provide a manual "Save results" button which reads values from JS via prompt fallback.
        if st.button("Save Tap Game Result (enter score manually)", key="save_tap_manual"):
            # user types score — simple manual input to record
            try:
                score_input = st.number_input("Enter score to save", min_value=0, max_value=1000, value=st.session_state.get("tap_score", 0), key="tap_manual_input")
                # store
                if st.session_state.logged_in and st.session_state.user:
                    save_calm_activity(user_id, username, "Tap to Calm", int(score_input))
                    st.success("Tap result saved.")
                else:
                    st.info("Login to save results.")
            except Exception as e:
                st.error(f"Could not save result: {e}")

    # ----- Focus Drop: attention game -----
    else:
        st.subheader("Focus Drop — click the blue drops, avoid red ones")
        st.write("Manual control: Start / Stop. Click blue drops as they fall. Each correct click adds points; incorrect clicks subtract points.")
        if "drop_running" not in st.session_state:
            st.session_state.drop_running = False
        if "drop_score" not in st.session_state:
            st.session_state.drop_score = 0

        colA, colB, colC = st.columns([1,1,1])
        if colA.button("Start Focus Drop", key="start_drop"):
            st.session_state.drop_running = True
            st.session_state.drop_score = 0
            st.experimental_rerun()
        if colB.button("Stop Focus Drop", key="stop_drop"):
            st.session_state.drop_running = False
            st.experimental_rerun()
        if colC.button("Save Focus Score", key="save_drop"):
            if st.session_state.logged_in and st.session_state.user:
                save_calm_activity(user_id, username, "Focus Drop", int(st.session_state.get("drop_score", 0)))
                st.success("Focus Drop score saved.")
            else:
                st.info("Login to save results.")

        # implement simple falling drops with JS
        drop_js = f"""
        <div style="position:relative; height:260px; border-radius:8px; background:linear-gradient(180deg,#e6f7ff,#eafaf0); overflow:hidden;">
          <canvas id="dropCanvas" width="800" height="260"></canvas>
        </div>
        <script>
        (function(){{
          let canvas = document.getElementById('dropCanvas');
          let ctx = canvas.getContext('2d');
          let drops = [];
          let running = {str(st.session_state.get('drop_running', False)).lower()};
          let score = {st.session_state.get('drop_score', 0)};
          function spawnDrop(){{
            let x = Math.random() * (canvas.width - 40) + 20;
            let speed = 1 + Math.random()*2;
            let isBlue = Math.random() > 0.25; // blue 75%, red 25%
            drops.push({{x:x,y:-20,r:12,speed:speed,blue:isBlue}});
          }}
          function draw(){{
            ctx.clearRect(0,0,canvas.width,canvas.height);
            for(let i=0;i<drops.length;i++){{
              let d = drops[i];
              ctx.beginPath();
              ctx.arc(d.x, d.y, d.r, 0, Math.PI*2);
              ctx.fillStyle = d.blue ? '#7fbfff' : '#ff6b6b';
              ctx.fill();
              d.y += d.speed;
            }}
            // remove off-canvas
            drops = drops.filter(d => d.y < canvas.height+20);
            // draw score
            ctx.fillStyle = '#023047';
            ctx.font = '18px Times New Roman';
            ctx.fillText('Score: ' + score, 10, 24);
          }}
          canvas.addEventListener('click', function(e){{
            let rect = canvas.getBoundingClientRect();
            let mx = e.clientX - rect.left;
            let my = e.clientY - rect.top;
            for(let i = drops.length-1; i>=0; i--) {{
              let d = drops[i];
              let dist = Math.hypot(d.x - mx, d.y - my);
              if(dist <= d.r+6) {{
                if(d.blue) score += 1; else score = Math.max(0, score-1);
                drops.splice(i,1);
              }}
            }}
          }});
          let spawnTimer;
          let animTimer;
          if(running){{
            spawnTimer = setInterval(spawnDrop, 700);
            animTimer = setInterval(draw, 30);
          }} else {{
            // initial render
            draw();
          }}
          // store score to localStorage for manual saving
          setInterval(()=>{{
            localStorage.setItem('drop_score', score);
          }}, 1000);
        }})();
        </script>
        """
        st.components.v1.html(drop_js, height=280)
        st.write("Tip: Click the blue drops. Avoid red drops. Save your score when ready.")
        st.write("Current score (manual):", st.session_state.get("drop_score", 0))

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

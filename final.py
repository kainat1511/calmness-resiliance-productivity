# app.py  (integrated and reorganized from your provided blank.py)
import streamlit as st
from PIL import Image
import os
import csv
import pandas as pd
from datetime import datetime
import sqlite3
import time
import textwrap
import speech_recognition as sr
from io import BytesIO

# ---------------------------
# Imports and helper functions
# ---------------------------

# Page config (single unified call)
st.set_page_config(page_title="Calmness, Productivity & Resilience", layout="wide")

# ==================== TRANSLATION DICTIONARY ====================
TRANSLATIONS = {
    "en": {
        "title": "🌸 Calmness, Productivity & Resilience 🌈",
        "subtitle": "Breathe deeply. Work mindfully. Rise stronger every day.",
        "welcome": "Welcome — a short practical toolkit to reduce workplace stress and build resilience",
        "get_started": "Get Started",
        "start_app": "🚀 Start App",
        "login": "🔐 Login",
        "register": "📝 Register",
        "dashboard": "Dashboard",
        "elearning": "E-Learning",
        "assessment": "Assessment",
        "breathing": "Breathing",
        "problem_solver": "Problem Solver",
        "teamwork": "Teamwork",
        "progress": "Progress",
        "admin": "Admin",
        "end": "End",
        "logout": "🔒 Logout",
        "logout_confirm": "You have been logged out.",
        "language": "Language / زبان",
        "english": "English",
        "urdu": "اردو",
        "microphone": "🎤 Record Voice",
        "stop_recording": "⏹ Stop Recording",
        "submit_assessment": "Submit Assessment",
        "welcome_back": "Welcome back, ",
        "invalid_credentials": "Invalid username or password.",
        "create_account": "Account created successfully for ",
        "username_exists": "Username already exists.",
        "username": "Username",
        "password": "Password",
        "email": "Email",
        "fullname": "Full name",
        "confirm_password": "Confirm Password",
        "consent": "I consent to the use of my data for research and analysis purposes.",
        "fill_all_fields": "Please fill in all fields.",
        "password_mismatch": "Passwords do not match.",
        "must_consent": "You must consent to data use for research before registering.",
        "logout_sidebar": "🔒 Logout",
        "navigation": "📘 Navigation",
        "stop_music": "⏹ Stop background music",
        "voice_input": "Voice Input (Microphone)",
        "recording": "Recording... Please speak now...",
        "transcribed": "Transcribed text: ",
        "voice_error": "Error: Could not record audio. Check microphone.",
    },
    "ur": {
        "title": "🌸 سکون، پروڈکٹیویٹی اور لچکداری 🌈",
        "subtitle": "گہری سانس لیں۔ احتیاط سے کام کریں۔ ہر دن مضبوط اٹھ کھڑے ہوں۔",
        "welcome": "خوش آمدید — کام کی جگہ کے دباؤ کو کم کرنے کے لیے ایک عملی ٹول کٹ",
        "get_started": "شروع کریں",
        "start_app": "🚀 ایپ شروع کریں",
        "login": "🔐 لاگ ان کریں",
        "register": "📝 رجسٹر کریں",
        "dashboard": "ڈیش بورڈ",
        "elearning": "ای لرننگ",
        "assessment": "تشخیص",
        "breathing": "سانس لینا",
        "problem_solver": "مسئلہ حل کنندہ",
        "teamwork": "ٹیم ورک",
        "progress": "پیش رفت",
        "admin": "ایڈمن",
        "end": "اختتام",
        "logout": "🔒 لاگ آؤٹ کریں",
        "logout_confirm": "آپ لاگ آؤٹ ہو گئے ہیں۔",
        "language": "Language / زبان",
        "english": "English",
        "urdu": "اردو",
        "microphone": "🎤 صوت ریکارڈ کریں",
        "stop_recording": "⏹ ریکارڈنگ بند کریں",
        "submit_assessment": "تشخیص جمع کریں",
        "welcome_back": "خوش آمدید، ",
        "invalid_credentials": "غلط صارف نام یا پاس ورڈ۔",
        "create_account": "کے لیے اکاؤنٹ کامیابی سے بنایا گیا ",
        "username_exists": "صارف نام پہلے سے موجود ہے۔",
        "username": "صارف نام",
        "password": "پاس ورڈ",
        "email": "ای میل",
        "fullname": "مکمل نام",
        "confirm_password": "پاس ورڈ کی تصدیق کریں",
        "consent": "میں اپنے ڈیٹا کے تحقیق اور تجزیہ کے لیے استعمال پر رضامندی دیتا ہوں۔",
        "fill_all_fields": "براہ کرم تمام فیلڈز بھریں۔",
        "password_mismatch": "پاس ورڈ میل نہیں کھا رہے۔",
        "must_consent": "رجسٹر کرنے سے پہلے آپ کو تحقیق کے لیے ڈیٹا کے استعمال پر رضامندی دینی ہوگی۔",
        "logout_sidebar": "🔒 لاگ آؤٹ کریں",
        "navigation": "📘 نیویگیشن",
        "stop_music": "⏹ پس منظر کی موسیقی بند کریں",
        "voice_input": "صوتی ان پٹ (مائیکروفون)",
        "recording": "ریکارڈ ہو رہا ہے... براہ کرم اب بولیں...",
        "transcribed": "لکھا ہوا متن: ",
        "voice_error": "خرابی: آڈیو ریکارڈ نہیں کیا جا سکا۔ مائیکروفون چیک کریں۔",
    }
}

def translate(key: str, lang: str = "en"):
    """Get translated text, fallback to English if not found"""
    return TRANSLATIONS.get(lang, {}).get(key, TRANSLATIONS["en"].get(key, key))

def record_audio():
    """Record audio from microphone and transcribe using speech_recognition"""
    recognizer = sr.Recognizer()
    try:
        with sr.Microphone() as source:
            st.info(translate("recording", st.session_state.get("language", "en")))
            audio = recognizer.listen(source, timeout=10)
        try:
            text = recognizer.recognize_google(audio)
            return text
        except sr.UnknownValueError:
            st.warning("Could not understand audio. Please try again.")
            return None
        except sr.RequestError:
            st.warning("Could not connect to speech recognition service.")
            return None
    except Exception as e:
        st.error(f"{translate('voice_error', st.session_state.get('language', 'en'))}")
        return None

# Background animation settings (persist across reruns via session state)
if "background_animation" not in st.session_state:
    st.session_state.background_animation = True
if "background_animation_speed" not in st.session_state:
    # duration in seconds for the gradient animation cycle
    st.session_state.background_animation_speed = 18
if "language" not in st.session_state:
    st.session_state.language = "ur"  # Default to Urdu

# --- Database Connection Helper ---
def get_db_conn():
    """Create and return a connection to the SQLite database."""
    conn = sqlite3.connect("user_data.db", check_same_thread=False)
    conn.row_factory = sqlite3.Row
    # Ensure basic tables exist
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        name TEXT,
        email TEXT,
        password TEXT,
        created_at TEXT,
        consent INTEGER DEFAULT 0
    )
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS calm_activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        mode TEXT,
        calm_score INTEGER,
        date_time TEXT
    )
    """)
    conn.commit()
    return conn

# --- Assessment / persistence helpers ---
ASSESS_EXCEL = "assessment_data.xlsx"

def save_assessment(*args, filename=ASSESS_EXCEL, **kwargs):
    """
    Flexible saver:
    - If called as save_assessment(user_id, answers, score, category) -> save structured row.
    - If called as save_assessment(data_dict) -> try to save dict to excel.
    """
    # Case 1: (user_id, answers, score, cat)
    if len(args) >= 3:
        user_id = args[0]
        answers = args[1]
        score = args[2]
        category = args[3] if len(args) >= 4 else ""
        row = {
            "user_id": user_id,
            "score": score,
            "category": category,
            "answers": "|".join(str(x) for x in answers),
            "created_at": datetime.now().isoformat(sep=" ", timespec="seconds")
        }
        try:
            df_existing = pd.read_excel(filename)
            df = pd.concat([df_existing, pd.DataFrame([row])], ignore_index=True)
        except FileNotFoundError:
            df = pd.DataFrame([row])
        df.to_excel(filename, index=False)
        return True
    # Case 2: dict or dataframe passed via keyword 'data'
    elif "data" in kwargs:
        data = kwargs["data"]
        try:
            df_existing = pd.read_excel(filename)
            df_new = pd.DataFrame([data])
            df = pd.concat([df_existing, df_new], ignore_index=True)
        except FileNotFoundError:
            df = pd.DataFrame([data])
        df.to_excel(filename, index=False)
        return True
    else:
        # Fallback: try to save args as row
        try:
            df = pd.DataFrame([args])
            df.to_excel(filename, index=False)
            return True
        except Exception:
            return False

def format_assessment(score):
    """Return a tuple of (interpretation, advice) based on score."""
    if score <= 15:
        interp = "🟢 Low Stress — You seem calm and resilient!"
        advice = "Maintain your routines, practice 3–5 min breathing if needed."
    elif score <= 20:
        interp = "🟡 Fairly Low Stress"
        advice = "Try short breathing breaks and mindfulness for 5–10 minutes daily."
    elif score <= 25:
        interp = "🟠 Moderate Stress"
        advice = "Practice structured breathing (4-7-8), short walks, and micro-breaks."
    elif score <= 30:
        interp = "🔴 Severe Stress"
        advice = "Consider longer calm sessions, talk with a peer/mentor, and reassess workload."
    else:
        interp = "⚠️ Potentially Dangerous"
        advice = "Please consult a professional and pause work if needed."
    return interp, advice

# --- Music helpers & placeholders ---
enable_music = True            # toggleable flag used through app
music_mode = "Auto"           # options: "Auto", "Manual", etc.

def choose_music():
    """
    Try to find a calming audio file in current directory or assets/.
    Return path to first .mp3 found, else return None.
    """
    candidates = []
    for d in (".", "assets", "audio"):
        if os.path.isdir(d):
            for f in os.listdir(d):
                if f.lower().endswith("nature.mp3"):
                    candidates.append(os.path.join(d, f))
    # also check root file names users referenced
    for candidate in ["nature.mp3"]:
        if os.path.exists(candidate):
            return candidate
    return candidates[0] if candidates else None

# --- Assessment retrieval ---
def get_assessments(user_id=None):
    """
    Read assessment_data.xlsx and return DataFrame or list of records.
    If user_id provided, filter for that user.
    """
    if not os.path.exists(ASSESS_EXCEL):
        return pd.DataFrame()
    try:
        df = pd.read_excel(ASSESS_EXCEL)
        if user_id is not None:
            # user_id may be username or numeric id - try both
            if isinstance(user_id, int) or str(user_id).isdigit():
                df = df[df["user_id"] == user_id]
            else:
                df = df[df["user_id"].astype(str) == str(user_id)]
        return df
    except Exception:
        return pd.DataFrame()

# --- CSV helpers used by workshop modules (kept as originally provided) ---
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

# ---------------------------
# UI: Cover / Title / Images
# ---------------------------

# --- Custom CSS for Enhanced Visuals (kept as you had it) ---
# Build CSS dynamically so animation can be toggled and speed adjusted at runtime
speed = int(st.session_state.get("background_animation_speed", 18))
anim_css = f"animation: gradientShift {speed}s ease infinite;" if st.session_state.get("background_animation", True) else ""
sidebar_anim = f"animation: gradientShift {max(18, speed + 2)}s ease infinite;" if st.session_state.get("background_animation", True) else ""
section_anim = f"background-size: 300% 300%; animation: gradientShift {max(8, int(speed * 0.7))}s ease infinite;" if st.session_state.get("background_animation", True) else "background-size: 300% 300%;"

css = """<style>
        /* Animated gradient background keyframes */
        @keyframes gradientShift {{
            0% {{ background-position: 0% 50%; }}
            50% {{ background-position: 100% 50%; }}
            100% {{ background-position: 0% 50%; }}
        }}
        body {{
            background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #a1c4fd, #c2e9fb);
            background-size: 400% 400%;
            {anim_css}
            font-family: 'Poppins', sans-serif;
        }}
        .title {{
            text-align: center;
            font-size: 70px;
            font-weight: 900;
            background: linear-gradient(90deg, #ff4b2b, #ff416c, #1e90ff, #32cd32);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            letter-spacing: 3px;
            margin-top: 40px;
            text-shadow: 2px 2px 8px rgba(0,0,0,0.25);
            animation: fadeIn 2s ease-in-out;
        }}
        .subtitle {{
            text-align: center;
            font-size: 22px;
            color: #2d3436;
            margin-bottom: 50px;
            opacity: 0.9;
            animation: fadeIn 2s ease-in-out;
        }}
        .img-card {{
            text-align: center;
            transition: transform 0.5s ease, box-shadow 0.5s ease;
        }}
        .img-card img {{
            border-radius: 25px;
            width: 300px;
            height: 200px;
            object-fit: cover;
            box-shadow: 0 10px 25px rgba(0,0,0,0.25);
        }}
        .img-card:hover {{
            transform: scale(1.07);
        }}
        .caption {{
            font-size: 22px;
            font-weight: 600;
            color: #1e272e;
            margin-top: 12px;
        }}
        .calmness-card {{
            margin-top: 0px;
        }}
        .footer {{
            text-align: center;
            margin-top: 60px;
            font-size: 15px;
            color: #2f3542;
            opacity: 0.85;
        }}
        .section-box {{
            text-align: center;
            background: #ffffffcc;
            padding: 25px;
            border-radius: 20px;
            box-shadow: 0px 6px 12px rgba(0,0,0,0.1);
            width: 420px;
            margin: auto;
            margin-top: 25px;
        }}
        /* Section block used across the app for colorful headers */
        .section-block {{
            padding: 18px;
            border-radius: 14px;
            color: #fff;
            margin-bottom: 18px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.12);
            {section_anim}
        }}
        .section-block h1 {{ margin: 0; font-size: 28px; }}
        .section-block p {{ margin: 6px 0 0 0; color: rgba(255,255,255,0.95); }}
        /* Compact layout rules so pages fit into a single desktop viewport */
        :root {{ --app-font-size: 14px; --tight-padding: 8px; }}
        .stApp, .block-container, .main, .css-1d391kg {{
            background: transparent !important;
            font-size: var(--app-font-size) !important;
            padding: var(--tight-padding) !important;
        }}
        .title {{ font-size: 42px; }}
        .section-block h1 {{ font-size: 20px; }}
        .section-block p {{ font-size: 12px; }}
        h1, h2, h3, h4 {{ margin-top: 6px !important; margin-bottom: 6px !important; }}
        p, li {{ margin: 4px 0 !important; }}
        .section-box {{ padding: 12px; width: 360px; }}
        /* App-wide background and container styling to remove large white panels */
        /* Make the app background a full-bleed animated gradient and make Streamlit content panels transparent */
        [data-testid="stAppViewContainer"] {{
            background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #a1c4fd, #c2e9fb);
            background-size: 400% 400%;
            {anim_css}
            background-attachment: fixed;
            padding: 8px;
            height: 100vh;
            overflow: hidden;
        }}
        /* Constrain the Streamlit main block so pages try to fit on one screen; internal scrolling allowed but scrollbars hidden */
        [data-testid="stMainContent"] .block-container {{ max-height: calc(100vh - 60px); overflow:auto; scrollbar-width: none; -ms-overflow-style: none; }}
        [data-testid="stMainContent"] .block-container::-webkit-scrollbar {{ display: none; }}
        /* Style the sidebar with an animated soft color block */
        [data-testid="stSidebar"] {{
            background: linear-gradient(135deg,#fff8f0 0%, #f7fbff 50%, #f0f9ff 100%);
            background-size: 400% 400%;
            {sidebar_anim}
            border-radius: 12px;
            padding: 8px;
            box-shadow: 0 6px 18px rgba(0,0,0,0.06);
        }}
        [data-testid="stSidebar"] .css-1lcbmhc, [data-testid="stSidebar"] .css-1y4p8pa {{
            background: transparent !important;
        }}
        /* Ensure sidebar widgets don't show opaque white backgrounds so the sidebar gradient is visible */
        [data-testid="stSidebar"] * {{
            background: transparent !important;
            color: inherit !important;
        }}
    </style>
""".format(anim_css=anim_css, sidebar_anim=sidebar_anim, section_anim=section_anim)

st.markdown(css, unsafe_allow_html=True)

# ==================== LANGUAGE SELECTOR (Top Right) ====================
col_lang_spacer, col_lang = st.columns([8, 1])
with col_lang:
    lang_choice = st.selectbox(translate("language", st.session_state.language), 
                               ["English", "اردو"], 
                               index=0 if st.session_state.language == "en" else 1,
                               key="lang_selector")
    st.session_state.language = "en" if lang_choice == "English" else "ur"

st.markdown(translate("title", st.session_state.language), unsafe_allow_html=True)
st.markdown(f"<div class='subtitle'>{translate('subtitle', st.session_state.language)}</div>", unsafe_allow_html=True)
st.markdown(f"""
<div style='max-width:900px;margin:auto;padding:14px;border-radius:12px;background:linear-gradient(90deg,#ffffffaa,#f7f9fb);box-shadow:0 8px 20px rgba(0,0,0,0.06);'>
<h3 style='margin:0;color:#333;font-weight:700;text-align:center;'>{translate('welcome', st.session_state.language)}</h3>
<p style='margin:8px 0 0 0;color:#444;text-align:center;'>Explore interactive workshops, short breathing exercises, and practical problem-solving tools. Start with the Dashboard or jump to E-Learning to begin your journey.</p>
<div style='text-align:center;margin-top:12px;'><a href='#' style='display:inline-block;padding:8px 16px;border-radius:10px;background:linear-gradient(90deg,#ff6b6b,#6b8cff);color:white;text-decoration:none;font-weight:700;'>{translate('get_started', st.session_state.language)}</a></div>
</div>
""", unsafe_allow_html=True)

# Controls for background animation (cover page controls)
col_a, col_b = st.columns([3,1])
with col_a:
    # checkbox stores value in session_state automatically
    st.checkbox("Enable background animation", value=st.session_state.get("background_animation", True), key="background_animation")
    if st.session_state.get("background_animation", True):
        st.slider("Animation speed (seconds, lower = faster)", min_value=6, max_value=40, value=st.session_state.get("background_animation_speed", 18), key="background_animation_speed")
    else:
        st.caption("Animation disabled — reduced motion mode active.")
with col_b:
    # small visual spacer or help
    st.write("")

# --- Background music control (enable from Cover page; player appears in the sidebar and persists) ---
if "background_music_enabled" not in st.session_state:
    st.session_state.background_music_enabled = False
if "background_music_path" not in st.session_state:
    st.session_state.background_music_path = None

# Show checkbox on the cover page to enable background music. When enabled we copy the
# chosen file path into session state and render the persistent player in the sidebar.
music_checkbox = st.checkbox("Enable background music (turn on from Cover — plays in sidebar)", value=st.session_state.background_music_enabled, key="background_music_enabled")
if music_checkbox:
    # store chosen path for sidebar playback
    chosen = choose_music()
    if chosen:
        st.session_state.background_music_path = chosen
        st.info("Background music enabled. Use the player in the sidebar to stop/play as needed.")
    else:
        st.warning("No background audio files found in the project folders. Place an MP3 and try again.")

# Helper: render a colorful section block (title + optional subtitle)
def render_section_block(title: str, subtitle: str = None, color1: str = "#6b8cff", color2: str = "#ff6b6b"):
    """Render a visually pleasing section header with a two-color gradient.
    Call this at the start of major sections to create consistent, colorful blocks.
    """
    safe_title = title or ""
    safe_sub = subtitle or ""
    html = (
        f"<div class='section-block' style='background: linear-gradient(90deg,{color1},{color2});'>"
        f"<h1 style='margin:0;padding:0.15rem 0;font-size:26px;'>{safe_title}</h1>"
    )
    if safe_sub:
        html += f"<p style='margin-top:6px;font-size:14px;opacity:0.95;'>{safe_sub}</p>"
    html += "</div>"
    st.markdown(html, unsafe_allow_html=True)

# Show the three images (will show placeholder if files missing)
col1, col2, col3 = st.columns(3)
with col1:
    st.markdown("<div class='img-card calmness-card'>", unsafe_allow_html=True)
    if os.path.exists("calmness.jpg"):
        st.image("calmness.jpg", caption=None, use_container_width=False, width=300)
    else:
        st.image(Image.new("RGB", (300,200), color=(220,220,220)), caption=None, use_container_width=False, width=300)
    st.markdown("<div class='caption'>🌿 Calmness</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
with col2:
    st.markdown("<div class='img-card'>", unsafe_allow_html=True)
    if os.path.exists("productivity.jpg"):
        st.image("productivity.jpg", caption=None, use_container_width=False, width=300)
    else:
        st.image(Image.new("RGB", (300,200), color=(200,200,230)), caption=None, use_container_width=False, width=300)
    st.markdown("<div class='caption'>⚡ Productivity</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)
with col3:
    st.markdown("<div class='img-card'>", unsafe_allow_html=True)
    if os.path.exists("resilience.jpg"):
        st.image("resilience.jpg", caption=None, use_container_width=False, width=300)
    else:
        st.image(Image.new("RGB", (300,200), color=(200,230,200)), caption=None, use_container_width=False, width=300)
    st.markdown("<div class='caption'>💪 Resilience</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

st.markdown("<div class='footer'>© 2025 Calmness, Productivity & Resilience | Designed with 💖 using Streamlit</div>", unsafe_allow_html=True)

# ---------------------------
# Start App -> Login / Register
# ---------------------------

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
if "user" not in st.session_state:
    st.session_state.user = None
if "role" not in st.session_state:
    st.session_state.role = "user"

start_clicked = st.button(translate("start_app", st.session_state.language), use_container_width=True)

if start_clicked or (st.session_state.get("show_login", False) and not st.session_state.logged_in):
    st.session_state.show_login = True

if st.session_state.get("show_login", False) and not st.session_state.logged_in:
    # Show Login/Register tabs
    tab1, tab2 = st.tabs([translate("login", st.session_state.language), translate("register", st.session_state.language)])

    # --- LOGIN TAB ---
    with tab1:
        with st.form("login_form"):
            st.markdown("<div class='section-box'>", unsafe_allow_html=True)
            st.markdown(f"### {translate('login', st.session_state.language)}")
            username = st.text_input(translate("username", st.session_state.language), placeholder="Enter your username")
            password = st.text_input(translate("password", st.session_state.language), type="password", placeholder="Enter your password")
            
            col_login, col_voice = st.columns([2, 1])
            with col_login:
                submitted = st.form_submit_button("✅ Login")
            with col_voice:
                if st.form_submit_button(translate("microphone", st.session_state.language)):
                    voice_input = record_audio()
                    if voice_input:
                        st.session_state["voice_username"] = voice_input
                        st.info(f"{translate('transcribed', st.session_state.language)}{voice_input}")
            st.markdown("</div>", unsafe_allow_html=True)

            if submitted:
                if username and password:
                    # simple auth: check sqlite users table
                    conn = get_db_conn(); c = conn.cursor()
                    c.execute("SELECT id, username, name, email, consent FROM users WHERE username=? AND password=?", (username, password))
                    user_row = c.fetchone()
                    conn.close()
                    if user_row:
                        st.session_state.logged_in = True
                        st.session_state.user = {"id": user_row["id"], "username": user_row["username"], "name": user_row["name"], "email": user_row["email"], "consent": bool(user_row["consent"])}
                        # admin detection
                        st.session_state.role = "admin" if username == "admin" else "user"
                        st.success(f"{translate('welcome_back', st.session_state.language)}{username}! 🌟")
                        st.session_state.show_login = False
                    else:
                        st.error(translate("invalid_credentials", st.session_state.language))
                else:
                    st.error(translate("fill_all_fields", st.session_state.language))

        # Forgot Password Link
        st.markdown("<br>", unsafe_allow_html=True)
        forgot = st.button("🔑 Forgot Password?")
        if forgot:
            email = st.text_input("Enter your registered email to reset password")
            if st.button("Send Reset Link"):
                if email:
                    st.info(f"📧 A password reset link has been sent to **{email}**.")
                else:
                    st.warning("Please enter your registered email.")

    # --- REGISTER TAB ---
    with tab2:
        with st.form("register_form"):
            st.markdown("<div class='section-box'>", unsafe_allow_html=True)
            st.markdown(f"### {translate('register', st.session_state.language)}")

            reg_username = st.text_input(translate("username", st.session_state.language))
            reg_name = st.text_input(translate("fullname", st.session_state.language))
            reg_email = st.text_input(translate("email", st.session_state.language))
            reg_password = st.text_input(translate("password", st.session_state.language), type="password")
            reg_confirm = st.text_input(translate("confirm_password", st.session_state.language), type="password")
            
            # Voice input for email
            col_reg_voice = st.columns([4, 1])
            with col_reg_voice[1]:
                if st.form_submit_button(translate("microphone", st.session_state.language)):
                    voice_input = record_audio()
                    if voice_input:
                        st.session_state["voice_register"] = voice_input
                        st.info(f"{translate('transcribed', st.session_state.language)}{voice_input}")
            
            consent = st.checkbox(translate("consent", st.session_state.language))

            reg_submit = st.form_submit_button("✅ Register")
            st.markdown("</div>", unsafe_allow_html=True)

            if reg_submit:
                if not all([reg_username, reg_email, reg_password, reg_confirm]):
                    st.error(translate("fill_all_fields", st.session_state.language))
                elif reg_password != reg_confirm:
                    st.error(translate("password_mismatch", st.session_state.language))
                elif not consent:
                    st.warning(translate("must_consent", st.session_state.language))
                else:
                    # Save user to sqlite (very simple)
                    conn = get_db_conn(); c = conn.cursor()
                    try:
                        c.execute("INSERT INTO users (username, name, email, password, created_at, consent) VALUES (?, ?, ?, ?, ?, ?)",
                                  (reg_username, reg_name, reg_email, reg_password, datetime.now().isoformat(sep=" ", timespec="seconds"), int(consent)))
                        conn.commit()
                        st.success(f"🎉 {translate('create_account', st.session_state.language)}{reg_username}! {translate('login', st.session_state.language)}")
                    except sqlite3.IntegrityError:
                        st.error(translate("username_exists", st.session_state.language))
                    finally:
                        conn.close()

# ---------------------------
# After login: main app with sidebar and modules
# ---------------------------
if st.session_state.logged_in:
    # Initialize additional session state items if missing
    if "progress" not in st.session_state:
        st.session_state.progress = {
            "Stress Management": 0,
            "Managing Your Problems": 0,
            "Keeping Your Focus": 0,
            "Teamwork for Well-being": 0,
            "Staying Well": 0,
        }
    if "completed" not in st.session_state:
        st.session_state.completed = [False] * 5
    if "submitted_ex" not in st.session_state:
        st.session_state.submitted_ex = {i+1: 0 for i in range(5)}

    # Sidebar + navigation (single source of truth)

    st.sidebar.title(translate("navigation", st.session_state.language))
    
    # Language selector in sidebar
    st.sidebar.write(f"**{translate('language', st.session_state.language)}**")
    sidebar_lang = st.sidebar.radio("", ["English", "اردو"], 
                                     index=0 if st.session_state.language == "en" else 1,
                                     key="sidebar_lang_selector")
    st.session_state.language = "en" if sidebar_lang == "English" else "ur"
    # If the user enabled background music on the cover page we show the persistent player here.
    if st.session_state.get("background_music_enabled"):
        chosen_path = st.session_state.get("background_music_path") or choose_music()
        if chosen_path:
            try:
                # sidebar player persists across pages
                st.sidebar.audio(chosen_path, format="audio/mp3")
            except Exception:
                try:
                    with open(chosen_path, "rb") as _f:
                        st.sidebar.audio(_f.read())
                except Exception:
                    st.sidebar.warning("Background audio could not be played.")
        # stop control
        if st.sidebar.button(translate("stop_music", st.session_state.language), key="stop_background_music"):
            st.session_state.background_music_enabled = False
            st.session_state.background_music_path = None
    # Quick logout in sidebar for convenience
    if st.session_state.logged_in:
        if st.sidebar.button(translate("logout_sidebar", st.session_state.language), key="sidebar_logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.role = "user"
            st.session_state.show_login = False
            st.success(translate("logout_confirm", st.session_state.language))
            try:
                st.experimental_rerun()
            except Exception:
                pass
    # Only show Admin to users with the admin role.
    menu_options = ["Dashboard", "E-Learning", "Assessment", "Breathing", "Problem Solver", "Teamwork", "Progress", "End"]
    if st.session_state.role == "admin":
        menu_options.append("Admin")
        menu_options.append("Hidden Admin")
    # Define workshops list at module/runtime scope so it's always available
    # This prevents NameError if other code references `workshops` when the
    # E-Learning block is not executed due to menu label mismatches.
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
    main_menu = st.sidebar.selectbox("Select a page", menu_options)

    
    main_menu = st.sidebar.radio("select a page", menu_options)

    # Persistent sidebar audio player (enabled from Cover page)
    if st.session_state.get("background_music_enabled") and st.session_state.get("background_music_path"):
        try:
            st.sidebar.audio(st.session_state.background_music_path, format="audio/mp3")
        except Exception:
            pass
        if st.sidebar.button("⏹ Stop background music", key="stop_bg_music"):
            st.session_state.background_music_enabled = False
            st.session_state.background_music_path = None

    # Logout control in sidebar (visible when logged in)
    if st.session_state.get("logged_in"):
        if st.sidebar.button("🔒 Logout"):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.role = "user"
            st.session_state.show_login = False
            try:
                st.experimental_rerun()
            except Exception:
                pass

    # -----------------------
    # Dashboard
    # -----------------------
    if main_menu == "Dashboard":
        render_section_block("🌱 INTRODUCTION", "An introduction to workplace stress, resilience and what this app offers.", color1="#6bffd6", color2="#4bd3ff")
        st.markdown("""
        Workplace stress is an important issue. Young people in particular are struggling with stress, with a staggering **48% of Gen Z**
        and **44% of Millennials** reporting that they feel stressed most or all of the time.  
        This not only impacts the communities in which we live, but also the places that we work. These rising numbers, coupled with the
        costs associated with lost productivity, highlight the need for urgent action by business leaders.  
        *(Deloitte Global Millennial Survey 2020)*
        """)
        st.markdown("""
        The **Lancet–World Psychiatric Association Commission (2022)** underscores that protecting mental health in the workplace
        is no longer optional but essential for national resilience.
        """)
        st.markdown("""
        This application is based upon **interactive learning models** and provides an opportunity for learning in an informal and confidential way,
        improving your skills and confidence according to a schedule that suits you. It takes into account your cultural and professional ecosystem,
        which at times may be the source of psychosocial pressures, but can also provide useful clues to address these issues.
        """)
        st.subheader("📘 This tool will provide you:")
        st.markdown("""
        - Orientation about adversity and stress, and training to manage stress.  
        - Strategies for managing practical problems (e.g., stressful work environments, career changes, family conflict).  
        - Behavioural activation or encouragement of a positive mindset to avoid cyclical adversity.  
        - Strengthening of social support to promote psychological wellbeing.  
        """)
        st.subheader("🌟 Expected Takeaways")
        st.markdown("""
        CPR for work will bring back life and purpose to our professional lives — just like the CPR procedure restores a struggling human body.  
        The application has been developed by psychologists, managers and developers with field experience across many countries and sectors.
        """)

        # show latest assessment score if exists
        df_ass = get_assessments(st.session_state.user.get("username") if st.session_state.user else None)
        if not df_ass.empty:
            try:
                latest = df_ass.sort_values("created_at", ascending=False).iloc[0]
                st.markdown(f"### 🔎 Latest assessment — Score: **{latest['score']}** — {latest.get('category','')}")
                interp, advice = format_assessment(latest["score"])
                st.markdown(f"**Interpretation:** {interp}")
                st.markdown(f"**Advice:** {advice}")
            except Exception:
                st.info("Assessment data present but could not be parsed cleanly.")
        else:
            st.info("No saved assessment yet — complete the Assessment module to save your stress score.")
    # ----------------------- Module: E-Learning Workshops -----------------            
    # Accept both capitalisation variants of the menu label so the block
    # defining `workshops` always runs when the user selects the E-Learning page.
    if main_menu in ("E-Learning", "E-learning"):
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
    render_section_block("🎓 CPR E-Learning Workshops", "Enhance your Calmness, Productivity & Resilience through these guided learning sessions.", color1="#ff9a9e", color2="#a1c4fd")
    st.markdown("---")

    # Let the user pick a single workshop to view — this prevents long scrolling.
    workshop_titles = [w["title"] for w in workshops]
    selected_title = st.selectbox("Choose a workshop to open", workshop_titles, key="selected_workshop")

    # ------------------ Main loop (workshops) ------------------
    for idx, w in enumerate(workshops):
        # only render the selected workshop (no long page with many expanders)
        if w["title"] != selected_title:
            continue
        ex_id = w["exercise_id"]

        with st.expander(w["title"], expanded=False):
            # Render a colorful block for the selected workshop to make each area attractive
            render_section_block(w["title"], w.get("desc", ""), color1="#ffd6e0", color2="#c2e9fb")
            st.write(w["desc"])

            col1, col2, col3 = st.columns([2, 3, 1])

            # Initialize a per-workshop open/closed flag in session state
            open_key = f"open_ex_{idx}"
            if open_key not in st.session_state:
                st.session_state[open_key] = False

            # ------------------ RIGHT: practice button + progress ------------------
            # We'll render a "Practice Exercise" button in the right column which
            # toggles the visibility of the exercise form. This keeps the main
            # page compact until the user chooses to open the exercise.
            with col3:
                # Progress / mark complete UI (kept as before)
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

                # (Practice button moved to the left column per user request)
                pass

            # ------------------ LEFT: Practice button / info ------------------
            with col1:
                if not st.session_state[open_key]:
                    if st.button("Practice Exercise", key=f"open_btn_{idx}"):
                        st.session_state[open_key] = True
                    else:
                        st.markdown("""<div style='padding:6px'>Click <b>Practice Exercise</b> to open the full exercise form below the workshop.</div>""", unsafe_allow_html=True)
                else:
                    if st.button("Close Exercise", key=f"close_btn_{idx}"):
                        st.session_state[open_key] = False
                    else:
                        st.markdown("""<div style='padding:6px'>The exercise form is open below. Use <b>Close Exercise</b> to hide it.</div>""", unsafe_allow_html=True)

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

            # (Right column UI handled earlier to avoid duplicate widget keys)
            st.markdown("---")

        # Render full-width exercise form below this workshop when opened
        if st.session_state.get(open_key):
            st.markdown("<hr>", unsafe_allow_html=True)
            with st.container():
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

    # unique-keyed sidebar download button (admin only)
    if st.session_state.get("role") == "admin":
        if os.path.exists(MASTER_CSV := MASTER_CSV):
            # show download button only when file exists
            if st.sidebar.button("📥 Download all responses (CSV)", key="download_all_csv"):
                df = load_master_as_df()
                if df.empty:
                    st.sidebar.info("No responses yet.")
                else:
                    csv_bytes = df.to_csv(index=False).encode("utf-8")
                    st.sidebar.download_button("Download CSV", data=csv_bytes, file_name=MASTER_CSV, mime="text/csv", key="csv_download_button")

    # ------------------ Admin view at bottom (admin only) ------------------
    if st.session_state.get("role") == "admin":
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

# -----------------------
# Assessment
# -----------------------
    if main_menu == "Assessment":
        render_section_block("Workplace Stress Assessment (8 items)", "Rate each statement (1=Never, 5=Very Often) to calculate your stress score and get tailored advice.", color1="#ffd6f0", color2="#ffd36b")
        st.markdown("Rate each statement on a scale: 1 = Never, 5 = Very Often. This helps calculate your stress score and give interpretation.")
        
        # Add voice input option at the top
        col_voice_title, col_voice_btn = st.columns([3, 1])
        with col_voice_btn:
            if st.button(translate("microphone", st.session_state.language), key="assess_voice"):
                voice_response = record_audio()
                if voice_response:
                    st.info(f"{translate('transcribed', st.session_state.language)}{voice_response}")
        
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
        if st.button(translate("submit_assessment", st.session_state.language), key="ass_submit"):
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
            # Save assessment (if user logged in, we save with their id/username)
            uid = st.session_state.user.get("username") if st.session_state.user else None
            save_assessment(uid, answers, score, cat)
            st.success(f"Saved — Score: {score} → {cat}")
            interp, advice = format_assessment(score)
            st.markdown(f"**Interpretation:** {interp}")
            st.markdown(f"**Advice:** {advice}")

        # Background music is controlled from the Cover page (sidebar player). To enable it,
        # turn it on from the Cover page — it will appear in the sidebar and persist across pages.

    # -----------------------
    # Breathing
    # -----------------------
    if main_menu == "Breathing":
        render_section_block("🧘 Breathing Practice", "Short guided breathing techniques to calm the nervous system.", color1="#a1c4fd", color2="#c2e9fb")
        st.markdown(textwrap.dedent("""
        This section guides you through awareness and relaxation using **Box Breathing**.
        Follow these steps:
        1. Listen to the awareness audio to get centered.
        2. Watch the guided breathing video.
        3. Practice with the manual countdown to stay in sync.
        """))

        st.markdown("---")
        st.subheader("🎧 Awareness — Breathing Guide (MP3)")
        st.markdown(textwrap.dedent("""
        This short audio helps you become aware of your breathing before starting the exercise.
        Sit comfortably, relax your shoulders, and play the audio below.
        """))

        if os.path.exists("breathing_guide.mp3"):
            st.audio("breathing_guide.mp3", format="audio/mp3")
        else:
            st.warning("Awareness MP3 not found. Please add 'breathing_guide.mp3' to your project folder.")

        st.markdown("---")

        st.subheader("🎥 Guided Breathing Video")
        st.markdown("Follow the animation video below to practice rhythmic breathing.")
        BREATHING_VIDEO = "breathing_guide.mp4"

        if os.path.exists(BREATHING_VIDEO):
            st.video(BREATHING_VIDEO)
        else:
            st.warning(f"Breathing video file not found: {BREATHING_VIDEO}")

        st.markdown("---")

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

                for phase, seconds in [("Inhale", 5), ("Hold", 5), ("Exhale", 5), ("Pause", 5)]:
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

    # -----------------------
    # Problem Solver (improved)
    # -----------------------
    # Accept different capitalisations of the menu label to ensure this section appears
    if str(main_menu).lower() == "problem solver":
        render_section_block("🌳 Problem Solver — Decision Tree & Objective Tree", "Use the Problem Tree and Decision Tree together to generate objectives and actions.", color1="#ffd36b", color2="#ff7aa2")
        st.markdown("""
            <p style='font-size:16px; color:#444;'>
            Use the <b>Problem Tree</b> approach alongside a simple <b>Decision Tree</b> view.
            Enter your root problem and one cause per line; the app will suggest concrete actions and
            present an objective for each cause so you can plan next steps side-by-side.
            </p>
        """, unsafe_allow_html=True)

        root = st.text_input("🌱 Root Problem (briefly describe your main issue)")
        leaves = st.text_area("🍂 Root Causes (write one cause per line)", height=160, placeholder="e.g., heavy workload\npoor communication\nunclear goals")

        gen = st.button("✨ Generate Decision & Objective Trees", key="gen_plan_improved")

        if gen:
            if not root or not root.strip():
                st.warning("⚠️ Please describe the main problem first.")
            else:
                leaves_list = [l.strip() for l in leaves.splitlines() if l.strip()]
                if not leaves_list:
                    st.warning("⚠️ Please enter at least one root cause (one per line).")
                else:
                    # Suggest actions for each cause (simple heuristic rules)
                    suggested_actions = []
                    for lf in leaves_list:
                        low = lf.lower()
                        if any(x in low for x in ["deadline", "workload", "too much", "overload"]):
                            suggested_actions.append(f"Break tasks related to '{lf}' into smaller steps, prioritise and delegate where possible.")
                        elif any(x in low for x in ["manager", "boss", "supervisor", "lead"]):
                            suggested_actions.append(f"Prepare a short factual update and request a one-on-one discussion about '{lf}'.")
                        elif any(x in low for x in ["family", "home", "partner", "child"]):
                            suggested_actions.append(f"Set clearer boundaries and schedule dedicated family time to reduce tension around '{lf}'.")
                        elif any(x in low for x in ["health", "sleep", "diet", "exercise"]):
                            suggested_actions.append(f"Start with one small daily habit to improve wellbeing linked to '{lf}'.")
                        else:
                            suggested_actions.append(f"Brainstorm one concrete first step to start addressing '{lf}'.")

                    # Build a Graphviz decision tree: root -> causes -> actions
                    dot_lines = ["digraph DecisionTree {", "node [shape=box, style=rounded]"]
                    # safe ids
                    dot_lines.append(f'root [label="{root.replace("\"", "\\\"")}", shape=oval, style=filled, fillcolor="#e6ffed"];')
                    for i, (cause, action) in enumerate(zip(leaves_list, suggested_actions)):
                        cid = f'c{i}'
                        aid = f'a{i}'
                        dot_lines.append(f'{cid} [label="{cause.replace("\"", "\\\"")}"];')
                        dot_lines.append(f'{aid} [label="{action.replace("\"", "\\\"")}", shape=note];')
                        dot_lines.append(f'root -> {cid};')
                        dot_lines.append(f'{cid} -> {aid};')
                    dot_lines.append('}')
                    dot = "\n".join(dot_lines)

                    # Build Objective Tree (simple positive objectives mirrored from causes)
                    obj_lines = ["digraph ObjectiveTree {", "node [shape=box, style=rounded, fillcolor=lightblue, style=filled]"]
                    obj_lines.append(f'root [label="{root.replace("\"", "\\\"")}", shape=oval];')
                    for i, cause in enumerate(leaves_list):
                        oid = f'o{i}'
                        # create a simple objective phrase
                        objective = f"Reduce / Resolve: {cause}"
                        obj_lines.append(f'{oid} [label="{objective.replace("\"", "\\\"")}"];')
                        obj_lines.append(f'root -> {oid};')
                    obj_lines.append('}')
                    obj_dot = "\n".join(obj_lines)

                    # Render side-by-side
                    left, right = st.columns(2)
                    with left:
                        st.subheader("Decision Tree")
                        try:
                            st.graphviz_chart(dot)
                        except Exception:
                            st.code(dot)
                        st.markdown("**Suggested actions (quick list):**")
                        for a in suggested_actions:
                            st.write(f"- {a}")

                    with right:
                        st.subheader("Objective Tree")
                        try:
                            st.graphviz_chart(obj_dot)
                        except Exception:
                            st.code(obj_dot)
                        st.markdown("**Objectives (one per cause):**")
                        for c in leaves_list:
                            st.write(f"- Reduce / Resolve: {c}")

                    # show a small table and allow download
                    try:
                        df_plan = pd.DataFrame({"cause": leaves_list, "action": suggested_actions, "objective": [f"Reduce / Resolve: {c}" for c in leaves_list]})
                        st.subheader("Exportable plan")
                        st.dataframe(df_plan)
                        csv_bytes = df_plan.to_csv(index=False).encode("utf-8")
                        # Only admins can download CSV exports
                        if st.session_state.get("role") == "admin":
                            st.download_button("Download plan as CSV", data=csv_bytes, file_name="problem_plan.csv", mime="text/csv")
                        else:
                            st.info("CSV downloads are available to admin users only.")
                    except Exception:
                        pass

        st.markdown("<div style='margin-top:30px; color:gray; font-size:13px; text-align:center;'>© 2025 CPR Learning Dashboard</div>", unsafe_allow_html=True)

    # -----------------------
    # Teamwork
    # -----------------------
    if main_menu == "Teamwork":
        render_section_block("Teamwork for Wellbeing", "Practical tools to improve team communication, role clarity and support.", color1="#c2fbd7", color2="#bde0fe")
        st.markdown(textwrap.dedent("""
            Teams that practice psychological safety, clear roles, and constructive feedback
            are more resilient and productive. Use the short tools below to practice and
            capture reflections you can use in team check-ins.
        """))

        tool = st.selectbox("Choose a tool", ["Active Listening", "Shared Problem Solving", "Role Clarity", "Feedback & Recognition"])

        if tool == "Active Listening":
            st.markdown("""
- Give the speaker your full attention (no interruptions)
- Reflect back the main point: "I hear you saying..."
- Ask a clarifying question: "Can you tell me more about...?"
- Validate feelings before solving: "That sounds frustrating — I can see why you'd feel that way."
""")

        elif tool == "Shared Problem Solving":
            st.markdown("""
- Define the specific problem in one sentence.
- Ask the team to propose 3 small experiments to try this week.
- Choose one owner and a measurable next step (who/what/by-when).
- Review results in the next check-in and iterate.
""")

        elif tool == "Role Clarity":
            st.markdown("""
- List core responsibilities for the role (3–5 bullets).
- Share the list with the person and ask: "Is anything missing or unclear?"
- Agree on handover points and decision boundaries.
- Revisit after two weeks and adjust based on workload.
""")

        else:
            st.markdown("""
- Start feedback with: "What worked well was..." then "What could improve is..."
- Be specific and behavior-focused, not personality-focused.
- Use a 1-minute frame: state the observation, impact, and a suggested next step.
- Recognize contributions publicly and correct privately.
""")

        st.subheader("Moderator helper")
        mod_text = st.text_area("Describe the team issue you want moderator input on", height=160, placeholder="e.g., Two team members disagree on priorities; deadlines slipping")

        if st.button("Get Moderator Suggestions", key="mod_btn"):
            if not mod_text.strip():
                st.warning("Please enter a short problem statement.")
            else:
                low = mod_text.lower()
                # Priority / workload problems
                if any(x in low for x in ["deadline", "workload", "overload", "priorit"]):
                    st.info("Suggestion: Run a quick prioritization session (15 min). Identify the top 3 tasks and assign owners.")
                    st.markdown("**Sample moderator script:**\n- 'Let's list the deliverables and agree which 2 are most critical this week.'\n- 'Who can take ownership of X and by when?')", unsafe_allow_html=True)
                # Interpersonal conflict
                elif any(x in low for x in ["conflict", "argue", "disagree", "tension", "boss", "supervisor"]):
                    st.info("Suggestion: Use a structured conversation: each person states the facts, the impact, and one desired change.")
                    st.markdown("**Sample moderator script:**\n- 'Can each of you describe the situation in one sentence (no interruption)?'\n- 'What's the impact on your work or the team?'\n- 'What's one small change that would help?'", unsafe_allow_html=True)
                # Communication / unclear expectations
                elif any(x in low for x in ["communication", "unclear", "expectations", "confusion"]):
                    st.info("Suggestion: Clarify responsibilities and deliverables, then document a short RACI or one-paragraph agreement.")
                    st.markdown("**Sample moderator script:**\n- 'Let's write down who's responsible, who's consulted, and what's the expected output for this task.'", unsafe_allow_html=True)
                else:
                    st.info("Suggestion: Break the issue into a small experiment. Try one change this week and review outcomes.")
                    st.markdown("**Sample moderator script:**\n- 'What's one small step we can agree to try this week to see if it helps?'", unsafe_allow_html=True)

        # Background music is controlled from the Cover page (sidebar player). To enable it,
        # turn it on from the Cover page — it will appear in the sidebar and persist across pages.

    # -----------------------
    # Progress
    # -----------------------
    if main_menu == "Progress":
        render_section_block("Progress & Trends", "Track assessment scores and see your progress over time.", color1="#7afcff", color2="#6b8cff")
        if st.session_state.logged_in and st.session_state.user:
            uid = st.session_state.user.get("username")
            df_ass = get_assessments(uid)
            if not df_ass.empty:
                try:
                    df_ass["created_at"] = pd.to_datetime(df_ass["created_at"])
                    df_ass = df_ass.set_index("created_at")
                    if "score" in df_ass.columns:
                        st.line_chart(df_ass["score"])
                    st.markdown("Recent assessments (latest first):")
                    st.table(df_ass.sort_index(ascending=False).head(10))
                except Exception:
                    st.info("Could not render progress chart due to data format.")
            else:
                st.info("No assessment data yet.")
        else:
            st.info("Login to see your progress.")

    # -----------------------
    # Admin
    # -----------------------
    elif main_menu == "Admin":
        render_section_block("Admin & Exports", "Administrative exports and user management.", color1="#ffb47a", color2="#ff7aa2")
        passphrase = st.text_input("Enter admin passphrase", type="password", key="admin_pass")
        if passphrase == "admin123":
            st.success("Admin access granted.")
            # show user stats
            conn = get_db_conn(); c = conn.cursor()
            c.execute("SELECT id, username, name, email, created_at, consent FROM users")
            users = c.fetchall()
            conn.close()
            if users:
                st.subheader("Registered users")
                df_users = pd.DataFrame(users, columns=["id","username","name","email","created_at","consent"])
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

    # -----------------------
    # Hidden Admin (if admin only)
    # -----------------------
    elif main_menu == "Hidden Admin":
        render_section_block("👑 Hidden Admin Panel (Hidden)", "Admin maintenance and hidden tools.", color1="#9b9bff", color2="#6bffd6")
        st.warning("Only accessible to admin users.")
        st.write("View user progress, export data, and manage modules here.")

    # footer spacing
    st.markdown("<br><br>", unsafe_allow_html=True)

    # -----------------------
    # End Page / Goodbye
    # -----------------------
    if main_menu == "End":
        # Attractive header/banner
        st.markdown(
            """
            <div style='background:linear-gradient(90deg,#6dd5ed,#2193b0);padding:24px;border-radius:12px;color:white;text-align:center;'>
                <h1 style='margin:0;padding:0;'>🌟 Thank you — Final Notes</h1>
                <p style='margin:6px 0 0 0;opacity:0.95;'>Keep practicing these tools — small changes add up.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        st.markdown('<br>', unsafe_allow_html=True)

        # Three colored summary cards
        c1, c2, c3 = st.columns(3)
        c1.markdown("""
            <div style='background:#fff7ed;padding:16px;border-radius:10px;border-left:6px solid #ffb703;'>
                <h3 style='margin:0;color:#d9480f;'>Make it a habit</h3>
                <p style='margin:6px 0 0 0;color:#333;'>Small daily practices are more powerful than occasional deep sessions.</p>
            </div>
        """, unsafe_allow_html=True)
        c2.markdown("""
            <div style='background:#f0fff4;padding:16px;border-radius:10px;border-left:6px solid #2a9d8f;'>
                <h3 style='margin:0;color:#0f766e;'>Adopt optimistic thinking</h3>
                <p style='margin:6px 0 0 0;color:#333;'>Reframe setbacks as learning opportunities and plan one step forward.</p>
            </div>
        """, unsafe_allow_html=True)
        c3.markdown("""
            <div style='background:#eef2ff;padding:16px;border-radius:10px;border-left:6px solid #6d28d9;'>
                <h3 style='margin:0;color:#4c1d95;'>Protect your wellbeing</h3>
                <p style='margin:6px 0 0 0;color:#333;'>Use these tools to prevent long-term psychosocial harm at work.</p>
            </div>
        """, unsafe_allow_html=True)

        st.markdown('<br>', unsafe_allow_html=True)

        # Main explanatory text
        st.markdown(textwrap.dedent("""
            This application is meant for healthy working professionals to provide tools to manage daily stresses and protect against future psychosocial issues at work.

            CPR for work will bring back life and purpose to our work just like the CPR procedure does to a struggling human body.

            In case you feel you need further help, please consider contacting one of our experts in confidence — your data and problems will remain secure with the professional.
        """))

        st.markdown("---")

        # Example phrases (Instead of saying X -> Say Y)
        st.subheader("Quick phrasing: how to reframe conversations")
        ex_left, ex_right = st.columns([1,1])
        ex_left.markdown("""
        <ul>
          <li><b>Instead of:</b> "I'm overwhelmed and can't do this."</li>
          <li><b>Try:</b> "I'm finding this heavy; can we reprioritise or split it into steps?"</li>
          <li><b>Instead of:</b> "They're always on my case."</li>
          <li><b>Try:</b> "I feel pressured by the current deadlines; can we discuss expectations?"</li>
        </ul>
        """, unsafe_allow_html=True)
        ex_right.markdown("""
        <ul>
          <li><b>Instead of:</b> "I can't do any more."</li>
          <li><b>Try:</b> "I need help prioritising; can you help me choose the top 2 tasks?"</li>
          <li><b>Instead of:</b> "This is pointless."</li>
          <li><b>Try:</b> "I'm struggling to see the impact; can we clarify the goal and next steps?"</li>
        </ul>
        """, unsafe_allow_html=True)

        st.markdown("---")

        # User review and feedback
        st.subheader("Leave a short review or feedback")
        review_text = st.text_area("What did you find useful? Any suggestions?", height=140, key="end_review")
        rating = st.slider("Overall usefulness (1 = low, 5 = high)", 1, 5, 4, key="end_rating")
        if st.button("Submit Review", key="submit_review"):
            if not review_text.strip():
                st.warning("Please write a short review before submitting.")
            else:
                # save to CSV (ensure header)
                header = ["timestamp", "username", "rating", "review"]
                uname = st.session_state.user.get("username") if st.session_state.user else "anonymous"
                row = [datetime.now().strftime("%Y-%m-%d %H:%M:%S"), uname, rating, review_text.strip()]
                ensure_csv_exists_generic("user_reviews.csv", header)
                append_row_to_csv("user_reviews.csv", row)
                st.success("Thanks — your review has been saved.")

        st.markdown("---")

        # Logout button
        if st.button("🔒 Logout"):
            # clear session keys and return to cover
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.role = "user"
            st.session_state.show_login = False
            st.success("You have been logged out and returned to the cover page.")
            try:
                st.experimental_rerun()
            except Exception:
                pass


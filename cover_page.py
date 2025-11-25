import streamlit as st
from PIL import Image

# --- Page Setup ---
st.set_page_config(page_title="Calmness, Productivity & Resilience", layout="wide")

# --- Custom CSS for Enhanced Visuals ---
st.markdown("""
    <style>
        /* Animated gradient background */
        @keyframes gradientShift {
            0% { background-position: 0% 50%; }
            50% { background-position: 100% 50%; }
            100% { background-position: 0% 50%; }
        }
        body {
            background: linear-gradient(-45deg, #ff9a9e, #fad0c4, #a1c4fd, #c2e9fb);
            background-size: 400% 400%;
            animation: gradientShift 18s ease infinite;
            font-family: 'Poppins', sans-serif;
        }

        /* Title styling */
        .title {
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
        }

        /* Subtitle */
        .subtitle {
            text-align: center;
            font-size: 22px;
            color: #2d3436;
            margin-bottom: 50px;
            opacity: 0.9;
            animation: fadeIn 2s ease-in-out;
        }

        /* Fade-in animation */
        @keyframes fadeIn {
            from { opacity: 0; transform: translateY(30px); }
            to { opacity: 1; transform: translateY(0); }
        }

        /* Image grid styling */
        .img-card {
            text-align: center;
            transition: transform 0.5s ease, box-shadow 0.5s ease;
        }

        .img-card img {
            border-radius: 25px;
            width: 300px;
            height: 200px;
            object-fit: cover;
            box-shadow: 0 10px 25px rgba(0,0,0,0.25);
        }

        .img-card:hover {
            transform: scale(1.07);
        }

        .caption {
            font-size: 22px;
            font-weight: 600;
            color: #1e272e;
            margin-top: 12px;
        }

        /* Offset the calmness image slightly upward */
        .calmness-card {
            margin-top: -40px; /* moves it upward */
        }

        /* Footer */
        .footer {
            text-align: center;
            margin-top: 60px;
            font-size: 15px;
            color: #2f3542;
            opacity: 0.85;
        }
    </style>
""", unsafe_allow_html=True)

# --- Title Section ---
st.markdown("<div class='title'>🌸 Calmness, Productivity & Resilience 🌈</div>", unsafe_allow_html=True)
st.markdown("<div class='subtitle'>Breathe deeply. Work mindfully. Rise stronger every day.</div>", unsafe_allow_html=True)

# --- Display 3 Images with Captions ---
col1, col2, col3 = st.columns(3)

# Calmness (slightly raised)
with col1:
    st.markdown("<div class='img-card calmness-card'>", unsafe_allow_html=True)
    st.image("calmness.jpg", caption=None, use_container_width=False)
    st.markdown("<div class='caption'>🌿 Calmness</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Productivity
with col2:
    st.markdown("<div class='img-card'>", unsafe_allow_html=True)
    st.image("productivity.jpg", caption=None, use_container_width=False)
    st.markdown("<div class='caption'>⚡ Productivity</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# Resilience
with col3:
    st.markdown("<div class='img-card'>", unsafe_allow_html=True)
    st.image("resilience.jpg", caption=None, use_container_width=False)
    st.markdown("<div class='caption'>💪 Resilience</div>", unsafe_allow_html=True)
    st.markdown("</div>", unsafe_allow_html=True)

# --- Footer ---
st.markdown("<div class='footer'>© 2025 Calmness, Productivity & Resilience | Designed with 💖 using Streamlit</div>", unsafe_allow_html=True)

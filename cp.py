import streamlit as st

# --- Page Config ---
st.set_page_config(page_title="Calmness, Productivity & Resilience", layout="wide")

# --- HTML & CSS Layout ---
st.markdown(
    """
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

    /* Main title */
    .title {
        text-align: center;
        font-size: 72px;
        font-weight: 900;
        background: linear-gradient(90deg, #ff4b2b, #ff416c, #1e90ff, #32cd32);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 3px;
        margin-top: 30px;
        text-shadow: 2px 2px 8px rgba(0,0,0,0.18);
    }

    .subtitle {
        text-align: center;
        font-size: 20px;
        color: #2d3436;
        margin-bottom: 30px;
        opacity: 0.95;
    }

    /* Flexbox row for the image cards */
    .img-row {
        display: flex;
        justify-content: center;
        align-items: flex-end;
        gap: 48px;
        margin: 40px 20px 10px 20px;
        flex-wrap: wrap;
    }

    /* Each card */
    .img-card {
        display: flex;
        flex-direction: column;
        align-items: center;
        width: 320px;
    }

    /* Image styling */
    .img-card img {
        width: 320px;
        height: 220px;
        object-fit: cover;
        border-radius: 20px;
        box-shadow: 0 12px 30px rgba(0,0,0,0.18);
        transition: transform 0.35s ease, box-shadow 0.35s ease;
    }

    .img-card:hover img {
        transform: translateY(-6px) scale(1.03);
        box-shadow: 0 20px 50px rgba(0,0,0,0.25);
    }

    /* Image caption */
    .caption {
        margin-top: 12px;
        font-size: 22px;
        font-weight: 700;
        color: #1e272e;
        display: inline-flex;
        align-items: center;
        gap: 8px;
    }

    /* Calmness card raised slightly */
    .calmness-card img,
    .calmness-card .caption {
        transform: translateY(-36px);
    }

    /* Footer */
    .footer {
        text-align: center;
        margin-top: 60px;
        font-size: 14px;
        color: #2f3542;
        opacity: 0.9;
        padding-bottom: 30px;
    }

    /* Responsive design */
    @media (max-width: 900px) {
        .img-row { gap: 24px; }
        .img-card { width: 260px; }
        .img-card img { width: 260px; height: 180px; }
        .calmness-card img, .calmness-card .caption { transform: translateY(-20px); }
        .title { font-size: 44px; }
    }
    </style>

    <!-- App Title -->
    <div class="title">🌸 Calmness, Productivity & Resilience 🌈</div>
    <div class="subtitle">Breathe deeply. Work mindfully. Rise stronger every day.</div>

    <!-- Image Cards -->
    <div class="img-row">
        <div class="img-card calmness-card">
            <img src="calmness.jpeg" alt="Calmness">
            <div class="caption">🌿 Calmness</div>
        </div>

        <div class="img-card">
            <img src="productivity.jpeg" alt="Productivity">
            <div class="caption">⚡ Productivity</div>
        </div>

        <div class="img-card">
            <img src="resilience.jpeg" alt="Resilience">
            <div class="caption">💪 Resilience</div>
        </div>
    </div>

    <!-- Footer -->
    <div class="footer">© 2025 Calmness, Productivity & Resilience | Designed with ❤️ using Streamlit</div>
    """,
    unsafe_allow_html=True,
)

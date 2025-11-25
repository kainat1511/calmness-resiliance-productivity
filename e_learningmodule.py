import streamlit as st

# =====================================================
# 💚 CPR E-LEARNING MODULE — WELL-BEING WORKSHOPS
# =====================================================

def elearning_module():
    st.sidebar.header("🎥 E-Learning Workshops")

    # ---- Workshop Data ----
    workshops = [
        {
            "title": "1. Managing Stress",
            "desc": (
                "Learn how to identify stress triggers, understand their physical and emotional impact, "
                "and apply relaxation techniques and guided breathing to stay composed during challenges."
            ),
            "file": "videos/managing_stress.mp4"
        },
        {
            "title": "2. Managing Problems",
            "desc": (
                "This workshop helps you approach problems calmly and logically. "
                "You’ll discover a step-by-step strategy for analyzing problems and turning them into achievable tasks."
            ),
            "file": "videos/managing_problem.mp4"
        },
        {
            "title": "3. Get Going, Keep Doing",
            "desc": (
                "Focus on motivation and perseverance. Learn how to overcome procrastination, "
                "maintain daily routines, and build consistency toward your personal and work goals."
            ),
            "file": "videos/get_going_keep_doing.mp4"
        },
        {
            "title": "4. Strengthening Social Network",
            "desc": (
                "Social connections are key to emotional health. Explore how to build trust, maintain relationships, "
                "and support others while also taking care of your own boundaries."
            ),
            "file": "videos/strengthening_social_network.mp4"
        },
        {
            "title": "5. Staying Calm and Looking Forward",
            "desc": (
                "End the CPR journey with calm reflection and optimism. "
                "Practice mindfulness, gratitude, and future-focused thinking to maintain a peaceful and hopeful mindset."
            ),
            "file": "videos/staying_calm_and_looking_forward.mp4"
        }
    ]

    # ---- Initialize Session State ----
    if "completed" not in st.session_state:
        st.session_state.completed = [False] * len(workshops)

    st.title("💚 CPR E-Learning Module")
    st.markdown("Enhance your **Calmness, Productivity & Resilience** through these guided workshops.")
    st.markdown("---")

    # ---- Show Each Workshop ----
    for i, w in enumerate(workshops):
        with st.expander(w["title"], expanded=True):
            st.subheader(w["title"])
            st.write(w["desc"])
            st.video(w["file"])

            # Completion button
            if not st.session_state.completed[i]:
                if st.button(f"✅ Mark '{w['title']}' as Completed", key=f"btn_{i}"):
                    st.session_state.completed[i] = True
                    st.success(f"{w['title']} marked as completed!")
            else:
                st.info(f"✅ You have already completed '{w['title']}'.")

        st.markdown("---")

    # ---- Progress Bar ----
    completed_count = sum(st.session_state.completed)
    total = len(workshops)
    progress = int((completed_count / total) * 100)

    st.sidebar.markdown("---")
    st.sidebar.write(f"**Progress:** {completed_count}/{total} workshops completed")
    st.sidebar.progress(progress / 100)
    st.sidebar.write(f"**Completion Rate:** {progress}%")

# =====================================================
# 📦 How to Integrate:
# -----------------------------------------------------
# 1️⃣ Save this as `elearning_module.py`
# 2️⃣ Keep your videos in a folder named `videos/`
# 3️⃣ In your main CPR app:
#       from elearning_module import elearning_module
#       elearning_module()
# =====================================================

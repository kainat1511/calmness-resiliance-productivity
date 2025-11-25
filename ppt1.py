import streamlit as st
import os
import time
import comtypes.client
from PIL import Image

st.set_page_config(page_title="Managing Your Stress - PPT Viewer", layout="centered")
st.title("💆 Managing Your Stress - Slide Viewer")

# === CONFIGURATION ===
PPT_FILE = "managing your Stress.pptx"
OUTPUT_FOLDER = "ppt_images"


def convert_ppt_to_images(ppt_path, out_dir):
    """Convert PowerPoint slides to PNG images using PowerPoint COM interface."""
    abs_ppt_path = os.path.abspath(ppt_path)
    abs_out_dir = os.path.abspath(out_dir)

    if not os.path.exists(abs_ppt_path):
        raise FileNotFoundError(f"PowerPoint file not found: {abs_ppt_path}")

    if not os.path.exists(abs_out_dir):
        os.makedirs(abs_out_dir)

    powerpoint = comtypes.client.CreateObject("Powerpoint.Application")
    powerpoint.Visible = 1

    try:
        presentation = powerpoint.Presentations.Open(abs_ppt_path)
        # 17 = ppSaveAsPNG
        presentation.SaveAs(abs_out_dir, 17)
        presentation.Close()
    except Exception as e:
        raise RuntimeError(f"PowerPoint conversion error: {e}")
    finally:
        powerpoint.Quit()

    # Give PowerPoint time to finish saving images
    time.sleep(2)


# --- Convert PowerPoint only if needed ---
if not os.path.exists(OUTPUT_FOLDER) or len(os.listdir(OUTPUT_FOLDER)) == 0:
    st.info("⏳ Converting PowerPoint slides to images, please wait...")
    try:
        convert_ppt_to_images(PPT_FILE, OUTPUT_FOLDER)
        st.success("✅ Conversion complete!")
    except Exception as e:
        st.error(f"❌ Conversion failed: {e}")
        st.stop()

# --- Verify output folder ---
slide_images = sorted([f for f in os.listdir(OUTPUT_FOLDER) if f.lower().endswith(".png")])
if not slide_images:
    st.error("⚠️ No PNG images were found after conversion. Check PowerPoint permissions or file name.")
    st.stop()

# --- Show slides ---
total_slides = len(slide_images)
if "slide_index" not in st.session_state:
    st.session_state.slide_index = 0

current_img = os.path.join(OUTPUT_FOLDER, slide_images[st.session_state.slide_index])
st.image(Image.open(current_img), use_container_width=True)
st.subheader(f"Slide {st.session_state.slide_index + 1} of {total_slides}")

col1, col2 = st.columns(2)
with col1:
    if st.button("⬅️ Previous", use_container_width=True):
        if st.session_state.slide_index > 0:
            st.session_state.slide_index -= 1
            st.rerun()
with col2:
    if st.button("Next ➡️", use_container_width=True):
        if st.session_state.slide_index < total_slides - 1:
            st.session_state.slide_index += 1
            st.rerun()

# --- End message ---
if st.session_state.slide_index == total_slides - 1:
    st.markdown("---")
    st.success("🎉 You’ve reached the end of *Managing Your Stress* presentation!")
    st.markdown("""
    **End**

    • We hope you enjoyed using this application  
    • Make these tools a regular part of your life  
    • Change your behaviour and break bad habits  
    • Adopt positive and optimistic thinking  
    """)

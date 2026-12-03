import streamlit as st
import cv2
import tempfile
import numpy as np
import os

st.set_page_config(page_title="Safe Content - Violence Detector", page_icon="🛡️")
st.title("🛡️ Safe Content - Koi Violence Hai?")
st.write("Video upload karo, AI batayega SAFE hai ya VIOLENT!")

uploaded_file = st.file_uploader("Video Upload Karo", type=["mp4", "avi", "mov", "mkv"])

if uploaded_file is not None:
    tfile = tempfile.NamedTemporaryFile(delete=False, suffix='.mp4')
    tfile.write(uploaded_file.read())
    video_path = tfile.name

    st.video(video_path)
    st.write("⏳ Video check ho rahi hai...")

    cap = cv2.VideoCapture(video_path)
    total_frames = 0
    violent_frames = 0
    motion_scores = []

    prev_gray = None
    frame_count = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        frame_count += 1
        # Har 3rd frame check karo taake fast chale
        if frame_count % 3 != 0:
            continue

        total_frames += 1
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        gray = cv2.resize(gray, (320, 240))

        if prev_gray is not None:
            # Do frames ke beech kitna farq hai? (Motion)
            diff = cv2.absdiff(prev_gray, gray)
            motion = np.mean(diff)
            motion_scores.append(motion)

            # Agar motion bohat tez hai = ladai jaisa movement
            if motion > 12:
                violent_frames += 1

        prev_gray = gray

    cap.release()

    avg_motion = np.mean(motion_scores) if motion_scores else 0
    violent_percent = (violent_frames / total_frames * 100) if total_frames > 0 else 0

    st.markdown("### 📊 Final Report")
    st.write(f"**Total Frames Checked:** {total_frames}")
    st.write(f"**Violent Frames:** {violent_frames}")
    st.write(f"**Average Motion Score:** {avg_motion:.2f}")

    # Final Verdict
    if violent_percent > 20:
        st.error(f"🚨 FINAL VERDICT: VIOLENT VIDEO - {violent_percent:.1f}% Violent!")
        st.write("Is video me tez ladai wali movement hai!")
    else:
        st.success(f"✅ FINAL VERDICT: SAFE VIDEO - {100-violent_percent:.1f}% Safe")
        st.write("Is video me koi violence nahi hai!")

    # os.unlink(video_path) - delete nahi karna, video player me khuli hai
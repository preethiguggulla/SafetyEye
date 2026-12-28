import base64
import os
import sys
import tempfile

import cv2
import numpy as np
import pandas as pd
import streamlit as st

sys.path.append(os.path.dirname(__file__))
from database import save_violation, get_all_violations

VIOLATIONS = ["NO-Hardhat", "NO-Mask", "NO-Safety Vest"]
COOLDOWN_SECONDS = 5


@st.cache_resource
def load_model():
    from ultralytics import YOLO
    return YOLO("models/best.pt")


def detect(model, frame, confidence):
    """Draw boxes on a frame and return the violations found."""
    found = []
    result = model(frame, conf=confidence, verbose=False)[0]
    for box in result.boxes:
        x1, y1, x2, y2 = map(int, box.xyxy[0])
        label = result.names[int(box.cls[0])]
        score = float(box.conf[0])
        if label.startswith("NO-") and label not in VIOLATIONS:
            continue  # this item is not required on this site
        color = (0, 255, 0)
        if label in VIOLATIONS:
            color = (0, 0, 255)
            found.append((label, score))
        cv2.rectangle(frame, (x1, y1), (x2, y2), color, 2)
        cv2.putText(frame, f"{label} {score:.0%}", (x1, max(y1 - 10, 20)),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
    return frame, found


def show_picture(image, caption):
    """Put the picture inside the page itself, so it cannot fail to load."""
    data = base64.b64encode(cv2.imencode(".jpg", image)[1]).decode()
    st.markdown(f'<img src="data:image/jpeg;base64,{data}" style="width:100%">',
                unsafe_allow_html=True)
    st.caption(caption)


def show_summary(found):
    missing = len(found)
    if missing:
        names = ", ".join(sorted({label.replace("NO-", "") for label, _ in found}))
        st.error(f"UNSAFE: missing {names}")
    else:
        st.success("No violations detected")


def process_image(model, data, confidence):
    frame = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_COLOR)
    if frame is None:
        st.error("Could not read this image.")
        return
    original = frame.copy()
    result, found = detect(model, frame, confidence)
    for label, score in found:
        save_violation(label, score)

    show_summary(found)
    left, right = st.columns(2)
    with left:
        show_picture(original, "Original")
    with right:
        show_picture(result, "Detected")

    if found:
        st.subheader("What is missing")
        st.table(pd.DataFrame(
            [(label.replace("NO-", ""), f"{score:.0%}") for label, score in found],
            columns=["Item", "Confidence"]))
    st.download_button("Download result image",
                       cv2.imencode(".jpg", result)[1].tobytes(),
                       "safetyeye_result.jpg", "image/jpeg")


def process_video(model, data, confidence):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as temp:
        temp.write(data)
    cap = cv2.VideoCapture(temp.name)
    fps = cap.get(cv2.CAP_PROP_FPS) or 25
    screen = st.empty()
    last_alert = {}
    total = 0
    number = 0

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        if number % 5 == 0:  # every 5th frame keeps it fast on a free server
            frame, found = detect(model, frame, confidence)
            seconds = number / fps
            for label, score in found:
                if seconds - last_alert.get(label, -COOLDOWN_SECONDS) >= COOLDOWN_SECONDS:
                    last_alert[label] = seconds
                    save_violation(label, score)
                    total += 1
            with screen.container():
                show_picture(frame, "Detecting...")
        number += 1

    cap.release()
    os.remove(temp.name)
    st.metric("Violations logged", total)


def show_log():
    st.divider()
    st.subheader("Violation Log")
    rows = get_all_violations()
    if not rows:
        st.info("No violations recorded yet!")
        return
    df = pd.DataFrame(rows, columns=["ID", "Type", "Confidence",
                                     "Timestamp", "Date", "Time"])
    counts = df["Type"].value_counts()
    columns = st.columns(len(counts) + 1)
    columns[0].metric("Total violations", len(df))
    for column, (name, count) in zip(columns[1:], counts.items()):
        column.metric(name, int(count))
    st.dataframe(df, hide_index=True)
    st.download_button("Download report (CSV)", df.to_csv(index=False),
                       "safetyeye_report.csv", "text/csv")


def main():
    global VIOLATIONS
    st.set_page_config(page_title="SafetyEye Dashboard", page_icon="👷",
                       layout="wide")
    st.title("SafetyEye - AI Workplace Safety Monitor")
    st.write("Upload a photo or video to check for PPE violations.")
    confidence = st.sidebar.slider("Confidence Threshold", 0.1, 1.0, 0.5)
    required = st.sidebar.multiselect("Required PPE",
                                      ["Hardhat", "Safety Vest", "Mask"],
                                      default=["Hardhat", "Safety Vest"])
    VIOLATIONS = [f"NO-{item}" for item in required]
    file = st.file_uploader("Upload image or video",
                            type=["jpg", "jpeg", "png", "mp4", "avi", "mov"])
    if file and st.button("Start Detection"):
        model = load_model()
        if file.name.lower().endswith((".jpg", ".jpeg", ".png")):
            process_image(model, file.getvalue(), confidence)
        else:
            process_video(model, file.getvalue(), confidence)
    show_log()


main()
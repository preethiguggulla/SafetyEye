# SafetyEye - AI-Powered Workplace Safety Monitor

A computer vision app that checks photos and videos of construction sites for missing PPE (Personal Protective Equipment) using a custom-trained YOLOv8 model.

![SafetyEye detection result](demo.png)

---

## Project Overview

SafetyEye detects workers, PPE and missing-item classes (no hardhat, no mask, no safety vest). Upload a photo or video to the Streamlit dashboard, choose which PPE the site requires, and get annotated results with a violation log.

---

## Tech Stack

| Tool | Purpose |
|---|---|
| Python 3.11.9 | Core programming language |
| YOLOv8 (Ultralytics 8.4.21) | Object detection model |
| OpenCV | Image and video processing |
| PyTorch | Deep learning framework |
| Google Colab (Tesla T4) | GPU training environment |
| Streamlit | Web dashboard |
| SQLite | Violation logging database |
| Pandas | Data processing and analytics |

---

## Dataset

- Source: Roboflow Construction Site Safety Dataset
- Total Images: ~3000 labeled images
- Annotation Format: YOLO format (.txt label files)
- Split: 70% Train / 20% Validation / 10% Test

### Classes (10 Total)

| Class ID | Name | Type |
|---|---|---|
| 0 | Hardhat | Safe PPE |
| 1 | Mask | Safe PPE |
| 2 | NO-Hardhat | Violation |
| 3 | NO-Mask | Violation |
| 4 | NO-Safety Vest | Violation |
| 5 | Person | Detection |
| 6 | Safety Cone | Detection |
| 7 | Safety Vest | Safe PPE |
| 8 | Machinery | Detection |
| 9 | Vehicle | Detection |

---

## Model Performance

### Validation Results
| Metric | Score |
|---|---|
| Precision | 89.1% |
| Recall | 68.8% |
| mAP50 | 78.3% |
| mAP50-95 | 46.7% |

### Test Results (Official)
| Metric | Score |
|---|---|
| Precision | 85.5% |
| Recall | 66.7% |
| mAP50 | 73.3% |
| mAP50-95 | 44.3% |

---

## Project Structure

```
SafetyEye/
├── .streamlit/config.toml
├── models/best.pt
├── reports/
├── src/
│   ├── dashboard.py    # Streamlit app
│   ├── database.py     # SQLite logging
│   ├── detect.py       # earlier standalone detection script (not used by the app)
│   └── train.py        # training script (reference)
├── dataset.yaml
└── requirements.txt
```

---

## Milestones

| Milestone | Description | Status |
|---|---|---|
| 1 | Data Preparation and Environment Setup | Complete |
| 2 | Model Training and PPE Detection | Complete |
| 3 | Real-Time Detection and Alert System | Complete |
| 4 | Dashboard and Reporting System | Complete |

---

## Features

- Photo and video upload
- Selectable required PPE (Hardhat, Safety Vest, Mask)
- Green boxes for detections, red boxes for required items that are missing
- Original and detected images side by side
- 5 second cooldown on repeat alerts within a video
- SQLite violation log with per-type counts
- Download the annotated image and a CSV report
- Adjustable confidence threshold

---

## How to Run

```bash
git clone https://github.com/preethiguggulla/SafetyEye.git
cd SafetyEye
python -m venv .venv
.venv\Scripts\activate        # Windows (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
python -m streamlit run src/dashboard.py
```

---

## Limitations

- Test recall is 66.7%, so some violations can be missed. "No violations detected" does not guarantee that a site is safe.
- Video is checked on every 5th frame.
- The dashboard does not take live webcam or CCTV input.

---

## Reports

- [Milestone1_Report.docx](reports/Milestone1_Report.docx)
- [Milestone2_Report.docx](reports/Milestone2_Report.docx)
- [Milestone3_Report.docx](reports/Milestone3_Report.docx)
- [Milestone4_Report.docx](reports/Milestone4_Report.docx)
- [README.md](reports/README.md)
- [SafetyEye_Overall_Report.docx](reports/SafetyEye_Overall_Report.docx)

---

## Author

Preethi Guggulla
LinkedIn: linkedin.com/in/guggullapreethivarshitha

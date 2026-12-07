# Vitals Module: read the bedside monitor (primary), face rPPG (optional)

Updated 17 Nov 2026. Builds on `claude/patient-robot-plan.md`. Prices are Indian online-store prices seen on 17 Nov 2026 and move often; re-check before buying.

## 1. Decision

Instead of estimating heart rate and breathing from the patient's face, the robot's camera reads the values already shown on the bedside vitals monitor and sends them to the nurse dashboard. Face-based rPPG is kept only as optional future work for beds with no monitor (section 7).

Why: the monitor is already a calibrated device, so the problem becomes reading digits, which is easy to measure. Screens light themselves, so the dim-room problem for vitals mostly goes away (to be verified in your tests). It needs no hardware beyond the camera you already plan to use.

Limits to state in the report:
- Only beds with a monitor can be covered. General wards often have none.
- The robot reports what the monitor shows. A fallen probe appears as dashes or an alarm on the screen; treat that as "no data", never as zero.
- Monitors differ in layout and colour; test on the layouts you can access.
- This is a demonstration, not a medical device.

## 2. Pipeline

1. Navigate to the bed and stop. Keep the camera on the mast so it sees the bed and the monitor.
2. Capture 3-5 frames with autofocus (or focus locked to the distance you tested) and fixed exposure. Avoid screen glare by adjusting stop position and camera angle.
3. Detect the monitor screen with YOLO (nano model), then detect each vital-sign region (HR, SpO2, RR, BP, etc.) with a second YOLO model or fixed layout rules per monitor type.
4. Straighten the screen (perspective warp from the 4 detected corners).
5. Read digits with PaddleOCR, or a small YOLO digit model for seven-segment displays. Compare both on your own images.
6. Validate each value before sending:
   - plausible range for that vital (configurable)
   - jump from the previous reading not physically implausible
   - OCR confidence above a threshold
   - agreement across the 3-5 frames (take the majority/median)
   - timestamp so the dashboard can show "last updated" and flag stale data
7. If any check fails: retake once, then log "unreliable" and notify; never alarm on a single doubtful read.
8. Send JSON (room, bed, timestamp, values, per-value confidence, posture state, image if alert) to the dashboard (Flask or Streamlit with MQTT; free). Buzzer for urgent alerts.

## 3. Requirements

Hardware
| Item | Why | Approx. cost (INR) |
|---|---|---|
| Raspberry Pi 4, 4 GB | Main computer | 4,500-6,000 (skip if owned) |
| Raspberry Pi Camera Module 3 (standard or Wide) | 12 MP, autofocus, exposure control | 2,900-3,300 (Wide about 3,600) |
| Camera mast (0.8-1.2 m) | Human-height view of bed and monitor | 300-800 |
| Test "vitals machine": fingertip oximeter (and/or home BP monitor) | Real display with known values to practise on | 500-1,200 |
| Alternative test source | Play a patient-monitor video or simulator on a tablet or laptop | free |

Software (all free): Raspberry Pi OS 64-bit, Python, Picamera2, OpenCV, Ultralytics YOLOv8/11, PaddleOCR (or Tesseract for comparison), Flask or Streamlit, Mosquitto MQTT, Colab/Kaggle for training.
Not benchmarked yet: whether PaddleOCR runs fast enough on a Pi 4. Measure it. If too slow, send frames to a laptop over Wi-Fi for the demo and say so.

## 4. Budget

- Lean (own the Pi and a usable camera): about 1,000-2,000 (oximeter, mast, cables).
- Recommended (buy Camera Module 3 plus oximeter and mast): about 4,000-5,500.
- No paid datasets, software or GPU. Thermal camera not needed.

## 5. Build order (fits around exams)

1. Day 1: laptop or phone photos of the test display from many angles, distances and light levels (about 200-400 images, include glare and dim cases). Label monitor and value regions. Add public datasets where licences allow.
2. Day 2: train the small YOLO models in Colab; compare OCR options; build the validation checks.
3. Then: port to the Pi, measure time per stage, integrate with stop-at-bed, then the dashboard.
4. Test with the camera on the actual robot at the real stop position, because that is where angle and distance errors show up.

Metrics to report: character-level and whole-value accuracy per vital, per angle, per distance, per light level; retake rate; false-alarm rate with and without the validation checks; end-to-end time per bed. Evaluate on held-out images you did not train on.

## 6. Papers

Monitor/display reading (closest to your plan)
1. Chau et al., "A Hierarchical Computer Vision Pipeline for Physiological Data Extraction from Bedside Monitors", arXiv 2511.23355, 2025. YOLOv11 plus PaddleOCR on ICU monitors, with perspective rectification. https://arxiv.org/abs/2511.23355
2. "An Efficient Interaction Human-AI Synergy System Bridging Visual Awareness and Large Language Model for Intensive Care Units", arXiv 2512.09473, 2025. Edge camera module reads ICU device screens; cites Nitayavardhana et al. (OCR screen reading, over 97% accuracy). https://arxiv.org/abs/2512.09473
3. Shenoy et al., "Utilizing Smartphone-Based Machine Learning in Medical Monitor Data Collection: Seven Segment Digit Recognition", arXiv 1807.04888, 2018. Reports 98.2% reading accuracy. https://arxiv.org/abs/1807.04888
4. "Automated Medical Device Display Reading Using Deep Learning Object Detection", arXiv 2210.01325. EfficientDet seven-segment reading. https://arxiv.org/abs/2210.01325
5. "PACMAN: a framework for pulse oximeter digit detection and reading in a low-resource setting", arXiv 2212.04964. Compares YOLO variants and commercial OCR. https://arxiv.org/abs/2212.04964
6. "Using Semi-Automated Annotation and OCR for Transcription of Patient Monitors Using Smartphone Camera", Int. Conf. on Digital Medicine and Image Processing, 2023 (found via a listing; verify details).
7. "A Non-Intrusive Computer Vision Framework for Real-Time Vital Sign Digitization and Adaptive Drug Infusion in Critical Care Environments", bioRxiv 2025. https://www.biorxiv.org/content/10.1101/2025.10.17.683010

Robot context (from your deck)
8. Kalaivanan et al., arXiv 2509.26106 (patrol robot, in your original deck).
9. Pfyffer et al., 2025, assistance robot for fall detection (in your original deck).
10. Moutsis et al., IEEE IST 2023, YOLOv8 fall detection on embedded devices (in your original deck).

I found items 1-7 through short searches of titles and abstracts. Open each, read method and results, and verify details before citing numbers.

## 7. Optional: face-based rPPG (only for beds without a monitor)
Heart rate from skin-colour change (POS or CHROM, band-pass 0.7-3 Hz), breathing from chest optical flow (0.1-0.5 Hz), each with a signal-quality score. Needs locked exposure, a steady camera and enough light; enhancement cannot create a pulse in true darkness. Key papers: Huang 2022 (robot vitals, PMC9096356), Lee 2022 (robot rPPG, PMC9065061), rPPG-Toolbox (arXiv 2210.00716), Romano 2021 (RGB breathing), Xi 2023 (low-light rPPG, arXiv 2303.09336). Treat as future work.

## 8. Research gap

Observed: monitor-screen OCR exists with fixed or handheld cameras (items 1-5, 7). Robot studies cover falls or vitals on awake people. In a short, abstract-level search I did not find a patrol robot that drives to each bed, reads the bedside monitor with reliability checks, and also tracks sleeping posture and falls.

Your contribution (pick and do properly):
- Autonomous reading from a mobile platform: alignment, angle, glare, retake logic.
- Confidence-gated readings: range, freshness, multi-frame agreement, retake before alert.
- One combined alert per patient from posture and monitor values.

The OCR itself is not new. Say so in the report and claim the integration and the reliability evidence. Check Google Scholar and read the full texts of items 1 and 2 before claiming "no prior work".

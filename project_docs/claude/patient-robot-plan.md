# Door-to-Door Patient Monitoring Robot — Status, Design Review, 2-Day Training Plan, Papers, Novelty

Prepared 17 Nov 2026. Based on the Phase 1 deck (DOC-20260827-WA0013.pptx) and the CAD screenshot (1000282462.jpg), plus a literature search.

## 1. Where the project stands

From the deck: Phase 1 is a design-only deliverable. A Fusion 360 CAD of the chassis exists. There is no fabricated robot, no trained model and no code yet. The schedule had "Aug–Oct 2026: model development", which has slipped. SEE exams are Nov–Dec, then model analysis in Jan 2027.

From the CAD image: a two-deck 4WD chassis with four wheels, motor mounts and a Raspberry Pi on the top deck. I do not see the 360° turret, cameras or ultrasonic mounts in that screenshot, so those are still to be modelled or attached.

Scope has grown since the deck. The deck says Phase 1 = position/presence only, with respiration in Phase 2. You now plan three more features: (1) vitals, (2) sleeping position, (3) night vision without IR. The deck's objectives, architecture slide and literature review need updating (see section 7).

## 2. Design review (honest)

What is good
- Clear problem, honest Phase 1 / Phase 2 split, and three real papers behind the core idea (patrol robot + YOLOv8 fall detection on a Pi 4).
- Stop-and-scan patrol (not continuous video) is the right call. It saves compute, protects privacy and makes vitals possible, because rPPG needs a steady camera.

Issues to fix before you build
1. Doorway distance vs vitals. rPPG and breathing-motion estimation need the face/chest large enough in frame and the camera steady. A check from the doorway may be too far. Plan an approach step (drive to about 1.5 m from the bed) or use a higher-resolution camera and crop. Test distance vs error yourself; I did not find a doorway-distance figure in the papers.
2. Camera height. A small 4WD chassis views the world from low down. Omobot (arXiv 2408.05315) shows that a low robot-height viewpoint hurts YOLOv8-pose fall detection and fixes it with a homography to a human-height view. Put the turret on a mast (about 0.8–1.2 m) so it sees the bed surface and face.
3. "No IR" vs your own deck. The deck lists a thermal camera as the night camera. Thermal (LWIR) is not an IR illuminator. Decide: (a) keep thermal as a fallback and add RGB low-light enhancement, or (b) drop thermal entirely. Option (a) is safer, and thermal also gives skin temperature and a breathing signal. Huang et al. 2022 did exactly this on a Spot robot.
4. Physics limit of night vision. rPPG measures tiny colour changes from reflected light. Enhancement can amplify what the sensor captured but cannot create signal in true darkness. Xi et al. (2023) found face detection fails and the pulse signal weakens in low light. Realistic target: dim ward night-light levels, not pitch black. Measure lux with a phone app and report accuracy per lux level. If it is truly dark, fall back to posture (enhanced RGB) plus thermal breathing, and say vitals are unavailable.
5. One Pi 4 doing everything. YOLOv8 + face mesh + enhancement + rPPG at once is tight. Run them sequentially during the stop, and keep a fallback of streaming frames over Wi-Fi to a laptop for the demo. Benchmark each stage.
6. Camera settings matter for rPPG: lock exposure, gain and white balance (auto-exposure flicker destroys the pulse signal), 30 fps, and avoid heavy compression. Mount rigidly and stop the robot completely during the 20–30 s capture.
7. Alerts should not fire on bad signals. Add a signal-quality gate (see novelty N1).
8. Privacy and consent: store only alert frames, anonymise, get ethics sign-off from your guide before any real patient or volunteer data.

## 3. Proposed architecture (stop-and-scan)

1. Navigate to room (ultrasonic corridor following), stop, lock turret toward the bed.
2. Capture (a) a short burst of frames for posture and fall, (b) 20–30 s of steady face/chest video.
3. Low-light front end: long-ish exposure while stationary, average several frames to cut noise, gamma/CLAHE, then Zero-DCE++.
4. YOLOv8n classifies: supine, left, right, prone, fallen/on-floor, empty-bed.
5. Vitals: face detect, ROI (forehead + cheeks), POS/CHROM or pretrained TS-CAN/EfficientPhys gives HR; optical flow on chest/blanket gives RR; each with a signal-quality index.
6. Rule engine (thresholds configurable; confirm with your guide or a clinician):
   - empty bed at night: ABSENT alert
   - on-floor/fallen: URGENT alert
   - prone plus no detectable breathing (good signal quality): URGENT
   - HR or RR outside range with good signal quality: WARNING
   - low signal quality: log "unreliable", re-measure once, never alert on that alone
7. Buzzer plus dashboard push (image, room ID, timestamp, HR/RR with confidence); log every check.

## 4. 2-day plan for the "model training" part

Be clear about what is actually trained: only the YOLOv8 posture/fall model needs real training. Low-light enhancement and rPPG/respiration use pretrained models or signal processing and need validation, not training. Say this in the report; it is a legitimate design choice.

### Day 1: posture/fall model
Morning
- Download 3–4 Roboflow sleep-posture sets (links in section 6), merge, unify labels to the six classes. Request the SLP dataset in parallel but do not depend on it (it may take time).
- Shoot your own images, 150–300 per class, in a bed or mattress setup: day, dim, and dark; with and without blanket; on-floor and empty-bed. This is your most important test set because public sets do not match your camera or room.
- Someone records the vitals validation clips at the same time (below).
Afternoon
- Colab/Kaggle GPU, ultralytics YOLOv8n, imgsz 640, about 50–100 epochs. Add brightness/gamma darkening and noise augmentation, and train on a mix of normal, darkened and enhanced frames.
- Evaluate per-class precision/recall and the confusion matrix on your own held-out dark images, with and without enhancement.
Evening
- Export to ONNX or NCNN, run on the Pi 4, record FPS and latency.

### Day 2: vitals, enhancement, integration
Morning
- Install rPPG-Toolbox; run pretrained models or the unsupervised POS baseline on UBFC-rPPG as a sanity check, then on your own clips with a fingertip pulse oximeter as ground truth (4 team members, a few minutes each, at 3 light levels).
- Implement the signal-quality index (spectral peak SNR) and the optical-flow respiration estimator.
- Test Zero-DCE++ pretrained; optionally fine-tune on your own dark frames (zero-reference, no labels; the authors report about 20 minutes of training).
Afternoon
- Glue script: capture, enhance, YOLO, vitals, rules, alert JSON. Laptop first, then Pi.
Evening
- Produce the numbers for the report: posture accuracy (day vs dark vs dark+enhanced), HR error vs lux with and without enhancement, Pi FPS/latency.

Stretch (after SEE exams): fine-tune an rPPG network on your own dark-room data. With only a few minutes per person it will overfit, so treat it as future work.

## 5. How to implement the three features

### (1) Vitals
- HR: MediaPipe face mesh, ROI on forehead and cheeks, average RGB per frame, POS (or CHROM), band-pass 0.7–3 Hz, Welch/FFT peak equals bpm. Alternative: pretrained TS-CAN or EfficientPhys from rPPG-Toolbox.
- RR: Lucas-Kanade or Farneback optical flow on the chest/blanket ROI, band-pass 0.1–0.5 Hz, peak equals breaths/min. Romano et al. (2021) and Maxwell et al. (2023) show this works with plain RGB.
- Quality index: ratio of spectral peak power to total in-band power; below threshold means "unreliable".
- Skip SpO2: it needs calibration and is hard to defend.
- Optional: skin temperature from the thermal camera, as in Huang et al. 2022.

### (2) Sleeping position
- Detection model as in section 4. Alternative if the data is poor: YOLOv8n-pose keypoints plus a small classifier. Tam et al. (2022) found landmark features raised F1 from 87.4% to 92.2% for under-blanket depth images.
- Add a turn-over reminder: the robot revisits every round, so log posture per bed and flag a long time in one posture (pressure ulcers; Liu et al. note posture affects ulcers and apnea).
- Blankets are the main failure mode; include blanket images in your own data.

### (3) Night vision without IR
- While stopped: raise exposure, average N frames (cuts noise, uses the fact that the robot is stationary), gamma/CLAHE, then Zero-DCE++ (about 10K parameters, built for resource-limited devices).
- Train the detector on darkened and enhanced images, so it matches what it sees at night.
- Compare on a table: raw vs CLAHE vs Zero-DCE++ vs stack+Zero-DCE++, for posture accuracy and HR error at each lux level.
- Reported alternatives for edge: Reis 2025 (about 1.3M params, about 6 FPS on Jetson Nano), UltraFast-LieNET (arXiv 2512.02965, 180 parameters).

## 6. Papers and links

### Closest to your project (robot + vitals / falls)
1. Huang et al., "Mobile Robotic Platform for Contactless Vital Sign Monitoring", Cyborg and Bionic Systems, 2022. Spot robot with IR + RGB cameras; HR, RR, skin temperature. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9096356/ (DOI 10.34133/2022/9780497)
2. Lee et al., "Real-time realizable mobile imaging photoplethysmography", Scientific Reports, 2022. rPPG on an autonomous robot, 275 ms for an 8 s window. https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9065061/
3. Pfyffer, Amrein, Bürkle, "Development of an assistance robot for fall detection and reporting in healthcare", Stud Health Technol Inform, 2025 (in your deck). https://ebooks.iospress.nl/volumearticle/72809 (DOI 10.3233/SHTI250211)
4. Moutsis et al., "Fall Detection Paradigm for Embedded Devices Based on YOLOv8", IEEE IST 2023 (in your deck). Code: https://github.com/smoutsis/real_time_fall_detection
5. Kalaivanan et al., arXiv:2509.26106 (in your deck). https://arxiv.org/abs/2509.26106
6. Ahamad et al., "Omobot: a low-cost mobile robot for autonomous search and fall detection", 2024. https://arxiv.org/abs/2408.05315
7. Khekan et al., "Fast and High-Precision Human Fall Detection Using Improved YOLOv8 Model", IEEE Access 2024. DOI 10.1109/ACCESS.2024.3470319

### rPPG / vitals
8. Cheng et al., "Deep Learning Methods for Remote Heart Rate Measurement: A Review", Sensors 2021. https://pmc.ncbi.nlm.nih.gov/articles/PMC8473186
9. Chen et al., "Deep learning and remote photoplethysmography powered advancements in contactless physiological measurement", Front. Bioeng. Biotechnol. 2024. https://www.frontiersin.org/articles/10.3389/fbioe.2024.1420100/full
10. Liu et al., "rPPG-Toolbox: Deep Remote PPG Toolbox", NeurIPS 2023 Datasets and Benchmarks. Paper https://arxiv.org/abs/2210.00716 ; code https://github.com/ubicomplab/rPPG-Toolbox (UBFC-rPPG, PURE, SCAMPS, MMPD etc.)
11. Zou et al., "RhythmMamba: Fast, Lightweight, and Accurate Remote Physiological Measurement", AAAI 2025. https://arxiv.org/abs/2404.06483
12. Luo, Xie, Yu, "PhysMamba: Efficient Remote Physiological Measurement with SlowFast Temporal Difference Mamba", 2024. https://arxiv.org/abs/2409.12031
13. Hasan et al., "RhythmEdge: Enabling Contactless Heart Rate Estimation on the Edge" (Jetson Nano, Coral, Raspberry Pi), 2022. https://arxiv.org/abs/2208.06572
14. "Design, Implementation and Evaluation of a Real-Time rPPG Acquisition System", 2025. https://arxiv.org/abs/2508.18787
15. Ahsanunnisa et al., "Real-time camera-based heart rate estimation system using deep learning on edge device" (Raspberry Pi AI Kit, Hailo-8), ISBI 2026. https://informatika.stei.itb.ac.id/~rinaldi.munir/Penelitian/Makalah-ISBI-2026.pdf

### Low light for rPPG and robots
16. Xi et al., "Image Enhancement for Remote Photoplethysmography in a Low-Light Environment", 2020/2023. https://arxiv.org/abs/2303.09336
17. Chen et al., "Deep Learning-Based Image Enhancement for Robust rPPG in Various Illumination Scenarios", CVPR Workshops 2023. https://mlanthology.org/cvprw/2023/chen2023cvprw-deep
18. Chen et al., "An image enhancement based method for improving rPPG extraction under low-light illumination", Biomed. Signal Process. Control 2024. DOI 10.1016/j.bspc.2024.106963
19. Guo et al., "Zero-Reference Deep Curve Estimation (Zero-DCE)", CVPR 2020. https://arxiv.org/abs/2001.06826
20. Li, Guo, Loy, "Learning to Enhance Low-Light Image via Zero-Reference Deep Curve Estimation" (Zero-DCE++), TPAMI. https://arxiv.org/abs/2103.00860 ; code https://github.com/Li-Chongyi/Zero-DCE_extension
21. Reis, "Low-Light Image Enhancement Using Deep Learning: A Lightweight Network...", Applied Sciences 2025. https://www.mdpi.com/2076-3417/15/11/6330
22. Chen et al., "A Lightweight Real-Time Low-Light Enhancement Network for Embedded Automotive Vision Systems" (UltraFast-LieNET), 2025. https://arxiv.org/abs/2512.02965

### Sleeping position
23. Liu, Yin, Ostadabbas, "In-Bed Pose Estimation: Deep Learning With Shallow Dataset", IEEE J-THMT 2019. https://pmc.ncbi.nlm.nih.gov/articles/PMC6360998
24. Liu et al., "Simultaneously-collected Multimodal Lying Pose (SLP) dataset" (109 participants; RGB, long-wave IR, depth, pressure). Paper https://arxiv.org/abs/2008.08735 ; data https://ostadabbas.sites.northeastern.edu/slp-dataset-for-multimodal-in-bed-pose-estimation-3 (non-commercial research use)
25. Tam et al., "Depth-Camera-Based Under-Blanket Sleep Posture Classification Using Anatomical Landmark-Guided Deep Learning Model", IJERPH 2022. https://pmc.ncbi.nlm.nih.gov/articles/PMC9603239
26. Nimkoompai & Sirikongtham, "A New Hybrid Algorithm for Vision Based Sleep Posture Analysis" (MediaPipe + CNN-LSTM; reports 96.4% daylight and 92.8% low-light on 280 videos, 20 participants), IJACSA 2025. https://thesai.org/Downloads/Volume16No10/Paper_13-A_New_Hybrid_Algorithm_for_Vision_Based_Sleep_Posture_Analysis.pdf
27. Roboflow Universe sets (check each licence and label quality before use):
   - https://universe.roboflow.com/sleep-posture-tracking/sleep-posture-jsqis (3,539 images)
   - https://universe.roboflow.com/spritle/agent_learning (4.1k images, CC BY 4.0)
   - https://universe.roboflow.com/capybarawombat/sleep-posture-detection (lateral/prone/supine, CC BY 4.0)
   - https://universe.roboflow.com/ai-project-p1nr9/position-assessment

### Respiration from video
28. Romano et al., "Non-Contact Respiratory Monitoring Using an RGB Camera for Real-World Applications", Sensors 2021. https://mdpi.com/1424-8220/21/15/5126
29. Maxwell et al., "Non-Contact Breathing Rate Detection Using Optical Flow", 2023. https://arxiv.org/abs/2311.08426

### Signal quality, confidence, viewpoint (for novelty)
30. "Quality-Aware Framework for Video-Derived Respiratory Signals", 2025. https://arxiv.org/abs/2512.14093
31. "Motion-based confidence score to support the practical application of rPPG", J. Med. Syst. 2026. https://research-portal.uws.ac.uk/en/publications/motion-based-confidence-score-to-support-the-practical-applicatio/
32. "Uncertainty Quantification for Deep Learning-Based Remote Photoplethysmography", IEEE TIM 2023. DOI 10.1109/TIM.2023.3317379
33. Nagar et al., "R2I-rPPG: A Robust Region of Interest Selection Method for rPPG" (3D landmarks + head yaw; emergency-ward videos). https://arxiv.org/abs/2410.15851
34. Wong et al., "Optimising rPPG Signal Extraction by Exploiting Facial Surface Orientation", CVPR Workshops 2022. https://mlanthology.org/cvprw/2022/wong2022cvprw-optimising
35. "Effect of side-view camera angle on rPPG heart rate", CinC 2026 preprint (side views degrade accuracy; EfficientPhys degraded least). https://cinc.org/2026/Program/accepted/347_Preprint.pdf

### Sleep/night rPPG (these use near-IR, useful as contrast)
36. Vogels et al., "Fully-Automatic Camera-Based Pulse-Oximetry During Sleep", CVPR Workshops 2018. https://openaccess.thecvf.com/content_cvpr_2018_workshops/papers/w27/Vogels_Fully-Automatic_Camera-Based_Pulse-Oximetry_CVPR_2018_paper.pdf
37. Carter et al., "SleepVST: Sleep Staging from Near-Infrared Video Signals", CVPR 2024. https://openaccess.thecvf.com/content/CVPR2024/papers/Carter_SleepVST_Sleep_Staging_from_Near-Infrared_Video_Signals_using_Pre-Trained_Transformers_CVPR_2024_paper.pdf

## 7. Novelty ideas (ranked by value for effort)

What I did not find in about 20 searches: a low-cost patrol robot that combines sleeping-posture recognition, rPPG/respiration vitals and no-IR low-light enhancement. Huang 2022 and Lee 2022 do vitals on robots but on awake people; Pfyffer 2025 does falls without vitals; the sleep rPPG work uses near-IR. This is a search of abstracts, not a full survey. Check Google Scholar and read the full texts before claiming novelty in your report.

N1. Quality-gated alerts (high feasibility). Fuse posture, HR, RR and a signal-quality index so the robot only raises a vitals alarm when the signal is trustworthy, and otherwise re-measures. Directly attacks false alarms (your Mar 2027 optimisation milestone). Report: false alarms with and without the gate. Build on items 30–32.

N2. Posture-aware measurement policy (high feasibility). Use the detected sleeping posture to decide how to measure: supine means face rPPG; side-lying means pick the visible cheek (yaw-aware ROI, items 33–35); prone or face hidden means respiration from the back/blanket only, and request a re-approach angle. Items 33–35 show viewpoint and surface angle change rPPG quality, but I did not see a posture-driven policy for sleeping patients.

N3. Temporally consistent low-light enhancement for rPPG (medium, most "research-like"). Per-frame enhancement can introduce flicker that masks a pulse signal of a fraction of a percent. Because the robot is stationary, estimate one fixed enhancement curve per clip (or stack frames) and apply it to every frame, then compare HR error vs lux against per-frame Zero-DCE++. I did not see this addressed in the abstracts of items 16–18; verify in the full texts. This gives a clean ablation table.

N4. Patrol-based longitudinal monitoring (medium). The robot revisits each bed every round, so log posture dwell time (turn-over reminders) and HR/RR trends per bed. This uses the unique advantage of a patrol robot over a fixed camera.

N5. Multi-signal RR fusion (stretch). Fuse optical-flow RR and rPPG-derived RR weighted by quality (a simplified version of item 30).

Recommendation: do N1 + N3 (or N2). Together they make a coherent claim: "reliable vitals and posture at night on a low-cost patrol robot without IR illumination."

## 8. Deck updates needed
- Objectives: add vitals (HR, RR), sleeping-position classification and low-light operation; move respiration from Phase 2 to Phase 1.
- Literature review: add at least items 1, 2, 10, 16, 19/20, 23/24 so every feature has a reference.
- Architecture: add the quality gate and the low-light front end; add a mast-mounted camera.
- Results slide: replace "no trained model" with the Day-1/Day-2 numbers.

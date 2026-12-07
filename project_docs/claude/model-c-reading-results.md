# Model C (reading the numbers): off-the-shelf OCR, 19 Nov 2026

Ajay asked what Model C is, then said yes to trying off-the-shelf OCR on the vital crops before training anything. Result: EasyOCR works well enough to use now; no training needed yet.

## What was built (on his laptop, `D:\major project\vitals_monitor_reading\04_pipeline_A_plus_B\`)
- `vital_reader.py`: VitalReader("easyocr"). Crop enlarged to 64 px high + 25% replicated border, EasyOCR with allowlist `0123456789/.`; if EasyOCR's text finder sees nothing (tall thin digits), the whole crop is read as one line (`recognize`). Then `parse()`:
  - HR 20-250, SpO2 50-100, RESP 3-60, whole numbers only (a "." means another field such as temperature, so reject), max 3 digits.
  - BP: systolic 50-250, diastolic 20-150, sys > dia, 2-3 digits each; handles "/" read as 1/l/|/7, a missed slash (15458 -> 154/58), "951/58"; anything ambiguous is rejected.
  - Rejected = value None, shown "?"; never guessed.
  - Optional min_conf (EasyOCR confidence) exists but is OFF by default (tests: a 0.5 cut-off removed correct reads and almost no wrong ones).
- `pipeline_ab.py` (backup of the previous version: `pipeline_ab_before_reading_backup.py`): reads each best box after Model B; prints "values: HR 78, SPO2 98, BP 95/58, RESP ?"; values panel top-left of each annotated image; results.json gets `value`, `raw` per vital; summary "Numbers read: X of Y located vitals". Webcam/video/snapshot: Voter also votes the value (most common reading, must be >= 2 reads and more than half; a tie gives "?"). Stale region_crops from earlier runs are now deleted. Flags `--noread`, `--minconf`.
- `install_reader.bat`: pip install easyocr==1.7.2 --no-deps + scipy scikit-image python-bidi PyYAML Shapely pyclipper ninja (avoids opencv-python-headless, which would break cv2.imshow in the demo). `demo_pipeline.bat` calls it automatically when `import easyocr` fails. First reading run downloads the EasyOCR model (about 100 MB, needs internet). EasyOCR uses the GPU when torch sees CUDA.
- `03_model_C_digit_reading_PLANNED\README_MODEL_C.txt` notes the seven-segment datasets are NOT used (most bedside monitors use normal fonts).
- NOT tested on Windows: install_reader.bat, EasyOCR on his GPU, webcam/snapshot reading. Tested in the cloud: delivered files on a mock copy of his folder tree (finds A v2 + B v2, reads values).

## Tests (cloud CPU)
Demo set (tuning set): 37 crops from the 12 demo frames (A v2 + B v2 run), labelled by eye (35 readable, 2 should be rejected: case_02 BP cut to "/83", case_03 "BP" box on 100/90 scale marks).

| engine (preparation) | correct | wrong | rejected | ms/crop |
|---|---|---|---|---|
| EasyOCR raw | 27/37 | 2 | 8 | 31 |
| EasyOCR enlarged | 31/37 | 2 | 4 | 71 |
| EasyOCR enlarged + fixes (whole-crop fallback, slash rule) | 34/37 | 2 | 1 | 69 |
| RapidOCR enlarged | 25/37 | 1 | 11 | 180 |
| Tesseract enlarged | 16/37 | 0 | 21 | 92 |
| EasyOCR + RapidOCR must agree | 22/37 | 0 | 15 | 251 |
- Reading at 3 sizes and voting did not help (EasyOCR repeats the same mistake at every size).

Held-out set (labelled before scoring): 128 pipeline crops from Model B's 41 distinct test photos (one copy per source; 11 mirrored Roboflow copies flipped back first); 8 unclear crops excluded -> 120 (116 readable, 4 should be rejected). Labels in the cloud at /home/claude/imp/ocr/held_truth.py.

| engine | correct | wrong | rejected |
|---|---|---|---|
| EasyOCR (fixed) | 114/120 (95.0%) | 2 | 4 |
| RapidOCR | 89/120 | 0 | 31 |
| Tesseract | 94/120 | 4 | 22 |
| EasyOCR + RapidOCR veto | 114/120 | 2 | 4 |
- EasyOCR per class: HR 37/37, SpO2 34/36, RESP 21/22, BP 22/25. Both wrong reads came from crops with no real reading ("1.0" read as RESP 10; BP crop cut after "104/" read as 70/47). The decimal-point rule added afterwards fixes the first: 115/120 (95.8%), 1 wrong, but that re-score is no longer independent.

End to end on the 12 demo frames (38 vitals shown on the monitors): right number 30 (79%), WRONG 4, located but rejected 2, not located 2; no values invented for vitals not shown.
- Wrong: case_01 HR reported 78 (Model B chose the small pulse-rate field; main HR 77), case_06 RESP 13 (shown 23), case_07 HR 73 (75, digit changing during exposure), case_07 BP 117/62 (117/52). Reading the raw crop vs the saved JPEG crop changes some reads on these tiny CCTV crops (10-90 px).
- Confidence cut-off 0.5 on this run: 28/38 right, still 4 wrong (all wrong reads had confidence >= 0.5).

## Interpretation and next steps
- On clear photos the reader is good (95-96%); on tiny CCTV crops it is weaker and makes believable mistakes (about 1 in 10 shown vitals wrong). Robot-camera crops should be larger; untested.
- Safety: rely on multi-frame voting (built in) and make alert rules require the same abnormal value over several reads before alerting.
- Next: alert rules + nurse dashboard; test on own robot-camera / lab-monitor frames; if reading fails there, label digits on own crops and train a digit detector.

Model A + Model B together. Double-click demo_pipeline.bat: 1 = images (uses demo_images), 2 = webcam, 3 = video.
It finds the weights in the sibling folders automatically (Model B v2 if present, else v1). Output: pipeline_results\ (annotated images, region_crops for the future digit reader, results.json).


UPDATE 18 Nov 2026 (pipeline_ab.py, second version; the first is kept as pipeline_ab_first_version_backup.py)
- If Model A finds no screen, it retries at a larger size and lower threshold. Result "RETRY" is less reliable; if B finds more on the whole frame, that is used instead.
- Webcam / video / snapshot modes reuse the last known screen box when a frame misses and take the median box over the last frames (a vital must appear in 40% of them).
- Option 4 in demo_pipeline.bat = robot snapshot: 15 frames, one voted result in pipeline_results\snapshot\ (UNTESTED with a real camera).

UPDATE 18 Nov 2026 (night): pipeline_ab.py now prefers Model A v2 (01_model_A_screen_detector\v2_retrain\model_a2\runs\screen_v2\weights\best.pt) when it exists, and runs Model B on BOTH the screen crop and the whole frame, keeping the more convincing result (use --fast to skip the extra pass, e.g. on a Raspberry Pi). Demo photos: all four vitals located in 4/12 (was 2/12).

UPDATE 19 Nov 2026: the pipeline now READS THE NUMBERS (Model C, vital_reader.py, using EasyOCR).
- demo_pipeline.bat installs EasyOCR once by itself (install_reader.bat; needs internet; the model download is about 100 MB).
- Each result shows "HR 78, SPO2 98, BP 95/58, RESP ?" and a values panel on the image; "?" = located but rejected as unreadable or not believable.
- results.json now holds "value" and "raw" (what OCR saw) for every vital. --noread turns reading off; --minconf 0.6 rejects low-confidence reads.
- Tested: 115 of 120 held-out crops read right (1 wrong); 12 demo frames end to end: 30 of 38 vitals shown came out right, 4 wrong, 4 missing.
- Backups: pipeline_ab_before_reading_backup.py (locates only), pipeline_ab_first_version_backup.py (first version).

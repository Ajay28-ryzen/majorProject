Model A v2 retrain kit (18 Nov 2026)
run_model_a2.bat builds a new dataset (ICU Monitors + Cloudphysician frames + zoomed-out copies, 3 hospitals held out), trains YOLOv8n at 960, then compares v1 and v2 on data neither has seen.
Outputs go to model_a2\ (dataset + runs\screen_v2\weights\best.pt). v1 files are not touched.
Takes about 30-60 min on the RTX 3050. Copy the comparison table at the end and send it to Claude.

RESULT AND CORRECTION (18 Nov 2026, night):
- The first run of build_model_a2.py on Windows silently skipped ALL Cloudphysician frames (label paths broke on Windows). So the trained model in model_a2\ = ICU Monitors data (942) + 456 zoomed-out copies, YOLOv8n at 960. It never saw any Cloudphysician hospital.
- Measured on 486 frames from 5 hospitals that neither v1 nor v2 ever saw: top box correct 85.2% (v1) -> 88.5% (v2); wrong box 7.4% -> 4.1%. Three hospitals (266 frames): 92.1% -> 96.2%. Screens 10-14% of the frame: 75.9% -> 83.5%. Medica Siliguri still poor (47% -> 54%).
- build_model_a2.py is now fixed (works with Windows paths and stops with an error if no Cloudphysician frames are added). A full retrain WITH the hospital frames has NOT been run yet.
- pipeline_ab.py uses this model (model_a2\runs\screen_v2\weights\best.pt) when present.

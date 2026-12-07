Model B v2 (default). Dataset zip: model_b2_dataset.zip (unzipped: model_b2\), built from the v1 dataset by build_model_b2.py (+ degrade.py).
Train: run_model_b2.bat.  Weights: model_b2\runs\vitals_v2\weights\best.pt
resume_model_b2.bat continues an interrupted run ONLY if its checkpoint still points to the right folders (the run was finished before the folders were reorganised, so it is not needed now).

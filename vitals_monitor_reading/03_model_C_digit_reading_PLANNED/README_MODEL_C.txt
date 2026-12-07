Model C: digit reading

UPDATE 19 Nov 2026: the first version of Model C uses off-the-shelf OCR (EasyOCR), no training.
Its code is in 04_pipeline_A_plus_B\vital_reader.py and runs inside pipeline_ab.py.
The seven-segment datasets here are NOT used: most bedside monitors use normal fonts, not seven-segment digits.
They are kept in case a trained digit detector is needed later.

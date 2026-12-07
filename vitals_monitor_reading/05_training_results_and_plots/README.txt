TRAINING RESULTS, CONFUSION MATRICES AND PLOTS (made 20 Nov 2026)

What is in this folder
  hyperparameters.csv                     every training setting of Model A v1, A v2, B v1, B v2 (open in Excel)
  test_scores_and_confusion_counts.csv    per test set and class: mAP50, mAP50-95, AP50, and the confusion counts
                                          (correct, missed, taken for another class, false boxes), precision, recall
  test_sets\<model>_<test set>\           plots on HELD-OUT data (never used in training):
      confusion_matrix_conf0.25.png             counts, drawn at confidence 0.25 (the threshold the pipeline uses)
      confusion_matrix_normalized_conf0.25.png  same, each column divided by its total
      BoxPR_curve.png                            precision-recall curve per class (area under it = AP)
      BoxF1_curve.png, BoxP_curve.png, BoxR_curve.png   F1 / precision / recall against the confidence threshold
      val_batch0_labels.jpg / val_batch0_pred.jpg       example test images: true boxes / predicted boxes
  training_runs\<model>\                  plots Ultralytics saved during training, on the VALIDATION set:
      results.png (loss and accuracy per epoch), PR/F1 curves, labels.jpg (label statistics),
      confusion_matrix_validation_conf0.001.png  <- see the warning below

Test sets
  A_v1/A_v2_unseen_hospitals   486 Cloudphysician frames from 5 hospitals neither Model A ever saw
  A_v1/A_v2_unseen_monitors    54 frames of 2 ICU Monitors monitors held out from training
  B_v1/B_v2_test_photos        98 held-out photos (split by source photo, so no copies of training photos)
  B_v1/B_v2_test_A_crops       45 Model-A screen crops of those photos (what Model B sees in the pipeline)
  B_v2_test_degraded           the 98 test photos with CCTV-style blur, darkness, noise and JPEG damage

How to read a confusion matrix (columns = true class, rows = predicted class)
  diagonal              correct detections (right class, box overlaps the true box by IoU >= 0.5)
  bottom row            real objects the model missed (false negatives)
  right-hand column     boxes where nothing was labelled (false positives / false alarms)
  other cells           one class mistaken for another

WARNING about the training-run confusion matrices
  Ultralytics 8.4.215 draws its confusion matrix at the validation threshold 0.001, so it counts almost every
  weak guess as a false alarm (for example 395 "HR" false boxes on 101 validation photos for Model B v2).
  Use the conf0.25 matrices in test_sets\ for reports; those match how the robot actually uses the models.

mAP numbers come from the standard validation (all thresholds); the confusion counts and precision/recall in the
csv are at confidence 0.25. Scores were computed on a CPU and agree with the laptop GPU results within 0.01.

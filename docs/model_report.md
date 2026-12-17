# Model report

## 1. Dataset

| Item | Value |
|---|---|
| Intended dataset | PlantVillage (54,305 images, 38 classes, 14 crops) |
| Classes in this project | 14 (see `ml/outputs/class_names.json`) |
| Crops covered | Apple, Corn, Grape, Pepper, Potato, Tomato |
| Healthy classes | Apple, Grape, Pepper, Potato, Tomato (5) |
| Split | 70% train / 15% validation / 15% test, stratified per class, seed 42 |
| Input size | 224 x 224 RGB |

The real PlantVillage download needs TensorFlow Datasets plus a large
download. In this development environment the download was not performed, so
`ml/data/prepare_dataset.py` generated a **synthetic PlantVillage-style sample
dataset** (120 images per class) and the split script produced
1,176 train / 252 validation / 252 test images. The pipeline is identical for
the real dataset: drop PlantVillage class folders into `ml/data/raw/` and run
the same script with `--source path`.

## 2. Preprocessing and augmentation

- Images resized to 224x224, MobileNetV2 `preprocess_input` (scale to [-1, 1]).
- Training augmentation: horizontal flip, rotation (±10%), zoom (±10%),
  brightness and contrast (±10%).
- Stratified split with a fixed seed for reproducibility.

## 3. Architecture

```
Input 224x224x3
  -> augmentation (training only)
  -> MobileNetV2 (ImageNet weights, include_top=False)
  -> GlobalAveragePooling2D
  -> Dropout(0.3)
  -> Dense(256, ReLU)
  -> Dropout(0.4)
  -> Dense(14, softmax)
```

Two-phase transfer learning:

1. **Phase 1** - backbone frozen; Adam(1e-3); 8 epochs in quick mode
   (15 in a full run).
2. **Phase 2** - top layers unfrozen (8 in quick mode, 40 in a full run),
   BatchNorm kept frozen; Adam(1e-4) for 4 epochs (10 in a full run).

Callbacks: `ModelCheckpoint` (best val accuracy across both phases),
`EarlyStopping` (patience 4, restore best), `ReduceLROnPlateau` (factor 0.5,
patience 2). Balanced class weights from the training split.

## 4. Results (real numbers, quick mode, synthetic sample data)

Reproduced from `ml/outputs/training_summary.json`:

| Metric | Value |
|---|---|
| Test accuracy | **16.3%** (0.1627) |
| Macro F1 | **13.6%** (0.1356) |
| Best validation accuracy | 26.6% |
| Test set | 252 images, 14 classes (chance ≈ 7.1%) |

Per-class highlights from `ml/outputs/classification_report.txt`:

| Class | Precision | Recall | F1 |
|---|---|---|---|
| Corn common rust | 0.31 | 0.56 | 0.40 |
| Grape black rot | 0.18 | 0.61 | 0.28 |
| Grape healthy | 0.38 | 0.17 | 0.23 |
| Potato late blight | 0.00 | 0.00 | 0.00 |
| Tomato early blight | 0.00 | 0.00 | 0.00 |

Artifacts: `training_curves.png`, `confusion_matrix.png`,
`classification_report.txt`, `training_summary.json` in `ml/outputs/`.

### Honest interpretation

- The 95% target was **not reached**. It is only meaningful on real
  PlantVillage images with a full training run (and likely GPU).
- The synthetic fixture is intentionally noisy (random background, leaf
  rotation, overlapping lesion patterns) and is hard to separate: a random
  forest on 32x32 pixels reached only 17%. The network therefore learned weak
  but non-zero structure (26.6% best validation, above 7.1% chance).
- These numbers verify the **pipeline** (data -> training -> evaluation ->
  export -> API), not the agronomic quality of the model.
- On real PlantVillage data, MobileNetV2 transfer learning typically reaches
  high 90s accuracy; that claim must be re-measured, not assumed, after a full
  run. No real-dataset metrics are fabricated here.

## 5. Confidence threshold

The API returns `uncertain: true` and "please upload a clearer image" when the
top probability is below **0.60** (configurable with `CONFIDENCE_THRESHOLD`).
Given the quick-mode model, most predictions on synthetic images are
correctly flagged uncertain - the safety behaviour works as designed.

## 6. Explainability

Grad-CAM (implemented in `backend/app/services/gradcam.py` and
`ml/gradcam.py`) hooks the backbone's last convolution (`Conv_1`). Keras 3
cannot connect a nested backbone's conv output to the outer model inputs, so
gradients are taken inside the backbone and the classification head is applied
manually. The affected-area ratio (fraction of heatmap ≥ 0.5) feeds the
severity estimate.

## 7. Limitations

- **Lab vs field gap**: PlantVillage images are studio-like single leaves on
  plain backgrounds; field photos include soil, shadows, insects, multiple
  leaves and occlusion.
- Only 14 classes; the model has no "unknown plant" class. A confidence
  threshold mitigates but does not eliminate this.
- Synthetic fixture data is not representative.
- Grad-CAM is a coarse 7x7 map (from the last conv layer) and is an
  explanation aid, not proof of causality.
- Single-image, single-plant diagnosis; no temporal tracking of disease
  progression.
- Class imbalance in real data would need re-tuned class weights.

## 8. Future work

1. Full PlantVillage training on GPU and honest evaluation (target ≥ 95%).
2. Field-image fine-tuning with a held-out field test set.
3. EfficientNetB0 comparison under the same protocol.
4. TFLite export for offline Android use.
5. Object detection to locate the leaf before classification.
6. Weather-based disease-risk alerts (temperature/leaf-wetness models).
7. Native-speaker review of Tamil and Hindi content.

# Final-year project report outline

Expand each heading into 1-3 pages. Metrics in the Results section must come
from your final full training run - the current quick-mode numbers are in
`docs/model_report.md`.

## Abstract

Smart Agriculture: Crop Disease Prediction and Recommendation System is a
web application that diagnoses crop leaf diseases from a photo using
MobileNetV2 transfer learning, explains the prediction with Grad-CAM, and
recommends preventive and corrective measures. The system consists of a
TensorFlow/Keras model, a FastAPI backend with a SQLite knowledge and history
store, and a React frontend available in English, Tamil and Hindi. On the
project's quick-verification run (synthetic sample data) the model reached
16.3% test accuracy; the pipeline is designed for full PlantVillage training
where at least 95% is the target. Emphasise that the value of the project is
the end-to-end decision-support workflow, not a single accuracy number.

## 1. Introduction

- Agriculture employs a large share of the population in India and worldwide.
- Late or wrong disease identification causes yield and income loss.
- Extension services are limited; smartphones are widespread.
- Objective: a photo-to-action system that is explainable, multilingual and
  deployable locally.

## 2. Literature survey

- Plant disease classification with deep learning (Mohanty et al. 2016 on
  PlantVillage; too high accuracy is not a field result).
- Transfer learning backbones: MobileNetV2 (Sandler et al. 2018),
  EfficientNet (Tan & Le 2019).
- Explainability: Grad-CAM (Selvaraju et al. 2017).
- Recommendation and advisory systems for agriculture.
- Gap: most papers stop at accuracy; few deliver usable, multilingual,
  end-to-end tools with explanations and treatment advice.

## 3. Methodology

- Dataset: PlantVillage; 14 classes, 6 crops; 70/15/15 stratified split.
- Preprocessing: 224x224, MobileNetV2 preprocessing, augmentation.
- Model: MobileNetV2 + GAP + dense head; two-phase transfer learning.
- Training: class weights, EarlyStopping, ReduceLROnPlateau, checkpointing.
- Explainability: Grad-CAM on the last convolution; affected-area ratio.
- Severity: weighted combination of model confidence, affected area and
  knowledge-base severity.
- Recommendation engine: rules combining disease entry and severity into
  immediate, preventive and long-term actions.
- Multilingual layer: JSON i18n resources with per-disease overrides.

## 4. Implementation

- Repository layout (ml/, backend/, frontend/, docs/).
- Backend endpoints: `POST /api/predict`, `GET /api/diseases[/{id}]`,
  `GET/DELETE /api/history`, `GET /api/health`.
- Validation: MIME type, 5 MB, minimum resolution, corruption and
  leaf-likeness heuristics; safe random filenames; rate limiting.
- Database schema: `predictions` table (thumbnail, result, confidence,
  severity, top-3 JSON, timestamp).
- Frontend pages: Home, Detect, Result, Library, History, About; camera
  capture, drag-and-drop, printable report.
- Docker packaging and `.env` configuration.

## 5. Results

- Fill in: accuracy, macro precision/recall/F1, confusion matrix, per-class
  table for the final full run.
- Report the confidence-threshold behaviour (share of uncertain predictions).
- Discuss the quick-run baseline (16.3% synthetic) versus the full run.
- Include latency (inference on CPU is a few seconds), and usability checks.

## 6. Conclusion

The project demonstrates a complete, explainable, multilingual crop-disease
advisory system, from data pipeline to deployed web app. Explainability and
uncertainty handling make the output safer than a bare classifier.

## 7. Future scope

- Full GPU training on PlantVillage and field-image fine-tuning.
- TFLite offline mobile app.
- Weather-based outbreak risk alerts.
- More crops and an "unknown plant" class.
- Expert review of multilingual treatment text.
- Integration with extension-officer dashboards and farmer cooperatives.

## References (starting points)

1. Hughes, D. & Salathé, M. (2015). An open access repository of images on
   plant health. Zenodo.
2. Mohanty, S. P., Hughes, D. P., & Salathé, M. (2016). Using deep learning
   for image-based plant disease detection. Frontiers in Plant Science.
3. Selvaraju, R. R. et al. (2017). Grad-CAM: Visual explanations from deep
   networks via gradient-based localization. ICCV.
4. Sandler, M. et al. (2018). MobileNetV2: Inverted residuals and linear
   bottlenecks. CVPR.
5. Tan, M. & Le, Q. V. (2019). EfficientNet. ICML.

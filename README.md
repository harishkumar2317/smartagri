# Smart Agriculture: Crop Disease Prediction and Recommendation System

A full-stack final-year project: upload or capture a photo of a crop leaf,
get a disease diagnosis (or "healthy"), see an explainable Grad-CAM overlay,
and receive a prioritised treatment plan in English, Tamil or Hindi.

> **Honest status:** the complete system runs end to end, but the bundled demo
> model was trained in **quick mode on a synthetic sample dataset** (the real
> PlantVillage download was not performed in this environment). Its measured
> test accuracy is **16.3%** - it verifies the pipeline, not agronomic quality.
> Train on real PlantVillage data (ideally with a GPU) to reach the 95% target.
> All real numbers are in [docs/model_report.md](docs/model_report.md).

## Features

- **14 disease classes across 6 crops** (apple, corn, grape, pepper, potato,
  tomato), including healthy leaves.
- **MobileNetV2 transfer learning** with two-phase fine-tuning, augmentation,
  class weights, EarlyStopping, ReduceLROnPlateau and checkpointing.
- **Explainability**: Grad-CAM heatmap overlay and an affected-area ratio.
- **Confidence threshold (0.60)**: low-confidence photos return
  "uncertain - please upload a clearer image" instead of a wrong disease.
- **Severity-aware recommendation engine**: immediate actions, preventive
  measures and long-term practices, combining confidence, affected area and
  the knowledge base.
- **Disease knowledge base** with 57 entries across 10 categories (field
  crops, fruits, vegetables, spices, plantation crops, flowers and medicinal
  plants such as neem): pathogen, symptoms, causes, favourable conditions,
  spread, severity, preventive/organic/chemical treatments (generic active
  ingredients + safety note), recommended practices and when to consult an
  officer. Entries the AI model can diagnose are marked; the rest are
  reference guides.
- **Input validation**: MIME type, 5 MB limit, minimum resolution, corruption
  and a leaf-likeness heuristic; safe random filenames; per-IP rate limiting.
- **History** stored in SQLite with thumbnails and delete support.
- **Responsive React UI** with drag-and-drop, camera capture, searchable
  disease library, history page and printable/PDF report.
- **Trilingual UI** (EN/TA/HI) with JSON i18n resources and translated
  recommendations for five priority diseases.
- **Docker + docker-compose**, `.env` configuration, Makefile and PowerShell
  helper scripts.

## Architecture

```mermaid
flowchart LR
    U[Farmer] --> FE[React SPA<br/>Vite + Tailwind]
    FE -- multipart image --> API[FastAPI /api]
    API --> VAL[Validation]
    VAL --> INF[Inference<br/>MobileNetV2]
    INF --> GC[Grad-CAM]
    INF --> REC[Recommendation engine]
    REC --> KB[(diseases.json)]
    API --> DB[(SQLite)]
    API --> FS[(Thumbnails)]
    ML[ML pipeline<br/>train/evaluate/export] -- model.keras --> INF
```

More diagrams (sequence + ER) are in [docs/architecture.md](docs/architecture.md).

## Repository structure

```
.
├── README.md
├── docker-compose.yml
├── .env.example
├── Makefile
├── ml/
│   ├── data/prepare_dataset.py   # PlantVillage downloader + synthetic fallback + 70/15/15 split
│   ├── train.py                  # two-phase transfer learning, --quick flag
│   ├── evaluate.py               # accuracy, precision/recall/F1, confusion matrix
│   ├── gradcam.py                # Grad-CAM library + CLI
│   ├── export_model.py           # model.keras + class_names.json for the backend
│   ├── requirements.txt
│   └── outputs/                  # generated: model, curves, reports (git-ignored)
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── api/                  # predict.py, diseases.py, history.py, health.py
│   │   ├── services/             # inference, recommendation, gradcam, validation, knowledge_base
│   │   ├── models/               # SQLAlchemy models
│   │   ├── schemas/              # Pydantic schemas
│   │   ├── knowledge_base/diseases.json
│   │   └── core/                 # config.py, db.py, rate_limit.py
│   ├── tests/                    # pytest: validation, inference, recommendation, API
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/           # Layout, ConfidenceBar, DiseaseTabs, CameraCapture, ...
│   │   ├── pages/                # Home, Detect, Result, Library, History, About
│   │   ├── api/client.js
│   │   ├── hooks/useAsync.js
│   │   ├── i18n/                 # en.json, ta.json, hi.json, localize.js
│   │   ├── utils/report.js       # printable PDF report
│   │   └── test/
│   ├── package.json
│   ├── Dockerfile
│   └── nginx.conf
├── docs/
│   ├── architecture.md
│   ├── model_report.md
│   ├── user_manual.md
│   └── project_report_outline.md
├── samples/                      # sample leaf image for curl / e2e tests
└── scripts/                      # PowerShell equivalents of the Makefile
```

## Tech stack

| Layer | Technology |
|---|---|
| ML | Python 3.10+ (tested on 3.12), TensorFlow/Keras, MobileNetV2 |
| Backend | FastAPI, Uvicorn, Pydantic v2, SQLite via SQLAlchemy |
| Frontend | React 18, Vite 5, Tailwind CSS 3, React Router, i18n JSON |
| Testing | pytest, Vitest + React Testing Library |
| Packaging | Docker, docker-compose, `.env` |

## Quick start (local)

Prerequisites: Python 3.10+ and Node 18+ (tested with Python 3.12 and Node 22).

```bash
# 1. Python dependencies
python -m pip install -r ml/requirements.txt
python -m pip install -r backend/requirements.txt

# 2. Frontend dependencies
cd frontend && npm install && cd ..

# 3. Optional config
#    Windows: copy .env.example backend\.env
cp .env.example backend/.env

# 4. Dataset (synthetic fallback) + quick training + export
python ml/data/prepare_dataset.py --source auto
python ml/train.py --quick
python ml/export_model.py

# 5. Backend (terminal 1)
cd backend && python -m uvicorn app.main:app --reload --port 8000

# 6. Frontend (terminal 2)
cd frontend && npm run dev
```

Open <http://localhost:5173>. API docs: <http://localhost:8000/docs>.

With GNU Make (Linux/macOS/Git Bash): `make setup`, `make train-quick`,
`make backend`, `make frontend`, `make test`, `make docker-up`.
On Windows PowerShell use `scripts/setup.ps1`, `scripts/train-quick.ps1`,
`scripts/run-backend.ps1`, `scripts/run-frontend.ps1`, `scripts/test.ps1`.

## Docker

```bash
docker compose up --build
```

- Frontend: <http://localhost:3000>
- Backend: <http://localhost:8000/docs>
- SQLite data and thumbnails persist in the `backend_data` volume.

> The compose file is validated (`docker compose config`), but the images were
> not built in the development environment because the TensorFlow image is
> large. Run the command above on your machine.

## Dataset

The real PlantVillage dataset (38 classes, ~54k images):

```bash
python -m pip install tensorflow-datasets
# All classes (checks the real download and extraction):
python ml/data/prepare_dataset.py --source tfds
# Only the 14 classes this app supports, capped for CPU training:
python ml/data/prepare_dataset.py --source tfds --keep-known-classes --max-per-class 250
```

`--keep-known-classes` maps PlantVillage label variants (for example
`Pepper,_bell___Bacterial_spot`) to the project's canonical names and drops the
rest. `--max-per-class` caps training images per class (validation/test are
capped at a fifth) so a full training run is feasible on a CPU.

Or place class folders such as `Tomato___Early_blight/` in `ml/data/raw/` and run:

```bash
python ml/data/prepare_dataset.py --source path --raw-dir ml/data/raw
```

If the download is unavailable, `--source auto` (the default) generates a
synthetic PlantVillage-style sample dataset so the pipeline still runs. This
project ships with 14 selected classes; add folders and knowledge-base entries
to extend it.

The split is stratified 70/15/15 with seed 42 and is written to
`ml/data/dataset/split_summary.json`.

## Training

```bash
# Fast CPU check: few epochs, capped steps, small fixture dataset
python ml/train.py --quick

# Full run on the prepared dataset
python ml/train.py --epochs 15 --fine-tune-epochs 10 --fine-tune-at 40 --batch-size 32

# Evaluation and export
python ml/evaluate.py
python ml/export_model.py
```

Artifacts in `ml/outputs/`: `crop_disease_mobilenetv2.keras`,
`class_names.json`, `training_curves.png`, `confusion_matrix.png`,
`classification_report.txt`, `training_summary.json`; the backend-ready copy
is in `ml/outputs/export/`.

## API

| Method | Path | Description |
|---|---|---|
| POST | `/api/predict` | multipart image -> diagnosis, Grad-CAM, info, recommendations |
| GET | `/api/diseases?q=&crop=&type=` | browse/search the knowledge base |
| GET | `/api/diseases/{id}` | one disease entry |
| GET | `/api/history?limit=&offset=` | past predictions |
| DELETE | `/api/history/{id}` | delete a prediction |
| GET | `/api/health` | service, model and database status |

Examples:

```bash
curl -X POST http://localhost:8000/api/predict -F "file=@samples/tomato_early_blight.jpg"
curl "http://localhost:8000/api/diseases?crop=Tomato"
curl http://localhost:8000/api/diseases/tomato_early_blight
curl http://localhost:8000/api/history
curl -X DELETE http://localhost:8000/api/history/1
curl http://localhost:8000/api/health
```

Abridged `/api/predict` response:

```json
{
  "id": 1,
  "crop": "Tomato",
  "disease": "Early blight",
  "class_id": "tomato_early_blight",
  "is_healthy": false,
  "uncertain": false,
  "message": "Tomato: Early blight detected.",
  "confidence": 0.93,
  "threshold": 0.6,
  "top3": [{ "class_id": "tomato_early_blight", "crop": "Tomato", "disease": "Early blight", "confidence": 0.93 }],
  "severity": { "level": "high", "score": 0.71, "affected_area_ratio": 0.28 },
  "gradcam_image": "data:image/png;base64,...",
  "image_url": "/media/6cfac542094b42e88cdbfa829a78e0c1.jpg",
  "disease_info": { "pathogen": "Alternaria solani (fungus)", "symptoms": ["..."] },
  "recommendations": {
    "summary": "High severity detected: Early blight on tomato (severity high).",
    "immediate_actions": ["..."],
    "preventive_measures": ["..."],
    "long_term_practices": ["..."]
  },
  "created_at": "2026-12-16T17:12:54Z"
}
```

`gradcam_image` may be `null` if Grad-CAM fails; `disease_info` is `null` for
uncertain results.

## Testing

```bash
cd backend && python -m pytest -q      # 30 tests
cd frontend && npm test                # 10 tests (Vitest + RTL)
cd frontend && npm run lint            # ESLint, zero warnings
cd frontend && npm run build           # production build
```

Backend API integration tests are skipped automatically when the exported
model is missing (train first).

## Configuration

| Variable | Default | Purpose |
|---|---|---|
| `MODEL_PATH` | `ml/outputs/export/model.keras` | classifier artifact |
| `CLASS_NAMES_PATH` | `ml/outputs/export/class_names.json` | class labels |
| `CONFIDENCE_THRESHOLD` | `0.60` | below this -> "uncertain" |
| `MAX_UPLOAD_MB` | `5` | upload size limit |
| `MIN_IMAGE_WIDTH` / `MIN_IMAGE_HEIGHT` | `100` | minimum resolution |
| `RATE_LIMIT_PER_MINUTE` | `30` | per-IP limit on `/api/predict` |
| `DATABASE_URL` | `sqlite:///backend/smart_agri.db` | SQLAlchemy URL |
| `UPLOAD_DIR` | `backend/storage/uploads` | thumbnails |
| `CORS_ORIGINS` | `http://localhost:5173,...` | allowed frontends |
| `VITE_API_URL` | `http://localhost:8000` | frontend -> API base URL |

## Results (real, quick mode on synthetic sample data)

| Metric | Value |
|---|---|
| Test accuracy | **16.3%** |
| Macro F1 | **13.6%** |
| Best validation accuracy | 26.6% |
| Test images / classes | 252 / 14 |

The 95% target was not reached in this environment. The synthetic fixture is
hard to separate, no real PlantVillage images were used, and full CPU training
would take hours. See [docs/model_report.md](docs/model_report.md) for the
per-class table, honest interpretation and the exact full-training command.

## Screenshots

Placeholders - capture these after running the app and put them in
`docs/screenshots/`:

| File | Page |
|---|---|
| `home.png` | Home |
| `detect.png` | Detect (dropzone) |
| `result.png` | Result (Grad-CAM + recommendations) |
| `library.png` | Disease library |
| `history.png` | History |

## Defaults chosen for this project

- 14 PlantVillage classes across 6 crops (a manageable knowledge base).
- Synthetic dataset fallback when PlantVillage cannot be downloaded.
- Confidence threshold 0.60; severity score = 0.35 × base severity +
  0.30 × confidence + 0.35 × Grad-CAM affected-area ratio.
- SQLite for zero-ops local storage; in-memory rate limiting (single process).
- English as source language; Tamil/Hindi UI plus recommendation overrides for
  the five priority diseases (native-speaker review recommended).
- Ports: 8000 (API), 5173 (Vite dev), 3000 (Docker frontend).

## Troubleshooting

| Problem | Solution |
|---|---|
| `No training data under ml/data/dataset` | Run `python ml/data/prepare_dataset.py --source auto`. |
| Backend health shows `model_loaded: false` | Run `python ml/export_model.py`, then restart the backend. |
| `Cannot reach the API` in the frontend | Start the backend on port 8000 or set `VITE_API_URL`. |
| TensorFlow install fails on Windows | Use Python 3.10-3.12 (64-bit) and `pip install tensorflow`. |
| Camera button does nothing | Use HTTPS or localhost and allow camera permission; the file picker with `capture` works on mobile. |
| PlantVillage download blocked | Use `--source path` with manually downloaded folders. |
| Docker build slow | The TensorFlow image is large; allow time or build backend once. |

## Known limitations

- Quick-mode model trained on synthetic data: not field-accurate.
- 14 classes only, no "unknown plant" class.
- Lab-style training images differ from field photos.
- Grad-CAM is a coarse 7×7 explanation, not a causal proof.
- Tamil/Hindi translations need native review.
- Rate limiting is per process (in-memory), not distributed.

## Next steps

Full GPU training on PlantVillage, field-image fine-tuning, EfficientNetB0
comparison, TFLite offline mobile app, weather-based risk alerts and
expert-reviewed multilingual content.

## License

MIT - add a `LICENSE` file if you publish this project.

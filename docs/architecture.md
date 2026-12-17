# Architecture

SmartAgri is a three-tier application: a React single-page frontend, a FastAPI
backend that owns inference and knowledge, and a TensorFlow/Keras model
produced by the offline ML pipeline.

## System architecture

```mermaid
flowchart LR
    subgraph Client["Client (browser)"]
        U[Farmer / student]
        FE["React SPA<br/>Vite · Tailwind · i18n EN/TA/HI"]
    end

    subgraph Backend["FastAPI backend"]
        API["REST API<br/>/api/*"]
        VAL["Validation<br/>type · size · resolution · leaf-likeness"]
        INF["Inference service<br/>MobileNetV2 (loaded once)"]
        GC["Grad-CAM<br/>heatmap + affected area"]
        REC["Recommendation engine<br/>severity + prioritised actions"]
        KB[("diseases.json<br/>knowledge base")]
        DB[("SQLite<br/>predictions")]
        FS[("Uploads<br/>thumbnails")]
    end

    subgraph ML["Offline ML pipeline"]
        DATA["PlantVillage<br/>(or synthetic sample)"]
        PREP["prepare_dataset.py<br/>70/15/15 stratified split"]
        TRAIN["train.py<br/>2-phase transfer learning"]
        EVAL["evaluate.py<br/>metrics + confusion matrix"]
        EXPORT["export_model.py"]
    end

    U --> FE
    FE -- "multipart image" --> API
    API --> VAL --> INF
    INF --> GC
    INF --> REC
    REC --> KB
    API --> DB
    API --> FS
    DATA --> PREP --> TRAIN --> EVAL
    TRAIN --> EXPORT
    EXPORT -- "model.keras + class_names.json" --> INF
```

## Prediction sequence

```mermaid
sequenceDiagram
    actor Farmer
    participant FE as React frontend
    participant API as FastAPI /api/predict
    participant VAL as Validation
    participant INF as Inference (MobileNetV2)
    participant GC as Grad-CAM
    participant REC as Recommendation engine
    participant DB as SQLite

    Farmer->>FE: choose or capture a leaf photo
    FE->>API: POST multipart image
    API->>VAL: MIME type, 5 MB limit, resolution, leaf-likeness
    alt invalid image
        VAL-->>API: ImageValidationError
        API-->>FE: 400 with a clear message
    else valid image
        VAL-->>API: RGB PIL image
        API->>INF: preprocess (224x224) + predict
        INF->>GC: explain top class
        GC-->>INF: overlay + affected-area ratio
        INF-->>API: top-3, confidence, uncertain flag
        API->>REC: disease entry + severity
        REC-->>API: immediate / preventive / long-term actions
        API->>DB: save thumbnail path + result + timestamp
        API-->>FE: JSON result
        FE-->>Farmer: result page, Grad-CAM, report
    end
```

## Data model (ER diagram)

```mermaid
erDiagram
    PREDICTION {
        int id PK
        string filename
        string thumbnail_path
        string crop
        string disease
        string class_id
        float confidence
        string severity_level
        float affected_area_ratio
        bool uncertain
        text top3
        datetime created_at
    }
```

The disease knowledge base is a versioned JSON file shipped with the backend
rather than a database table, so it can be edited and reviewed like source code.
`top3` stores the ranked predictions as JSON text inside the SQLite row.

## Key design decisions

| Decision | Rationale |
|---|---|
| Model loaded once at startup (`lifespan`) | Avoids multi-second reloads per request |
| Confidence threshold 0.60 | Returns "uncertain" instead of a wrong disease |
| Grad-CAM affected-area ratio | Adds visual evidence to the confidence-based severity |
| SQLite + SQLAlchemy | Zero-ops local storage, easy to swap for PostgreSQL |
| Static knowledge base | Human-reviewable, diffable content; no admin UI needed |
| Relative API URL in Docker | nginx proxies `/api` and `/media` to the backend |
| In-memory sliding-window rate limit | No extra service needed for a single-process deployment |

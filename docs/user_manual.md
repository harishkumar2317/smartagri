# User manual

## What SmartAgri does

SmartAgri analyses a photo of a crop leaf and tells you:

- which crop and disease it most likely is (or that the leaf looks healthy),
- how confident it is and how severe the problem looks,
- a Grad-CAM heatmap showing which leaf area influenced the decision,
- symptoms, causes, prevention and treatment options,
- a prioritised action plan (immediate, preventive, long-term).

It supports 14 classes across apple, corn, grape, pepper, potato and tomato.

## Getting started (local)

```bash
# 1. Backend
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000

# 2. Frontend (in a second terminal)
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The API docs are at http://localhost:8000/docs.

A trained model must exist at `ml/outputs/export/model.keras` (run
`make train-quick` or `python ml/train.py --quick && python ml/export_model.py`).

## Checking a leaf

1. Open **Detect**.
2. Drag a photo in, choose a file, or use **Take photo** / **Use camera**.
   - Accepted: JPEG, PNG, WebP, up to 5 MB, at least 100x100 px.
3. Press **Analyse leaf**.
4. On the result page:
   - Compare your photo with the Grad-CAM overlay.
   - Check confidence and severity. A low-confidence warning means the photo
     was not clear enough - retake it and do not treat based on the result.
   - Read the disease tabs: Symptoms, Causes, Prevention, Treatment.
   - Use **Download / print report** and choose "Save as PDF" in the print
     dialog to share the result with an extension officer.

## Browsing the library

**Disease Library** lists the whole knowledge base (57 entries across 10
categories in this version). Search by crop, disease or symptom, filter by
crop, category or disease type, and expand a card for the full details
including chemical active ingredients and their safety note.

Each entry shows whether the **AI model** can diagnose it or whether it is a
**reference** entry. The diagnosis model is trained on 14 classes; plants such
as neem, rice, mango or aloe are reference knowledge only, because no model
has been trained for them. Adding a class to the model requires training
images for that class - adding it to the library alone does not teach the
model to recognise it.

## History

Every prediction is stored locally in SQLite and listed under **History** with
its thumbnail, result, confidence and timestamp. Delete an entry with the
trash button.

## Languages

Use the globe selector in the header to switch between English, Tamil and
Hindi. The UI and the recommendation text of the five priority diseases are
translated; other detailed content falls back to English. Translations should
be reviewed by a native speaker before field use.

## Troubleshooting

| Problem | Fix |
|---|---|
| "Cannot reach the API" | Start the backend on port 8000, or set `VITE_API_URL`. |
| "Model is not available" (503) | Train and export the model, then restart the backend. |
| "This does not look like a crop leaf" | Use a close-up of a single leaf; avoid screenshots and documents. |
| "Uncertain result" | Retake in daylight, one leaf filling the frame, no blur. |
| Rate limit (429) | Wait a minute; the limit is 30 requests/minute per IP by default. |
| Camera does not open | Allow camera permission, or use the file picker. |

## Safety

SmartAgri is decision support, not a laboratory diagnosis. Confirm with an
agricultural officer before buying or spraying chemicals, and always follow
the pesticide label.

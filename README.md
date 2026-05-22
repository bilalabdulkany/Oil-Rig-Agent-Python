
# Oilfield Two-Way Validation Agent Copilot

A hackathon-ready MVP for oil & gas / geoscience research. It supports document upload, retrieval, and a two-way agent loop that validates its interpretation before answering.

## What it does

- Upload `.pdf`, `.txt`, `.csv`, `.log`, or `.md` files.
- Index document chunks locally.
- Ask research/operations questions.
- Agent retrieves sources, validates its understanding, then answers.
- Works without an LLM key using extractive fallback.
- Uses OpenAI if `OPENAI_API_KEY` is provided.

## Why the two-way loop matters

Oil & gas workflows often involve ambiguous units, datasets, formations, processing steps, and safety constraints. The agent does not immediately answer high-impact questions. It first says what it thinks the user wants, which data it will use, and asks the user to confirm or correct it.

## Run locally

### Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload --port 8000
```

Optional: add your OpenAI key in `backend/.env`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:3000

## Quick demo

1. Upload `datasets/sample_pdfs/sample_drilling_log.txt`.
2. Ask: `Why did standpipe pressure increase while ROP dropped?`
3. Confirm the agent interpretation.
4. Read the grounded answer.

## Use SEG Open Data

Official catalog: https://wiki.seg.org/wiki/Open_data

Run:

```bash
python scripts/seg_open_data_helper.py
```

This creates:

```text
datasets/seg_open_data_catalog.json
```

Then with the backend running:

```bash
python scripts/ingest_catalog_as_text.py
```

Now ask questions like:

```text
Which SEG open datasets are useful for seismic interpretation research?
```

Note: many SEG/Open geoscience datasets are very large. For a hackathon, start by indexing catalog notes, README files, technical reports, small CSVs, or sample slices instead of downloading full 3D seismic volumes.

## Upgrade path

Replace the local TF-IDF retriever with:

- OpenAI embeddings
- ChromaDB / Qdrant / Pinecone
- SEG-Y readers such as segyio
- Dataset-specific metadata extraction
- Human-in-the-loop approval for operational recommendations

## API

### Upload

```http
POST /api/upload
```

### Chat

```http
POST /api/chat
Content-Type: application/json

{"session_id":"demo","message":"What caused the pressure anomaly?"}
```

### Confirm

```http
POST /api/confirm
Content-Type: application/json

{"session_id":"demo","validation_token":"...","approved":true}
```


# BrandMind AI

A content repurposing pipeline that takes a source (blog post or YouTube transcript)
and turns it into a ready-to-publish, multi-platform social media content calendar —
written in *your* voice.

## Pipeline

```
Source content (blog/transcript)
        │
        ▼
  Repurposing engine (LLM via Bedrock)   <-- we are building this first
        │
        ▼
  Style-matching layer (RAG/vector search over your past posts)
        │
        ▼
  Calendar generator (arranges posts across dates/platforms)
        │
        ▼
  (optional) Visual generator (matching graphic per post)
```

## Tech Stack

| Layer | Tool |
|---|---|
| Backend/orchestration | AWS Lambda |
| LLM | Claude via Amazon Bedrock |
| Vector storage/retrieval | Amazon OpenSearch Serverless / pgvector on RDS |
| Raw content storage | Amazon S3 |
| Frontend | React (Amplify or S3 + CloudFront) |
| Visuals (optional) | Pillow / HTML-to-image in Lambda |

## Repo layout

```
brandmind-ai/
├── backend/
│   ├── src/
│   │   ├── bedrock_client.py    # thin wrapper around Bedrock's Claude calls
│   │   ├── repurpose.py         # core repurposing engine logic
│   │   └── lambda_handler.py    # Lambda entrypoint (wraps repurpose.py)
│   ├── tests/
│   │   └── test_repurpose.py
│   ├── infra/                   # IaC (SAM/CDK) - added later
│   └── requirements.txt
├── frontend/                    # React app - added later
├── docs/
└── README.md
```

## Status

- [x] Repo scaffold
- [x] Repurposing engine (local + Lambda-ready), calling Claude via Bedrock
- [x] Style-matching / RAG layer (pgvector + Titan embeddings + Claude rewrite)
- [x] Calendar generator (JSON + HTML preview)
- [x] FastAPI backend (wraps the full pipeline as one HTTP endpoint)
- [x] React + Tailwind frontend
- [ ] Visual generator (optional)

## Style-matching (RAG) layer

Retrieves your most similar past posts by embedding similarity, then has
Claude rewrite a repurposed draft in your voice using those as few-shot
examples.

1. Start a local Postgres+pgvector instance:
   ```bash
   cd backend
   docker compose up -d
   ```
2. Seed it with the sample past posts (or your own, once you swap in
   `sample_past_posts.json`):
   ```bash
   python src/seed_past_posts.py
   ```
3. Generate drafts, then style-match them:
   ```bash
   python src/repurpose.py --input sample_input.txt --platforms twitter,linkedin --out drafts.json
   python src/style_match.py --drafts-json drafts.json --out styled.json
   ```

`styled.json` will contain the rewritten posts plus which past posts were
used as style references (and their similarity distance) - useful for
sanity-checking that retrieval is actually pulling relevant examples.

## Calendar generator

Takes styled posts and schedules them across dates, spaced evenly according
to a posts/week cadence, then outputs both a JSON schedule and a
standalone HTML preview (card grid, one card per post, color-coded by
platform).

```bash
python src/calendar_generator.py --styled-json styled.json --start-date 2026-08-17 --posts-per-week 3
```

This writes `calendar.json` and `calendar.html` — open `calendar.html`
directly in a browser to see the result. Flags:

- `--start-date` - defaults to today if omitted
- `--posts-per-week` - defaults to 3
- `--out-json` / `--out-html` - output paths, default `calendar.json` / `calendar.html`

## Full app (FastAPI + React)

The frontend calls a small FastAPI backend that wraps the full pipeline
(repurpose -> style-match -> calendar) behind a single endpoint, so the
whole thing runs live from a form in the browser.

**1. Start the backend** (from `backend/`, venv active, Postgres running via
`docker compose up -d`):
```bash
uvicorn api.main:app --reload --port 8000
```
This serves the API at `http://localhost:8000` (health check at `/health`).

**2. Start the frontend** (from `frontend/`):
```bash
npm install
cp .env.example .env    # only needed if your backend isn't on localhost:8000
npm run dev
```
Open `http://localhost:5173`. Paste in source content, pick platforms and a
cadence, and hit "Generate content calendar" - it calls the backend live,
which runs the real pipeline (Bedrock calls included) and returns a
scheduled calendar rendered as cards in the browser.

## Local setup

1. Create a virtualenv and install deps:
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```
2. Copy `.env.example` to `.env` and fill in your AWS profile/region:
   ```bash
   cp .env.example .env
   ```
3. Make sure you've requested access to the Claude model you want in the
   Bedrock console (one-time step, per AWS region).
4. Run the repurposing engine locally:
   ```bash
   python src/repurpose.py --input sample_input.txt --platforms twitter,linkedin
   ```

## AWS credentials

This project uses `boto3`, which picks up credentials from your normal AWS
config (`~/.aws/credentials` or environment variables). No API keys are
hardcoded anywhere — make sure `.env` stays out of git (it's in `.gitignore`).

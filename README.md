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
- [ ] Style-matching / RAG layer
- [ ] Calendar generator
- [ ] Frontend
- [ ] Visual generator (optional)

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

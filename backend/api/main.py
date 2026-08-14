"""
FastAPI backend — exposes the BrandMind AI pipeline (repurpose -> style-match
-> calendar) as a single HTTP API the React frontend calls.

This is a thin orchestration layer: all the real logic still lives in
src/repurpose.py, src/style_match.py, and src/calendar_generator.py. Kept
that way so the pipeline stays runnable standalone from the CLI too.

Run locally with:
    uvicorn api.main:app --reload --port 8000
(from the backend/ directory, with venv active)
"""

import sys
import os
from datetime import date

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

# Make src/ importable - the pipeline modules use plain imports
# (e.g. `from bedrock_client import ...`) assuming they're run from src/.
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from repurpose import repurpose  # noqa: E402
from style_match import match_style  # noqa: E402
from calendar_generator import generate_calendar  # noqa: E402

app = FastAPI(title="BrandMind AI API")

# Allow the local Vite dev server (and common alt ports) to call this API.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    source_text: str = Field(..., min_length=1, description="Blog post or transcript text")
    platforms: list[str] = Field(default=["twitter", "linkedin"])
    start_date: str = Field(default_factory=lambda: date.today().isoformat())
    posts_per_week: int = Field(default=3, ge=1)
    top_k: int = Field(default=3, ge=1, le=10, description="Number of style references to retrieve per post")


class ScheduledPostOut(BaseModel):
    date: str
    platform: str
    content: str
    style_references: list


class GenerateResponse(BaseModel):
    calendar: list[ScheduledPostOut]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/generate", response_model=GenerateResponse)
def generate(req: GenerateRequest):
    """
    Run the full pipeline: repurpose the source into platform drafts,
    rewrite each in the user's voice, then schedule them into a calendar.
    """
    try:
        start = date.fromisoformat(req.start_date)
    except ValueError:
        raise HTTPException(status_code=400, detail="start_date must be in YYYY-MM-DD format")

    try:
        drafts = repurpose(req.source_text, req.platforms)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Repurposing engine failed: {e}")

    try:
        styled = [
            match_style(d.content, d.platform, top_k=req.top_k) for d in drafts
        ]
    except RuntimeError as e:
        # e.g. empty vector store - seed_past_posts.py hasn't been run
        raise HTTPException(status_code=409, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"Style-matching failed: {e}")

    scheduled = generate_calendar(styled, start, posts_per_week=req.posts_per_week)

    return GenerateResponse(
        calendar=[
            ScheduledPostOut(
                date=p.date,
                platform=p.platform,
                content=p.content,
                style_references=p.style_references,
            )
            for p in scheduled
        ]
    )

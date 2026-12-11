"""
Simple portfolio API + single-page frontend.

Run:
    .\venv\Scripts\python.exe -m uvicorn main:app --reload

Then open: http://127.0.0.1:8000
Docs:      http://127.0.0.1:8000/docs
"""

from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, EmailStr, Field

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(
    title="Portfolio API",
    description="A tiny FastAPI project serving a single-file portfolio page.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Data (in-memory — swap for a real database later)
# ---------------------------------------------------------------------------

PROFILE = {
    "name": "Awais",
    "role": "Backend Developer",
    "tagline": "I build fast, clean APIs with Python & FastAPI.",
    "about": (
        "I enjoy turning ideas into reliable services — designing REST APIs, "
        "wiring up databases and shipping projects that are easy to run and maintain. "
        "This page is itself a demo: one FastAPI file, one HTML file, zero build step."
    ),
    "location": "Pakistan",
    "email": "hello@example.com",
    "socials": [
        {"label": "GitHub", "url": "https://github.com/"},
        {"label": "LinkedIn", "url": "https://www.linkedin.com/"},
        {"label": "X / Twitter", "url": "https://x.com/"},
    ],
}

PROJECTS = [
    {
        "id": 1,
        "name": "Task API",
        "description": "REST API for managing tasks with filtering, pagination and JWT auth.",
        "tags": ["FastAPI", "SQLModel", "JWT"],
        "url": "https://fastapi.tiangolo.com/",
        "emoji": "✅",
    },
    {
        "id": 2,
        "name": "URL Shortener",
        "description": "Tiny service that turns long links into short slugs and tracks click counts.",
        "tags": ["FastAPI", "SQLite", "Pydantic"],
        "url": "https://fastapi.tiangolo.com/",
        "emoji": "🔗",
    },
    {
        "id": 3,
        "name": "Portfolio Page",
        "description": "This page — a single HTML file talking to a FastAPI backend, no framework needed.",
        "tags": ["HTML", "CSS", "JavaScript"],
        "url": "#",
        "emoji": "🎨",
    },
    {
        "id": 4,
        "name": "CI/CD Playground",
        "description": "A small repo wired with Docker and GitHub Actions to test automated deploys.",
        "tags": ["Docker", "GitHub Actions", "CI/CD"],
        "url": "https://docs.github.com/actions",
        "emoji": "🚀",
    },
]

SKILLS = [
    {"name": "Python", "level": 90},
    {"name": "FastAPI", "level": 85},
    {"name": "Databases", "level": 75},
    {"name": "Docker", "level": 65},
    {"name": "JavaScript", "level": 60},
    {"name": "CI/CD", "level": 70},
]

MESSAGES: list[dict] = []


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class ContactMessage(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: EmailStr
    message: str = Field(min_length=1, max_length=2000)


# ---------------------------------------------------------------------------
# API routes
# ---------------------------------------------------------------------------

@app.get("/api/profile", tags=["profile"])
def get_profile():
    """Public profile information."""
    return PROFILE


@app.get("/api/projects", tags=["projects"])
def get_projects():
    """List of portfolio projects."""
    return {"count": len(PROJECTS), "items": PROJECTS}


@app.get("/api/skills", tags=["skills"])
def get_skills():
    """Skill list with a rough proficiency score (0-100)."""
    return {"items": SKILLS}


@app.post("/api/contact", status_code=201, tags=["contact"])
def send_message(payload: ContactMessage):
    """Store a contact message (in memory for this demo)."""
    record = {
        "id": len(MESSAGES) + 1,
        "name": payload.name,
        "email": payload.email,
        "message": payload.message,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    MESSAGES.append(record)
    return {"ok": True, "message": "Thanks! Your message was received.", "record": record}


@app.get("/api/messages", tags=["contact"])
def list_messages():
    """List every message received so far (handy for testing the form)."""
    return {"count": len(MESSAGES), "items": MESSAGES}


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "time": datetime.now(timezone.utc).isoformat()}


# ---------------------------------------------------------------------------
# Frontend
# ---------------------------------------------------------------------------

@app.get("/", include_in_schema=False)
def home():
    index = BASE_DIR / "index.html"
    if not index.exists():
        raise HTTPException(status_code=500, detail="index.html is missing")
    return FileResponse(index, media_type="text/html")

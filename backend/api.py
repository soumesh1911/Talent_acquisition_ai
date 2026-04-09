"""
backend/api.py
Run: python backend/api.py
Docs: http://localhost:8000/docs
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import config
from agents.crew import run_pipeline

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Talent Acquisition AI",
    description="5-agent CrewAI pipeline",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

pipeline_state = {}


# ── Models ────────────────────────────────────────────────────────────────────
class JDRequest(BaseModel):
    job_description: str


class ChatRequest(BaseModel):
    message: str
    history: list = []


# ── Routes ────────────────────────────────────────────────────────────────────
@app.get("/")
def root():
    return {
        "status": "running",
        "crew": "5 CrewAI agents",
        "llm": config.HF_MODEL,
        "docs": "http://localhost:8000/docs",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "hf_token_set": bool(config.HF_API_TOKEN),
        "model": config.HF_MODEL,
        "pipeline_ran": bool(pipeline_state),
        "email_mode": "real" if config.USE_REAL_EMAIL else "mock",
        "calendar_mode": "real" if config.USE_REAL_CALENDAR else "mock",
    }


@app.post("/run-pipeline")
def api_run_pipeline(req: JDRequest):
    try:
        print("\n🚀 Pipeline triggered: " + req.job_description[:80])
        result = run_pipeline(req.job_description)

        # crew.py already returns flat keys — use them directly
        shortlisted = result.get("shortlisted_candidates", [])
        interviews  = result.get("interviews", [])

        pipeline_state.update({
            "job_title":              result.get("job_title", "Unknown"),
            "sourced_count":          result.get("sourced_count", 0),
            "screened_count":         result.get("screened_count", 0),
            "shortlisted_count":      result.get("shortlisted_count", 0),
            "shortlisted_candidates": shortlisted,
            "emails_sent":            result.get("emails_sent", 0),
            "interviews_scheduled":   result.get("interviews_scheduled", 0),
            "interviews":             interviews,
            "status":                 "complete",
        })

        print("✅ Done — shortlisted: " + str(pipeline_state["shortlisted_count"]))
        return {"status": "success", **pipeline_state}

    except Exception as e:
        print("❌ Pipeline error: " + str(e))
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/pipeline-status")
def get_status():
    if not pipeline_state:
        return {"status": "no pipeline run yet"}
    return pipeline_state


@app.post("/hr-chat")
def hr_chat(req: ChatRequest):
    if not pipeline_state:
        return {"reply": "No pipeline has been run yet. Please submit a job description first."}

    history_text = ""
    for turn in req.history[-4:]:
        role = turn.get("role", "user")
        content = turn.get("content", "")
        history_text += role.upper() + ": " + content + "\n"

    prompt = (
        "You are the TA Manager AI assistant for HR managers. "
        "Answer questions using ONLY the pipeline data below. "
        "Be specific — use real names, scores, and numbers. "
        "Keep reply to 2-3 sentences maximum.\n\n"
        "Pipeline Data:\n" + json.dumps(pipeline_state, indent=2) + "\n\n"
        + history_text
        + "HR Question: " + req.message + "\n"
        + "Answer:"
    )

    try:
        reply = config.call_llm(prompt, max_tokens=256)
        if not reply:
            reply = "Could not generate a response. Please try rephrasing."
    except Exception as e:
        reply = "Error: " + str(e)

    return {"reply": reply}


# ── Entry point ───────────────────────────────────────────────────────────────
if __name__ == "__main__":
    import uvicorn
    config.validate()
    print("\n🚀 Starting backend...")
    print("   API  : http://localhost:8000")
    print("   Docs : http://localhost:8000/docs")
    uvicorn.run("backend.api:app", host="0.0.0.0", port=8000, reload=True)
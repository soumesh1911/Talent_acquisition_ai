"""
run_all_agents.py — Terminal demo runner for Talent Acquisition AI
Runs the full CrewAI pipeline directly without needing the FastAPI server.

Run: python run_all_agents.py
"""
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

import time
import config

# ── Banner ────────────────────────────────────────────────────────────────────
print("")
print("=" * 56)
print("   TALENT ACQUISITION AI")
print("   🕸️  CrewAI 5-Agent Sequential Pipeline")
print("   🤗  HuggingFace " + config.HF_MODEL.split("/")[-1])
print("   ⚡  ChromaDB Semantic Search")
print("=" * 56)
print("")

config.validate()
print("")

input("Press ENTER to start the pipeline...")
print("")

# ── Import pipeline ───────────────────────────────────────────────────────────
print("⏳ Loading agents and models...")
from agents.crew import run_pipeline
print("✅ All agents loaded\n")

# ── Run pipeline with step announcements ─────────────────────────────────────
JD = (
    "Python ML Engineer, 3+ years experience, Bangalore Remote OK. "
    "Required: Python, PyTorch, FastAPI, AWS. "
    "Startup culture, values ownership and fast delivery."
)

print("📄 Job Description:")
print("   " + JD)
print("")
print("─" * 56)
print("🕸️  Starting CrewAI Crew — 5 agents running sequentially")
print("─" * 56)
print("")

STEPS = [
    "🎯  Agent 1/5 — TA Manager     : Parsing job description...",
    "🔍  Agent 2/5 — Sourcer        : Searching ChromaDB candidates...",
    "📋  Agent 3/5 — Screener       : Scoring and shortlisting...",
    "💬  Agent 4/5 — Engager        : Writing outreach emails...",
    "📅  Agent 5/5 — Scheduler      : Booking interview slots...",
]

# Print step headers before crew runs (crew verbose output will follow)
for step in STEPS:
    print(step)
print("")

start_time = time.time()

try:
    result = run_pipeline(JD)
    elapsed = round(time.time() - start_time, 1)

    # ── Results summary ───────────────────────────────────────────────────────
    print("")
    print("=" * 56)
    print("  📊 PIPELINE COMPLETE — " + str(elapsed) + "s")
    print("=" * 56)
    print("")

    job_title   = result.get("job_title", "Unknown")
    sourced     = result.get("sourced_count", 0)
    screened    = result.get("screened_count", 0)
    shortlisted = result.get("shortlisted_count", 0)
    emails      = result.get("emails_sent", 0)
    interviews  = result.get("interviews_scheduled", 0)

    print("  Role             : " + str(job_title))
    print("  Sourced          : " + str(sourced) + " candidates")
    print("  Screened         : " + str(screened) + " candidates")
    print("  Shortlisted      : " + str(shortlisted) + " candidates")
    print("  Emails sent      : " + str(emails))
    print("  Interviews booked: " + str(interviews))
    print("")

    # Shortlisted candidate names
    shortlisted_list = result.get("shortlisted_candidates", [])
    if shortlisted_list:
        print("  ⭐ Shortlisted candidates:")
        for c in shortlisted_list:
            name  = c.get("name", c.get("candidate_name", "Unknown"))
            score = c.get("overall_fitment_score", c.get("match_score", "N/A"))
            print("     • " + name + " — score: " + str(score))
        print("")

    # Interview schedule
    interview_list = result.get("interviews", [])
    if interview_list:
        print("  📅 Scheduled interviews:")
        for iv in interview_list:
            name = iv.get("candidate_name", "Unknown")
            date = iv.get("date", "TBD")
            time_slot = iv.get("time", "TBD")
            link = iv.get("meeting_link", "N/A")
            print("     • " + name + " — " + date + " " + time_slot)
            print("       " + link)
        print("")

    print("=" * 56)
    print("  ✅ ALL AGENTS COMPLETE")
    print("=" * 56)

except Exception as e:
    print("")
    print("❌ Pipeline failed: " + str(e))
    print("   Check your HF_API_TOKEN and model availability.")
    print("")

# ── Next steps ────────────────────────────────────────────────────────────────
print("")
print("─" * 56)
print("  NEXT STEPS — Open the full dashboard:")
print("─" * 56)
print("")
print("  Terminal 1:  python backend/api.py")
print("               starts FastAPI on http://localhost:8000")
print("")
print("  Terminal 2:  streamlit run frontend/app.py")
print("               opens dashboard at http://localhost:8501")
print("")
print("─" * 56)

#if __name__ == "__main__":
 #   main()

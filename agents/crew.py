"""
agents/crew.py — Fixed with list guards for all task outputs
Run: python agents/crew.py
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import config
from crewai import Crew, Process

from agents.ta_manager       import ta_agent,        ta_task
from agents.sourcing_agent   import sourcing_agent,   sourcing_task
from agents.screening_agent  import screening_agent,  screening_task
from agents.engagement_agent import engagement_agent, engagement_task, send_outreach_emails
from agents.scheduling_agent import scheduling_agent, scheduling_task, create_calendar_events


def _safe_parse(raw: str):
    """
    Safely extract and parse JSON from LLM output.
    Returns dict or list depending on what the LLM returned.
    Handles markdown code fences like ```json ... ```
    """
    if not raw:
        return {}
    cleaned = raw.strip()
    # Strip markdown code fences if present
    if cleaned.startswith("```"):
        lines = cleaned.split("\n")
        lines = [l for l in lines if not l.strip().startswith("```")]
        cleaned = "\n".join(lines).strip()

    start_obj = cleaned.find("{")
    start_arr = cleaned.find("[")

    if start_obj == -1 and start_arr == -1:
        return {"raw": cleaned[:300]}

    # Pick whichever comes first
    if start_arr != -1 and (start_obj == -1 or start_arr < start_obj):
        end = cleaned.rfind("]") + 1
        try:
            return json.loads(cleaned[start_arr:end])
        except Exception:
            return {"raw": cleaned[:300]}
    else:
        end = cleaned.rfind("}") + 1
        try:
            return json.loads(cleaned[start_obj:end])
        except Exception:
            return {"raw": cleaned[:300]}


def _ensure_dict(parsed, list_key: str) -> dict:
    """
    If LLM returned a plain list instead of a dict,
    wrap it so downstream code works uniformly.
    e.g. screener returns [...] -> {"screening_results": [...]}
    """
    if isinstance(parsed, list):
        return {list_key: parsed}
    return parsed if isinstance(parsed, dict) else {}


def build_crew() -> Crew:
    return Crew(
        agents=[ta_agent, sourcing_agent, screening_agent, engagement_agent, scheduling_agent],
        tasks =[ta_task,  sourcing_task,  screening_task,  engagement_task,  scheduling_task],
        process=Process.sequential,
        verbose=True,
        memory=False,
    )


def run_pipeline(jd_text: str) -> dict:
    crew = build_crew()

    print("\n🕸️  CrewAI Crew starting...")
    print("   LLM     : " + config.crew_llm.model)
    print("   Agents  : 5 sequential\n")

    crew.kickoff(inputs={"jd_text": jd_text})

    # Parse each task output
    jd_result       = _ensure_dict(_safe_parse(ta_task.output.raw        if ta_task.output        else ""), "jd")
    sourced_result  = _ensure_dict(_safe_parse(sourcing_task.output.raw  if sourcing_task.output  else ""), "sourced_candidates")
    screened_result = _ensure_dict(_safe_parse(screening_task.output.raw if screening_task.output else ""), "screening_results")
    emails_result   = _ensure_dict(_safe_parse(engagement_task.output.raw if engagement_task.output else ""), "outreach_emails")
    schedule_result = _ensure_dict(_safe_parse(scheduling_task.output.raw if scheduling_task.output else ""), "scheduled_interviews")

    # Send emails
    print("\n📧 Sending outreach emails...")
    outreach_emails = emails_result.get("outreach_emails", [])
    if isinstance(outreach_emails, list):
        send_outreach_emails(outreach_emails)

    # Create calendar events
    print("\n📅 Creating calendar events...")
    interviews = schedule_result.get("scheduled_interviews", [])
    scheduled  = create_calendar_events(interviews) if isinstance(interviews, list) else []

    # Build counts
    screened_list = screened_result.get("screening_results", [])
    if not isinstance(screened_list, list):
        screened_list = []

    # Shortlisted = score >= 7 OR recommendation == Shortlist
    shortlisted = []
    for c in screened_list:
        rec   = c.get("recommendation", "")
        score = c.get("screening_score", c.get("overall_fitment_score", 0))
        try:
            score = float(score)
        except Exception:
            score = 0
        if rec == "Shortlist" or score >= 7:
            shortlisted.append(c)

    sourced_candidates = sourced_result.get("sourced_candidates", [])
    sourced_count = sourced_result.get("total_found", len(sourced_candidates) if isinstance(sourced_candidates, list) else 0)

    return {
        "job_title":              jd_result.get("role_title", "Unknown"),
        "sourced_count":          sourced_count,
        "screened_count":         len(screened_list),
        "shortlisted_count":      len(shortlisted),
        "shortlisted_candidates": shortlisted,
        "emails_sent":            len(outreach_emails),
        "interviews_scheduled":   len(scheduled),
        "interviews":             scheduled,
        "status":                 "complete",
    }


if __name__ == "__main__":
    config.validate()

    result = run_pipeline(
        "Python ML Engineer, 3+ years, Bangalore Remote OK. "
        "Skills: Python, PyTorch, FastAPI, AWS. Startup culture, values ownership."
    )

    print("\n" + "=" * 50)
    print("  PIPELINE COMPLETE")
    print("=" * 50)
    print("  Role        : " + str(result["job_title"]))
    print("  Sourced     : " + str(result["sourced_count"]) + " candidates")
    print("  Screened    : " + str(result["screened_count"]) + " candidates")
    print("  Shortlisted : " + str(result["shortlisted_count"]) + " candidates")
    print("  Emails sent : " + str(result["emails_sent"]))
    print("  Interviews  : " + str(result["interviews_scheduled"]) + " scheduled")
    print("=" * 50)
    print("\n✅ All 5 agents done — run_pipeline() complete")
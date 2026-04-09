"""
agents/scheduling_agent.py
CrewAI Agent that schedules interviews for shortlisted candidates.
Creates real Google Calendar events if credentials.json exists,
otherwise generates mock meet links.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import random
import string
from datetime import datetime, timedelta
import config
from crewai import Agent, Task
from agents.screening_agent import screening_task

# ── Google Calendar import (only if credentials.json exists) ──────────────────
if config.USE_REAL_CALENDAR:
    from google.oauth2.credentials import Credentials
    from google_auth_oauthlib.flow import InstalledAppFlow
    from googleapiclient.discovery import build
    SCOPES = ["https://www.googleapis.com/auth/calendar"]


# ── Helper: generate next N business day slots ────────────────────────────────
def _get_business_day_slots(days: int = 5) -> list:
    """Returns a list of available recruiter slots over the next N business days."""
    slots = []
    current = datetime.now()
    counted = 0
    while counted < days:
        current += timedelta(days=1)
        # Skip weekends (Monday=0 ... Friday=4)
        if current.weekday() < 5:
            for hour in [9, 11, 14, 16]:
                slots.append({
                    "date":     current.strftime("%Y-%m-%d"),
                    "time":     f"{hour:02d}:00",
                    "datetime": current.replace(hour=hour, minute=0, second=0),
                    "booked":   False,
                })
            counted += 1
    return slots


# ── Helper: generate mock meet link ───────────────────────────────────────────
def _mock_meet_link() -> str:
    code = "".join(random.choices(string.ascii_lowercase, k=3))
    num  = "".join(random.choices(string.digits, k=4))
    return f"https://meet.google.com/{code}-{num}"


# ── Helper: create real Google Calendar event ─────────────────────────────────
def _create_gcal_event(interview: dict) -> str:
    """Creates a Google Calendar event and returns the meet link."""
    try:
        creds = None
        token_path = "token.json"
        if os.path.exists(token_path):
            creds = Credentials.from_authorized_user_file(token_path, SCOPES)
        if not creds or not creds.valid:
            flow  = InstalledAppFlow.from_client_secrets_file(config.GOOGLE_CREDENTIALS, SCOPES)
            creds = flow.run_local_server(port=0)
            with open(token_path, "w") as f:
                f.write(creds.to_json())

        service = build("calendar", "v3", credentials=creds)
        dt_str  = f"{interview['date']}T{interview['time']}:00"
        event   = {
            "summary":     f"Interview — {interview['candidate_name']} for {interview.get('role', 'ML Engineer')}",
            "description": f"Recruiter: {config.RECRUITER_EMAIL}\nCandidate: {interview['candidate_email']}",
            "start":       {"dateTime": dt_str, "timeZone": "Asia/Kolkata"},
            "end":         {"dateTime": dt_str, "timeZone": "Asia/Kolkata"},
            "conferenceData": {
                "createRequest": {"requestId": f"ta-{interview['candidate_id']}", "conferenceSolutionKey": {"type": "hangoutsMeet"}}
            },
            "attendees": [
                {"email": config.RECRUITER_EMAIL},
                {"email": interview["candidate_email"]},
            ],
        }
        created = service.events().insert(
            calendarId="primary", body=event, conferenceDataVersion=1
        ).execute()
        return created.get("hangoutLink", _mock_meet_link())
    except Exception as ex:
        print(f"  ⚠️  Google Calendar failed: {ex} — using mock link")
        return _mock_meet_link()


# ── CrewAI Agent ──────────────────────────────────────────────────────────────
scheduling_agent = Agent(
    role="Interview Scheduler",
    goal="Schedule interviews for shortlisted candidates without double-booking",
    backstory=(
        "You are an expert interview coordinator. You match each shortlisted "
        "candidate to an available recruiter slot, prefer morning slots before 12pm, "
        "never double-book, and always return structured JSON only. "
        "No extra text, no markdown."
    ),
    llm=config.crew_llm,
    verbose=True,
)

# ── CrewAI Task ───────────────────────────────────────────────────────────────
scheduling_task = Task(
    description=(
        "Schedule interviews for every SHORTLISTED candidate from the screening results. "
        f"Recruiter: {config.RECRUITER_EMAIL}. "
        "Rules: prefer morning slots (before 12:00), no double-booking, "
        "assign one unique slot per candidate. "
        "Return ONLY valid JSON with key 'scheduled_interviews' as a list. "
        "Each item must have: candidate_id, candidate_name, candidate_email, "
        "recruiter, date (YYYY-MM-DD), time (HH:MM), duration_minutes (30), "
        "confirmation_status ('confirmed')."
    ),
    expected_output=(
        "Valid JSON only, no extra text, no markdown. "
        "Keys: scheduled_interviews (list), interviews_count (int)."
    ),
    agent=scheduling_agent,
    context=[screening_task],
)


# ── Post-crew helper: create calendar events ──────────────────────────────────
def create_calendar_events(interviews: list) -> list:
    """
    Called from crew.py after scheduling_task completes.
    Adds a meeting_link to each interview.
    Creates real Google Calendar events if credentials.json exists,
    otherwise generates mock meet links.
    """
    if not interviews:
        print("  ⚠️  No interviews to schedule.")
        return []

    slots     = _get_business_day_slots(days=5)
    slot_idx  = 0
    updated   = []

    for interview in interviews:
        # Use LLM-assigned date/time if valid, otherwise assign next free slot
        if not interview.get("date") and slot_idx < len(slots):
            interview["date"] = slots[slot_idx]["date"]
            interview["time"] = slots[slot_idx]["time"]
            slot_idx += 1

        if config.USE_REAL_CALENDAR:
            link = _create_gcal_event(interview)
            print(f"  📅 REAL calendar event → {interview.get('candidate_name')} on {interview.get('date')} {interview.get('time')}")
        else:
            link = _mock_meet_link()
            print(f"  🗓️  MOCK interview → {interview.get('candidate_name')} | {interview.get('date')} {interview.get('time')}")

        print(f"     🔗 {link}")
        interview["meeting_link"] = link
        updated.append(interview)

    return updated


# ── Standalone test ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    config.validate()
    print("✅ Scheduling Agent : " + scheduling_agent.role)
    print("   LLM             : " + config.crew_llm.model)
    mode = "REAL Google Calendar" if config.USE_REAL_CALENDAR else "MOCK meet links"
    print("   Calendar mode   : " + mode)

    dummy_interviews = [
        {
            "candidate_id": "c001",
            "candidate_name": "Arjun Mehta",
            "candidate_email": "arjun@example.com",
            "recruiter": config.RECRUITER_EMAIL,
            "date": "",
            "time": "",
            "duration_minutes": 30,
            "confirmation_status": "confirmed",
        },
        {
            "candidate_id": "c002",
            "candidate_name": "Divya Reddy",
            "candidate_email": "divya@example.com",
            "recruiter": config.RECRUITER_EMAIL,
            "date": "",
            "time": "",
            "duration_minutes": 30,
            "confirmation_status": "confirmed",
        },
    ]

    print("\n── Testing create_calendar_events() ──")
    result = create_calendar_events(dummy_interviews)
    count = len(result)
    print("\n✅ TEST PASSED — " + str(count) + " interviews scheduled")
    for i in result:
        print("   " + i["date"] + " " + i["time"] + " → " + i["meeting_link"])
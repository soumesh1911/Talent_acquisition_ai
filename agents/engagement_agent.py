"""
agents/engagement_agent.py
CrewAI Agent that writes personalized outreach emails for shortlisted candidates.
Sends via SendGrid if key is set, otherwise prints mock preview to terminal.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
import config
from crewai import Agent, Task
from agents.screening_agent import screening_task

# ── SendGrid import (only used if USE_REAL_EMAIL is True) ─────────────────────
if config.USE_REAL_EMAIL:
    from sendgrid import SendGridAPIClient
    from sendgrid.helpers.mail import Mail


# ── CrewAI Agent ──────────────────────────────────────────────────────────────
engagement_agent = Agent(
    role="Talent Engager",
    goal="Write highly personalized outreach emails for shortlisted candidates",
    backstory=(
        f"You are an expert talent engagement specialist at {config.COMPANY_NAME}. "
        "You write warm, human, personalized emails that reference each candidate's "
        "specific skills and experience. You never write generic corporate emails. "
        "You always respond in valid JSON only — no extra text, no markdown."
    ),
    llm=config.crew_llm,
    verbose=True,
)

# ── CrewAI Task ───────────────────────────────────────────────────────────────
engagement_task = Task(
    description=(
        f"Write personalized outreach emails for every SHORTLISTED candidate from "
        f"the screening results. Company: {config.COMPANY_NAME}. "
        "Rules: reference each candidate's SPECIFIC skills by name, keep each email "
        "under 150 words, warm human tone not corporate, subject line must mention "
        "their name or specific skill, end every email with: "
        "'Reply YES to share your availability for a 20-min call'. "
        "Return ONLY valid JSON with key 'outreach_emails' as a list. "
        "Each item must have: candidate_id, candidate_name, candidate_email, "
        "subject, email_body, personalization_hooks (list of 2-3 things you referenced)."
    ),
    expected_output=(
        "Valid JSON only, no extra text, no markdown. "
        "Keys: outreach_emails (list of email objects), emails_count (int)."
    ),
    agent=engagement_agent,
    context=[screening_task],
)


# ── Post-crew helper: send or mock emails ─────────────────────────────────────
def send_outreach_emails(emails: list):
    """
    Called from crew.py after engagement_task completes.
    Sends real emails via SendGrid if configured, otherwise prints mock preview.
    """
    if not emails:
        print("  ⚠️  No emails to send.")
        return

    for e in emails:
        name    = e.get("candidate_name", "Candidate")
        email   = e.get("candidate_email", "")
        subject = e.get("subject", "Exciting opportunity")
        body    = e.get("email_body", "")

        if config.USE_REAL_EMAIL:
            try:
                sg  = SendGridAPIClient(config.SENDGRID_API_KEY)
                msg = Mail(
                    from_email=config.SENDGRID_FROM_EMAIL,
                    to_emails=email,
                    subject=subject,
                    plain_text_content=body,
                )
                sg.client.mail.send.post(request_body=msg.get())
                print(f"  📤 REAL email sent → {name} ({email})")
            except Exception as ex:
                print(f"  ❌ SendGrid failed for {name}: {ex}")
        else:
            print(f"\n  📧 MOCK email → {name} ({email})")
            print(f"     Subject : {subject}")
            print(f"     Preview : {body[:120].strip()}...")
            hooks = e.get("personalization_hooks", [])
            if hooks:
                print(f"     Hooks   : {', '.join(hooks)}")


# ── Standalone test ───────────────────────────────────────────────────────────
if __name__ == "__main__":
    config.validate()
    print(f"✅ Engagement Agent : {engagement_agent.role}")
    print(f"   LLM              : {config.crew_llm.model}")
    print(f"   Email mode       : {'REAL SendGrid' if config.USE_REAL_EMAIL else 'MOCK (terminal preview)'}")

    # Test send_outreach_emails with dummy data
    dummy_emails = [
        {
            "candidate_name":       "Arjun Mehta",
            "candidate_email":      "arjun@example.com",
            "subject":              "Your PyTorch + FastAPI work caught our eye, Arjun",
            "email_body":           "Hi Arjun, we came across your profile and were impressed by your 4 years building production ML pipelines with PyTorch and FastAPI. We think you'd be a great fit for our ML Engineer role at TechCorp AI. Reply YES to share your availability for a 20-min call.",
            "personalization_hooks": ["PyTorch experience", "FastAPI background", "4 years ML"],
        },
    ]
    print("\n── Testing send_outreach_emails() ──")
    send_outreach_emails(dummy_emails)
    print("\n✅ TEST PASSED — Engagement Agent ready")
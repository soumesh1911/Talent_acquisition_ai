import os
import requests
from dotenv import load_dotenv
from crewai import LLM

load_dotenv()

# ── Variables ─────────────────────────────────────────────────────────────────
HF_API_TOKEN        = os.getenv("HF_API_TOKEN", "")
HF_MODEL            = os.getenv("HF_MODEL", "Qwen/Qwen2.5-7B-Instruct")
COMPANY_NAME        = os.getenv("COMPANY_NAME", "TechCorp AI")
RECRUITER_EMAIL     = os.getenv("RECRUITER_EMAIL", "recruiter@company.com")
SENDGRID_API_KEY    = os.getenv("SENDGRID_API_KEY", "")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL", "")
GOOGLE_CREDENTIALS  = os.getenv("GOOGLE_CALENDAR_CREDENTIALS_FILE", "credentials.json")

# ── CrewAI LLM — use huggingface/ prefix, NO api_base override ───────────────
# Let LiteLLM handle routing automatically with just the token
crew_llm = LLM(
    model="huggingface/Qwen/Qwen2.5-7B-Instruct",
    api_key=HF_API_TOKEN,
    temperature=0.3,
    max_tokens=1024,
)


# Add this line near the top with other variables:
MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY", "")

# Replace the entire call_llm function with this:
def call_llm(prompt: str, max_tokens: int = 512) -> str:
    """HR Chat via Mistral direct API — free tier."""
    if not MISTRAL_API_KEY:
        return "Error: MISTRAL_API_KEY is not set in .env"

    headers = {
        "Authorization": "Bearer " + MISTRAL_API_KEY,
        "Content-Type":  "application/json",
    }
    payload = {
        "model": "mistral-small-latest",
        "messages": [
            {"role": "system", "content": "You are a helpful Talent Acquisition AI assistant for HR managers. Be concise and data-driven."},
            {"role": "user",   "content": prompt},
        ],
        "max_tokens":  max_tokens,
        "temperature": 0.3,
    }

    for attempt in range(3):
        try:
            response = requests.post(
                "https://api.mistral.ai/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=60,
            )
            if not response.text.strip():
                print("  ⚠️  Empty response on attempt " + str(attempt + 1))
                continue
            data = response.json()
            if "choices" in data:
                return data["choices"][0]["message"]["content"].strip()
            elif "message" in data:
                print("  ⚠️  LLM attempt " + str(attempt + 1) + "/3: " + str(data["message"])[:150])
        except Exception as e:
            print("  ⚠️  LLM attempt " + str(attempt + 1) + "/3 failed: " + str(e)[:100])
        if attempt < 2:
            import time
            time.sleep(3)

    return "Sorry, could not generate a response. Please try again."

# Flags
USE_REAL_EMAIL    = bool(SENDGRID_API_KEY and SENDGRID_API_KEY not in ("optional", ""))
USE_REAL_CALENDAR = bool(os.path.exists(GOOGLE_CREDENTIALS))


def validate():
    print("=== Configuration Status ===")
    print("Company Name  : " + COMPANY_NAME)
    print("HF Token Set  : " + ("Yes" if HF_API_TOKEN else "No"))
    print("Primary Model : " + HF_MODEL)
    print("Real Email    : " + ("Yes" if USE_REAL_EMAIL else "No"))
    print("Real Calendar : " + ("Yes" if USE_REAL_CALENDAR else "No"))
    print("============================")
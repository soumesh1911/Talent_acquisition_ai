# 🤖 Intelligent Talent Acquisition AI

> A multi-agent AI system that autonomously sources candidates, screens resumes, schedules interviews, and engages with potential candidates using conversational AI.

![Python](https://img.shields.io/badge/Python-3.10+-blue)
![CrewAI](https://img.shields.io/badge/CrewAI-Multi--Agent-purple)
![HuggingFace](https://img.shields.io/badge/HuggingFace-Qwen2.5-orange)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector--DB-yellow)

---

## 📌 Project Overview

This project implements an **Intelligent Talent Acquisition Assistant** powered by 5 autonomous AI agents running sequentially using the **CrewAI** framework and **HuggingFace Qwen2.5-7B-Instruct** as the LLM backbone.

HR managers submit a job description → 5 AI agents run automatically → candidates are sourced, screened, emailed, and interviews are scheduled — all without manual intervention.

---

## 🎯 Project Goal

> A group of AI agents will autonomously source candidates from job boards, social media, and internal databases. It will screen resumes, schedule interviews, and engage with potential candidates using conversational AI. The system will analyze job descriptions and match candidates based on skills, experience, and cultural fit.

---

## 🕸️ Multi-Agent Architecture

```
Job Description
      │
      ▼
┌─────────────────────┐
│  Agent 1            │
│  TA Manager         │  Parses JD → extracts skills, experience, location
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Agent 2            │  Searches:
│  Sourcing Agent     │  • ChromaDB (internal database)
└────────┬────────────┘  • GitHub API (social media)
         │               • Job Boards mock (LinkedIn/Indeed/Naukri)
         ▼
┌─────────────────────┐
│  Agent 3            │
│  Screening Agent    │  NLP scoring 1-10, filters below threshold
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Agent 4            │
│  Engagement Agent   │  Writes personalized outreach emails per candidate
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Agent 5            │
│  Scheduling Agent   │  Books interview slots, generates Meet links
└─────────────────────┘
         │
         ▼
   HR Dashboard + AI Chat
```

---

## 🧰 Tech Stack

| Component | Technology |
|---|---|
| Agent Framework | CrewAI (sequential pipeline) |
| LLM | HuggingFace Qwen/Qwen2.5-7B-Instruct |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 |
| Vector Database | ChromaDB (local persistent) |
| Backend API | FastAPI + Uvicorn |
| Frontend Dashboard | Streamlit |
| Email (mock) | SendGrid (optional) |
| Calendar (mock) | Google Calendar API (optional) |

---

## 👥 Agent Roles

### 🎯 Agent 1 — Talent Acquisition Manager
- Parses the job description using LLM
- Extracts: role title, required skills, experience, location, culture signals
- Returns structured JSON for downstream agents

### 🔍 Agent 2 — Sourcing Agent
- Searches **3 sources** simultaneously:
  - **Internal Database** — ChromaDB vector search on candidate profiles
  - **GitHub** — Real developer profiles via GitHub API (social media simulation)
  - **Job Boards** — LinkedIn / Indeed / Naukri simulation with realistic mock data
- Deduplicates and ranks by semantic match score

### 📋 Agent 3 — Screening Agent
- Uses NLP (LLM) to score each candidate 1–10
- Evaluates: technical skill match, years of experience, cultural fit
- Filters out candidates below threshold

### 💬 Agent 4 — Engagement Agent
- Writes personalized outreach emails for every shortlisted candidate
- References each candidate's specific skills by name
- Warm human tone, under 150 words per email

### 📅 Agent 5 — Scheduling Agent
- Books unique interview slots (no double-booking)
- Prefers morning slots (before 12:00)
- Generates Google Meet links for each interview

---

## 📁 Project Structure

```
talent-acquisition-ai/
├── agents/
│   ├── crew.py                  ← Crew orchestration + run_pipeline()
│   ├── ta_manager.py            ← Agent 1: JD Parser
│   ├── sourcing_agent.py        ← Agent 2: Multi-source Candidate Sourcer
│   ├── screening_agent.py       ← Agent 3: NLP Resume Screener
│   ├── engagement_agent.py      ← Agent 4: Email Writer
│   └── scheduling_agent.py      ← Agent 5: Interview Scheduler
├── backend/
│   └── api.py                   ← FastAPI: /run-pipeline, /pipeline-status, /hr-chat
├── database/
│   ├── chroma_setup.py          ← ChromaDB initialization + embedding
│   ├── github_sourcer.py        ← GitHub API sourcing
│   └── jobboard_sourcer.py      ← LinkedIn/Indeed/Naukri simulation
├── data/
│   └── sample_candidates.json   ← 10 candidate profiles
├── frontend/
│   └── app.py                   ← Streamlit dashboard (3 tabs)
├── config.py                    ← LLM config + API keys
├── run_all_agents.py            ← Terminal demo runner
├── requirements.txt
├── .env.example                 ← Environment variables template
└── .gitignore
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/mukesh123-hub/talent-acquisition-ai.git
cd talent-acquisition-ai
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables
```bash
cp .env.example .env
```

Open `.env` and fill in your keys:
```bash
HF_API_TOKEN=your_huggingface_token_here
HF_MODEL=Qwen/Qwen2.5-7B-Instruct
COMPANY_NAME=TechCorp AI
RECRUITER_EMAIL=recruiter@company.com
PYTHONIOENCODING=utf-8

# Optional — for real emails
SENDGRID_API_KEY=optional
SENDGRID_FROM_EMAIL=optional

# Optional — for real calendar
GOOGLE_CALENDAR_CREDENTIALS_FILE=credentials.json
```

Get your free HuggingFace token at: **huggingface.co/settings/tokens**

### 4. Initialize ChromaDB
```bash
python database/chroma_setup.py
```

---

## 🚀 Running the Project

### Option A — Full Dashboard (3 terminals)

```bash
# Terminal 1 — Start FastAPI backend
python backend/api.py
# → http://localhost:8000

# Terminal 2 — Start Streamlit dashboard
streamlit run frontend/app.py
# → http://localhost:8501

# Terminal 3 — Optional terminal demo
python run_all_agents.py
```

### Option B — Terminal Demo Only
```bash
python run_all_agents.py
```

---

## 🖥️ Dashboard Features

### Tab 1 — 📋 Submit Job
- Pre-filled sample job description
- Click **🚀 Run CrewAI Pipeline** to trigger all 5 agents
- Live step-by-step agent progress display
- Metric cards: Sourced / Screened / Shortlisted / Emails / Interviews

### Tab 2 — 📊 Pipeline Status
- Real-time pipeline results
- Colour-coded candidate cards (green ≥80, yellow ≥65, red below)
- Interview schedule with Google Meet links

### Tab 3 — 💬 HR Chat
- Conversational AI powered by Qwen2.5-7B
- Ask questions about pipeline results in natural language
- Quick suggestion buttons: pipeline summary, top candidate, next interview

---

## 🔌 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| GET | `/health` | Detailed system status |
| POST | `/run-pipeline` | Trigger full 5-agent pipeline |
| GET | `/pipeline-status` | Get last pipeline results |
| POST | `/hr-chat` | AI chat with pipeline context |

### Example API Call
```bash
curl -X POST http://localhost:8000/run-pipeline \
  -H "Content-Type: application/json" \
  -d '{"job_description": "Python ML Engineer 3+ years PyTorch FastAPI AWS Bangalore Remote"}'
```

---

## 📊 Sample Pipeline Output

```
========================================================
  📊 PIPELINE COMPLETE — 24.9s
========================================================
  Role             : Python ML Engineer
  Sourced          : 8 candidates (Internal DB + GitHub + Job Boards)
  Screened         : 3 candidates
  Shortlisted      : 2 candidates
  Emails sent      : 2
  Interviews booked: 2

  ⭐ Shortlisted candidates:
     • Priya Sharma — score: 7
     • Carlos Rivera — score: 7

  📅 Scheduled interviews:
     • Priya Sharma — 2026-03-20 09:00
     • Carlos Rivera — 2026-03-21 09:00
========================================================
```

---

## 🔮 Future Enhancements

- [ ] LinkedIn API integration (RapidAPI)
- [ ] Indeed / Naukri real API sourcing
- [ ] PDF resume upload and parsing
- [ ] Real SendGrid email delivery
- [ ] Google Calendar real integration
- [ ] Candidate ranking with RAG
- [ ] Deploy on Railway + Streamlit Cloud

---

## ⚠️ Important Notes

- Keep your `.env` file **local only** — never commit real API keys
- ChromaDB runs locally — re-run `python database/chroma_setup.py` after adding new candidates
- HuggingFace free tier has monthly credit limits — consider Mistral or Groq API as alternatives
- Social media sourcing (LinkedIn/Indeed) is currently **simulated** with realistic mock data

---

## 👨‍💻 Author

**Mukesh** — College Project  
GitHub: [@mukesh123-hub](https://github.com/mukesh123-hub)

---

## 📄 License

This project is for educational purposes as part of a college GenAI project.

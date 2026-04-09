"""
frontend/app.py — Streamlit Dashboard for Talent Acquisition AI
Run: streamlit run frontend/app.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import requests
import streamlit as st

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Talent Acquisition AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ── Dark theme CSS ────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .stApp { background-color: #0D1117; color: #C8D6F0; }
    .block-container { padding-top: 1.5rem; }

    /* Metric cards */
    [data-testid="metric-container"] {
        background: rgba(255,255,255,0.04);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 12px 16px;
    }
    [data-testid="stMetricValue"] { color: #FFD21E; font-size: 28px; }
    [data-testid="stMetricLabel"] { color: rgba(200,214,240,0.5); font-size: 12px; }

    /* Candidate cards */
    .cand-card {
        background: rgba(255,255,255,0.03);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        padding: 16px;
        margin-bottom: 10px;
    }
    .cand-card.green { border-left: 4px solid #00E696; }
    .cand-card.yellow { border-left: 4px solid #FFD21E; }
    .cand-card.red { border-left: 4px solid #FF5555; }

    /* Interview card */
    .interview-card {
        background: rgba(168,85,247,0.06);
        border: 1px solid rgba(168,85,247,0.2);
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 8px;
    }

    /* Step messages */
    .step-msg {
        background: rgba(0,180,255,0.06);
        border-left: 3px solid #00B4FF;
        border-radius: 4px;
        padding: 8px 14px;
        margin: 4px 0;
        font-size: 13px;
        color: #C8D6F0;
    }

    /* Chat bubbles */
    .chat-user {
        background: rgba(168,85,247,0.1);
        border-radius: 10px 10px 2px 10px;
        padding: 10px 14px;
        margin: 6px 0;
        text-align: right;
        color: #C8D6F0;
    }
    .chat-bot {
        background: rgba(255,255,255,0.04);
        border-radius: 10px 10px 10px 2px;
        padding: 10px 14px;
        margin: 6px 0;
        color: #C8D6F0;
    }

    /* Buttons */
    .stButton > button {
        background: rgba(168,85,247,0.15);
        border: 1px solid rgba(168,85,247,0.4);
        color: #A855F7;
        border-radius: 6px;
        font-weight: 600;
    }
    .stButton > button:hover {
        background: rgba(168,85,247,0.25);
        border-color: #A855F7;
    }

    /* Tab styling */
    .stTabs [data-baseweb="tab"] {
        color: rgba(200,214,240,0.45);
        font-size: 13px;
    }
    .stTabs [aria-selected="true"] {
        color: #FFD21E;
        border-bottom-color: #FFD21E;
    }

    /* Text area — fully visible input fix */
    .stTextArea textarea {
        background: #161B22 !important;
        border: 1px solid rgba(255,255,255,0.25) !important;
        color: #E6EDF3 !important;
        border-radius: 8px !important;
        font-size: 13px !important;
        line-height: 1.7 !important;
        caret-color: #FFD21E !important;
    }
    .stTextArea textarea:focus {
        border-color: #A855F7 !important;
        box-shadow: 0 0 0 2px rgba(168,85,247,0.3) !important;
        outline: none !important;
    }
    .stTextArea label, .stTextArea p {
        color: #C8D6F0 !important;
        font-size: 14px !important;
    }

    /* Text inputs */
    .stTextInput input {
        background: #161B22 !important;
        border: 1px solid rgba(255,255,255,0.2) !important;
        color: #E6EDF3 !important;
        border-radius: 6px !important;
    }

    /* Chat input box */
    .stChatInput textarea, [data-testid="stChatInput"] textarea {
        background: #161B22 !important;
        color: #E6EDF3 !important;
        border: 1px solid rgba(255,255,255,0.15) !important;
    }

    /* All labels */
    label { color: #C8D6F0 !important; }
    p { color: #C8D6F0; }
    h1, h2, h3 { color: #ffffff !important; }

    a { color: #00B4FF; }
    hr { border-color: rgba(255,255,255,0.06); }
</style>
""", unsafe_allow_html=True)

# ── Constants ─────────────────────────────────────────────────────────────────
API_BASE = "http://localhost:8000"

SAMPLE_JD = """Python ML Engineer — 3+ years experience
Location: Bangalore (Remote OK)
Required Skills: Python, PyTorch, FastAPI, AWS, Docker
Nice to Have: LangChain, MLflow, Kubernetes
Culture: Fast-moving startup, values ownership and impact.
The ideal candidate has shipped production ML systems and thrives in ambiguity."""

AGENT_STEPS = [
    ("🎯", "Agent 1 — TA Manager",   "Parsing job description with Mistral-7B..."),
    ("🔍", "Agent 2 — Sourcer",       "Searching ChromaDB with semantic embeddings..."),
    ("📋", "Agent 3 — Screener",      "Scoring resumes and shortlisting candidates..."),
    ("💬", "Agent 4 — Engager",       "Writing personalized outreach emails..."),
    ("📅", "Agent 5 — Scheduler",     "Booking interview slots..."),
]

# ── Session state init ────────────────────────────────────────────────────────
if "pipeline_result" not in st.session_state:
    st.session_state.pipeline_result = None
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "pipeline_ran" not in st.session_state:
    st.session_state.pipeline_ran = False

# ── Header ────────────────────────────────────────────────────────────────────
st.markdown("## 🤖 Talent Acquisition AI")
st.caption("🤗 HuggingFace Mistral-7B • 🕸️ CrewAI 5-Agent Sequential Crew • ⚡ ChromaDB Embeddings")
st.markdown("---")

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["📋 Submit Job", "📊 Pipeline Status", "💬 HR Chat"])


# ════════════════════════════════════════════════════════════════
# TAB 1 — Submit Job
# ════════════════════════════════════════════════════════════════
with tab1:
    st.markdown("### 📋 Submit a Job Description")
    st.markdown("Paste your JD below and run the full 5-agent CrewAI pipeline.")

    jd_input = st.text_area(
        "Job Description",
        value=SAMPLE_JD,
        height=200,
        label_visibility="collapsed",
    )

    col_btn, col_status = st.columns([1, 3])
    with col_btn:
        run_clicked = st.button("🚀 Run CrewAI Pipeline", use_container_width=True)

    if run_clicked:
        if not jd_input.strip():
            st.error("Please enter a job description first.")
        else:
            # Show animated agent steps
            st.markdown("#### 🕸️ Running CrewAI Pipeline...")
            step_placeholders = []
            for icon, name, desc in AGENT_STEPS:
                ph = st.empty()
                ph.markdown(
                    f'<div class="step-msg">⏳ {icon} <strong>{name}</strong> — {desc}</div>',
                    unsafe_allow_html=True,
                )
                step_placeholders.append((ph, icon, name, desc))

            overall = st.empty()
            overall.info("⏳ Pipeline running... this takes ~60 seconds with Mistral-7B")

            try:
                response = requests.post(
                    f"{API_BASE}/run-pipeline",
                    json={"job_description": jd_input},
                    timeout=300,
                )

                if response.status_code == 200:
                    data = response.json()
                    st.session_state.pipeline_result = data
                    st.session_state.pipeline_ran = True

                    # Update step messages to ✅
                    for ph, icon, name, desc in step_placeholders:
                        ph.markdown(
                            f'<div class="step-msg">✅ {icon} <strong>{name}</strong> — Done</div>',
                            unsafe_allow_html=True,
                        )

                    overall.success("✅ Pipeline complete!")

                    # Metric cards
                    st.markdown("#### 📊 Results")
                    m1, m2, m3, m4, m5 = st.columns(5)
                    m1.metric("🔍 Sourced",     data.get("sourced_count", 0))
                    m2.metric("📋 Screened",    data.get("screened_count", 0))
                    m3.metric("⭐ Shortlisted", data.get("shortlisted_count", 0))
                    m4.metric("📧 Emails Sent", data.get("emails_sent", 0))
                    m5.metric("📅 Interviews",  data.get("interviews_scheduled", 0))

                    st.info("👉 Switch to **📊 Pipeline Status** tab to see full results, or **💬 HR Chat** to ask questions.")

                else:
                    overall.error(f"❌ Pipeline failed: {response.text}")

            except requests.exceptions.ConnectionError:
                overall.error("❌ Cannot connect to backend. Run: `python backend/api.py` first.")
            except requests.exceptions.Timeout:
                overall.error("❌ Pipeline timed out. The LLM may be slow — try again.")
            except Exception as e:
                overall.error(f"❌ Error: {str(e)}")


# ════════════════════════════════════════════════════════════════
# TAB 2 — Pipeline Status
# ════════════════════════════════════════════════════════════════
with tab2:
    st.markdown("### 📊 Pipeline Status")

    refresh = st.button("🔄 Refresh Status")

    if refresh:
        try:
            resp = requests.get(f"{API_BASE}/pipeline-status", timeout=10)
            if resp.status_code == 200:
                data = resp.json()
                if data.get("status") != "no pipeline run yet":
                    st.session_state.pipeline_result = data
                    st.session_state.pipeline_ran = True
                else:
                    st.warning("No pipeline has been run yet. Go to Submit Job tab first.")
        except Exception as e:
            st.error(f"Cannot connect to backend: {e}")

    data = st.session_state.pipeline_result

    if not data:
        st.info("No pipeline results yet. Run a pipeline from the **📋 Submit Job** tab.")
    else:
        # Job title
        job_title = data.get("job_title", "Unknown Role")
        st.markdown(f"**Role:** {job_title}")
        skills = data.get("required_skills", [])
        if skills:
            st.markdown("**Skills:** " + " • ".join([f"`{s}`" for s in skills]))

        st.markdown("---")

        # Metrics row
        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("🔍 Sourced",     data.get("sourced_count", 0))
        m2.metric("📋 Screened",    data.get("screened_count", 0))
        m3.metric("⭐ Shortlisted", data.get("shortlisted_count", 0))
        m4.metric("📧 Emails",      data.get("emails_sent", 0))
        m5.metric("📅 Interviews",  data.get("interviews_scheduled", 0))

        st.markdown("---")

        # Shortlisted candidates
        shortlisted = data.get("shortlisted_candidates", [])
        if shortlisted:
            st.markdown(f"#### ⭐ Shortlisted Candidates ({len(shortlisted)})")
            for c in shortlisted:
                score = c.get("overall_fitment_score", c.get("match_score", 0))
                try:
                    score = float(score)
                except:
                    score = 0

                color = "green" if score >= 80 else "yellow" if score >= 65 else "red"
                matched  = c.get("matched_skills", [])
                missing  = c.get("missing_skills", [])
                summary  = c.get("recruiter_summary", "")
                name     = c.get("name", c.get("candidate_name", "Unknown"))
                email    = c.get("email", c.get("candidate_email", ""))
                exp      = c.get("experience_years", "")

                st.markdown(f"""
<div class="cand-card {color}">
    <strong style="color:#fff;font-size:15px">{name}</strong>
    &nbsp;&nbsp;<span style="color:#FFD21E;font-size:18px;font-weight:700">{score:.0f}</span>
    <span style="color:rgba(200,214,240,0.4);font-size:11px"> / 100</span>
    <br/>
    <span style="color:rgba(200,214,240,0.5);font-size:11px">{email}</span>
    {"&nbsp;•&nbsp;<span style='color:rgba(200,214,240,0.4);font-size:11px'>" + str(exp) + " yrs</span>" if exp else ""}
    <br/><br/>
    {"<span style='color:#00E696;font-size:11px'>✅ " + " • ".join(matched) + "</span><br/>" if matched else ""}
    {"<span style='color:#FF5555;font-size:11px'>❌ Missing: " + " • ".join(missing) + "</span><br/>" if missing else ""}
    {"<p style='color:rgba(200,214,240,0.6);font-size:12px;margin-top:8px'>" + summary + "</p>" if summary else ""}
</div>
""", unsafe_allow_html=True)
        else:
            st.info("No shortlisted candidates yet.")

        st.markdown("---")

        # Interview schedule
        interviews = data.get("interviews", [])
        if interviews:
            st.markdown(f"#### 📅 Scheduled Interviews ({len(interviews)})")
            for iv in interviews:
                name  = iv.get("candidate_name", "Unknown")
                date  = iv.get("date", "TBD")
                time  = iv.get("time", "TBD")
                link  = iv.get("meeting_link", "#")
                dur   = iv.get("duration_minutes", 30)
                st.markdown(f"""
<div class="interview-card">
    <strong style="color:#fff">{name}</strong><br/>
    <span style="color:rgba(200,214,240,0.5);font-size:12px">📅 {date} &nbsp;⏰ {time} &nbsp;⏱ {dur} min</span><br/>
    <a href="{link}" target="_blank">🔗 Join Meeting</a>
</div>
""", unsafe_allow_html=True)
        else:
            st.info("No interviews scheduled yet.")


# ════════════════════════════════════════════════════════════════
# TAB 3 — HR Chat
# ════════════════════════════════════════════════════════════════
with tab3:
    st.markdown("### 💬 HR Chat — Ask Anything About the Pipeline")
    st.caption("Powered by Mistral-7B with live pipeline context")

    # Quick suggestion buttons
    st.markdown("**Try asking:**")
    s1, s2, s3, s4 = st.columns(4)
    suggestion = None
    if s1.button("📊 Pipeline summary"):
        suggestion = "Give me a summary of the pipeline results"
    if s2.button("⭐ Top candidate"):
        suggestion = "Who is the top candidate and why?"
    if s3.button("📅 Next interview"):
        suggestion = "When is the next scheduled interview?"
    if s4.button("📧 Email status"):
        suggestion = "How many outreach emails were sent and to whom?"

    st.markdown("---")

    # Display chat history
    for turn in st.session_state.chat_history:
        if turn["role"] == "user":
            st.markdown(
                f'<div class="chat-user">👤 {turn["content"]}</div>',
                unsafe_allow_html=True,
            )
        else:
            st.markdown(
                f'<div class="chat-bot">🤖 {turn["content"]}</div>',
                unsafe_allow_html=True,
            )

    # Handle suggestion click
    if suggestion:
        user_msg = suggestion
        st.session_state.chat_history.append({"role": "user", "content": user_msg})
        try:
            resp = requests.post(
                f"{API_BASE}/hr-chat",
                json={"message": user_msg, "history": st.session_state.chat_history[-6:]},
                timeout=60,
            )
            if resp.status_code == 200:
                reply = resp.json().get("reply", "No response.")
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
            else:
                st.session_state.chat_history.append({"role": "assistant", "content": f"Error: {resp.text}"})
        except Exception as e:
            st.session_state.chat_history.append({"role": "assistant", "content": f"Cannot reach backend: {e}"})
        st.rerun()

    # Chat input
    user_input = st.chat_input("Ask about candidates, scores, interviews...")
    if user_input:
        st.session_state.chat_history.append({"role": "user", "content": user_input})
        try:
            resp = requests.post(
                f"{API_BASE}/hr-chat",
                json={"message": user_input, "history": st.session_state.chat_history[-6:]},
                timeout=60,
            )
            if resp.status_code == 200:
                reply = resp.json().get("reply", "No response.")
            else:
                reply = f"Backend error: {resp.text}"
        except requests.exceptions.ConnectionError:
            reply = "Cannot connect to backend. Make sure `python backend/api.py` is running."
        except Exception as e:
            reply = f"Error: {str(e)}"

        st.session_state.chat_history.append({"role": "assistant", "content": reply})
        st.rerun()

    # Clear chat button
    if st.session_state.chat_history:
        if st.button("🗑️ Clear chat"):
            st.session_state.chat_history = []
            st.rerun()
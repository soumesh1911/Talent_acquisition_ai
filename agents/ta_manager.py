from crewai import Agent, Task
import config

ta_agent = Agent(
    role="Talent Acquisition Manager",
    goal="Parse job descriptions and extract structured hiring criteria",
    backstory="You are an expert HR strategist who turns vague job descriptions into precise hiring specs. You always respond in valid JSON only.",
    llm=config.crew_llm,
    verbose=True
)

ta_task = Task(
    description="Parse this job description and return JSON with keys: role_title, required_skills (list), min_experience_years (int), location, remote_ok (bool), culture_signals (list). Job Description: {jd_text}",
    expected_output="Valid JSON object with extracted JD fields. No extra text.",
    agent=ta_agent
)

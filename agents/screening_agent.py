from crewai import Agent, Task
import config
from agents.sourcing_agent import sourcing_task

screening_agent = Agent(
    role="Technical Resume Screener",
    goal="Evaluate and score sourced candidate profiles against the job criteria.",
    backstory="You are a meticulous technical recruiter. You analyze candidates provided by the sourcer and score their fit for the role.",
    llm=config.crew_llm,
    verbose=True
)

screening_task = Task(
    description="Review the sourced candidates from the previous task. Score each from 1 to 10 based on how well they fit. Filter out anyone below 7.",
    expected_output="Valid JSON only, no extra text. JSON containing a list of 'screened_candidates', with their original info plus 'screening_score' and 'screening_reasoning'.",
    agent=screening_agent,
    context=[sourcing_task]
)

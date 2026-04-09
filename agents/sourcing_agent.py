from crewai import Agent, Task
from crewai.tools import tool
from sentence_transformers import SentenceTransformer
import json
import config
from agents.ta_manager import ta_task
from database.chroma_setup import get_collection

# Initialize embedder instance once (shared with chroma_setup internals)
embedder = SentenceTransformer("all-MiniLM-L6-v2")


def _search_candidates_impl(job_criteria_json: str) -> str:
    """
    Core search logic — plain callable so it can be invoked directly in tests
    or scripts without going through the CrewAI Tool wrapper.
    """
    criteria = json.loads(job_criteria_json)
    skills_text = " ".join(criteria.get("required_skills", []))
    query = f"{criteria.get('role_title', '')} {skills_text}"

    # Embed the query
    query_vec = embedder.encode(query).tolist()

    # Query ChromaDB
    collection = get_collection()
    results = collection.query(
        query_embeddings=[query_vec],
        n_results=8,
        include=["documents", "metadatas", "distances"],
    )

    # Build candidate list with cosine score
    candidates = []
    for i, meta in enumerate(results["metadatas"][0]):
        distance = results["distances"][0][i]
        score = round((1 - distance) * 100, 1)
        required = set(criteria.get("required_skills", []))
        candidate_skills = set(meta.get("skills", "").split(","))
        matched = list(required & candidate_skills)
        missing = list(required - candidate_skills)
        candidates.append(
            {
                **meta,
                "match_score": score,
                "matched_skills": matched,
                "missing_skills": missing,
            }
        )

    candidates.sort(key=lambda x: x["match_score"], reverse=True)
    return json.dumps(
        {"sourced_candidates": candidates[:6], "total_found": len(candidates)}
    )


@tool("Search Candidate Database")
def search_candidates(job_criteria_json: str) -> str:
    """Searches ChromaDB vector store for candidates matching job criteria"""
    try:
        return _search_candidates_impl(job_criteria_json)
    except Exception as e:
        return json.dumps({"error": str(e)})

sourcing_agent = Agent(
    role="Candidate Sourcer",
    goal="Find the best matching candidates for a given job using semantic search",
    backstory=(
        "You search internal databases and rank candidates by how well they match "
        "job requirements using AI-powered similarity scoring."
    ),
    llm=config.crew_llm,
    tools=[search_candidates],
    verbose=True,
)

sourcing_task = Task(
    description=(
        "Using the job criteria from the previous task output, search for matching "
        "candidates. Use your search tool to find top candidates."
    ),
    expected_output=(
        "Valid JSON only, no extra text. JSON with sourced_candidates list, "
        "each having id, name, email, match_score, matched_skills."
    ),
    agent=sourcing_agent,
    context=[ta_task],
)


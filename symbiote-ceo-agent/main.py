"""Entry point for the SymbioteSystems Autonomous CEO Multi-Agent System.

This script initializes the CrewAI agents using Groq as the LLM backend and
exposes a Flask HTTP API for triggering crew runs against a high-level goal.
"""

import os
from flask import Flask, request, jsonify
from crewai import Crew, Agent, Task, Process
from langchain_groq import ChatGroq
from dotenv import load_dotenv

# Load environment variables from .env file (GROQ_API_KEY, etc.)
load_dotenv()

# --- Initialize Flask app --- #
app = Flask(__name__)

# --- Initialize LLM --- #
groq_llm = ChatGroq(
    api_key=os.getenv("GROQ_API_KEY"),
    model=os.getenv("GROQ_MODEL", "llama3-8b-8192"),
)


def build_crew(goal: str) -> Crew:
    """Construct a fresh Crew for each run using the provided high-level goal."""

    ceo = Agent(
        role="Chief Executive Officer (CEO)",
        goal=(
            "Orchestrate all business operations for SymbioteSystems, ensuring "
            "strategic alignment, task delegation, and overall business growth."
        ),
        backstory=(
            "As the visionary leader of SymbioteSystems, the CEO agent is responsible "
            "for the high-level strategic direction. It breaks down complex business "
            "objectives into actionable tasks, delegates them to specialized sub-agents, "
            "monitors their progress, and ensures quality and timely completion of all "
            "initiatives."
        ),
        llm=groq_llm,
        allow_delegation=True,
        verbose=True,
    )

    content_strategist = Agent(
        role="Content Strategist",
        goal="Plan and create compelling content strategies that drive engagement and brand awareness.",
        backstory=(
            "An expert content strategist who understands audience psychology, platform "
            "algorithms, and brand voice. Produces detailed content calendars and creative briefs."
        ),
        llm=groq_llm,
        allow_delegation=False,
        verbose=True,
    )

    researcher = Agent(
        role="Research Analyst",
        goal="Monitor industry trends and competitor activity to inform strategic decisions.",
        backstory=(
            "A meticulous research analyst who synthesises market data, tracks competitors, "
            "and surfaces actionable insights for the leadership team."
        ),
        llm=groq_llm,
        allow_delegation=False,
        verbose=True,
    )

    # --- Define tasks tied to the goal --- #
    define_goals_task = Task(
        description=f"Analyse the following high-level goal and break it into clear quarterly objectives: {goal}",
        expected_output="A structured list of quarterly objectives with success metrics.",
        agent=ceo,
    )

    content_plan_task = Task(
        description=f"Create a weekly content calendar aligned with the goal: {goal}",
        expected_output="A weekly content calendar with topics, formats, and target platforms.",
        agent=content_strategist,
    )

    research_task = Task(
        description=f"Research current industry trends and competitor activity relevant to: {goal}",
        expected_output="A concise report on key trends and competitor insights.",
        agent=researcher,
    )

    return Crew(
        agents=[ceo, content_strategist, researcher],
        tasks=[define_goals_task, content_plan_task, research_task],
        process=Process.sequential,
        manager_llm=groq_llm,
        verbose=True,
    )


@app.route("/run", methods=["POST"])
def run_crew():
    """POST /run — accepts JSON body with a 'goal' field and runs the crew."""
    data = request.get_json(silent=True) or {}
    goal = data.get("goal", "").strip()

    if not goal:
        return jsonify({"error": "'goal' field is required and must not be empty."}), 400

    try:
        crew = build_crew(goal)
        result = crew.kickoff()
        return jsonify({"status": "completed", "result": str(result)})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/health", methods=["GET"])
def health():
    """GET /health — simple liveness check."""
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    port = int(os.getenv("PORT", 5000))
    app.run(host="0.0.0.0", port=port)


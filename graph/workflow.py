"""
LangGraph Workflow — The orchestration brain of the Travel AI Agent.

Workflow:
  User Request
       ↓
  Intent Extraction (parse query into TripInfo)
       ↓
  Missing Info Check
       ↓
  [conditional] → If missing info: ask user / If present: continue
       ↓
  Parallel Research Phase:
    ├── Destination Research
    ├── Flight Search
    ├── Hotel Search
    ├── Weather Lookup
    ├── Attractions Search
    └── Visa Check
       ↓
  Budget Analysis
       ↓
  Itinerary Generation
       ↓
  Final Plan Synthesis
       ↓
  Output

Key design decisions:
- PostgreSQL checkpointing is optional (in-memory if no DB URL)
- Conditional routing for missing information
- Graceful degradation at every node
- Each agent is independent and can fail without crashing the pipeline
"""

import os
import logging
import uuid
from typing import Literal

from langgraph.graph import StateGraph, START, END

from graph.state import TravelState
from agents.extraction import extraction_node
from agents.missing_info import missing_info_node
from agents.destination import destination_agent
from agents.flight import flight_agent
from agents.hotel import hotel_agent
from agents.weather import weather_agent
from agents.budget import budget_agent
from agents.visa import visa_agent
from agents.itinerary import itinerary_agent
from agents.final_planner import final_planner_agent

logger = logging.getLogger(__name__)

DATABASE_URL = os.getenv("DATABASE_URL", "")


def check_missing_info(state: TravelState) -> Literal["ask_user", "continue"]:
    """Route: if missing critical info → ask_user, otherwise → continue."""
    if state.get("needs_clarification", False):
        return "ask_user"
    return "continue"


def ask_user_node(state: TravelState) -> dict:
    """
    When critical information is missing, present the clarification
    to the user and stop the pipeline.
    """
    clarification = state.get("clarification_response", "")
    return {
        "messages": [],
        "final_plan": clarification,
    }


def build_travel_graph():
    """
    Build and compile the LangGraph travel planning workflow.
    Returns a compiled graph ready for invocation.
    """
    graph = StateGraph(TravelState)

    # --- Add nodes ---
    graph.add_node("extraction", extraction_node)
    graph.add_node("missing_info_check", missing_info_node)
    graph.add_node("ask_user", ask_user_node)

    # Research agents
    graph.add_node("destination_research", destination_agent)
    graph.add_node("flight_search", flight_agent)
    graph.add_node("hotel_search", hotel_agent)
    graph.add_node("weather_lookup", weather_agent)
    graph.add_node("visa_check", visa_agent)

    # Planning agents
    graph.add_node("budget_analysis", budget_agent)
    graph.add_node("itinerary_generation", itinerary_agent)
    graph.add_node("final_planning", final_planner_agent)

    # --- Build edges ---
    # Start → Extract
    graph.add_edge(START, "extraction")

    # Extract → Missing Info Check
    graph.add_edge("extraction", "missing_info_check")

    # Missing Info Check → conditional routing
    graph.add_conditional_edges(
        "missing_info_check",
        check_missing_info,
        {
            "ask_user": "ask_user",
            "continue": "destination_research",
        },
    )

    # Ask User → End (pipeline pauses, waiting for user input)
    graph.add_edge("ask_user", END)

    # Research phase: Destination feeds into all parallel agents
    graph.add_edge("destination_research", "flight_search")
    graph.add_edge("destination_research", "hotel_search")
    graph.add_edge("destination_research", "weather_lookup")
    graph.add_edge("destination_research", "visa_check")

    # All research agents feed into budget analysis
    graph.add_edge("flight_search", "budget_analysis")
    graph.add_edge("hotel_search", "budget_analysis")
    graph.add_edge("weather_lookup", "budget_analysis")
    graph.add_edge("visa_check", "budget_analysis")

    # Budget → Itinerary
    graph.add_edge("budget_analysis", "itinerary_generation")

    # Itinerary → Final Plan
    graph.add_edge("itinerary_generation", "final_planning")

    # Final Plan → End
    graph.add_edge("final_planning", END)

    # --- Compile ---
    compiled = graph.compile()

    logger.info("Travel planning graph compiled successfully.")
    return compiled


# Module-level compiled graph for easy import
try:
    travel_graph = build_travel_graph()
except Exception as e:
    logger.warning(f"Could not compile graph at import time: {e}")
    travel_graph = None


def get_app():
    """
    Get the compiled graph, optionally with PostgreSQL checkpointing.
    Falls back to in-memory if PostgreSQL is not configured.
    """
    if not DATABASE_URL:
        return travel_graph

    try:
        import psycopg
        from langgraph.checkpoint.postgres import PostgresSaver

        conn = psycopg.connect(DATABASE_URL)
        checkpointer = PostgresSaver(conn)
        checkpointer.setup()

        return travel_graph.compile(checkpointer=checkpointer)

    except Exception as e:
        logger.warning(f"PostgreSQL checkpointer unavailable ({e}). Using in-memory.")
        return travel_graph

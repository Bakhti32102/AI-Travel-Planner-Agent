"""
Destination Agent — Researches the destination city/country.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry
from tools.attractions import search_attractions
from tools.search import tavily_search_tool

logger = logging.getLogger(__name__)

DESTINATION_PROMPT = """You are a knowledgeable travel expert. Provide a comprehensive but concise destination overview for {destination}.

Research Data:
{research_data}

Attractions Data:
{attractions_data}

Provide:
1. **Overview** — Brief introduction (2-3 sentences)
2. **Best Time to Visit** — Seasonal guidance
3. **Language & Currency** — What to expect
4. **Culture Tips** — Key customs to know
5. **Getting Around** — Transportation options
6. **Safety** — Any important safety notes

Keep it concise and actionable. Use bullet points."""


def destination_agent(state: TravelState) -> dict:
    """Research the destination and provide useful travel information."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")

    if not destination:
        return {
            "destination_info": "No destination specified for research.",
        }

    logger.info(f"Researching destination: {destination}")

    research_data = tavily_search_tool(
        f"{destination} travel guide tips for tourists 2026", max_results=3
    )
    attractions_data = search_attractions(
        destination,
        interests=trip_info.get("activities"),
        trip_type=trip_info.get("trip_type", "general"),
    )

    llm_result = llm_invoke_with_retry([
        SystemMessage(
            content="You are an expert travel advisor. Provide accurate, helpful destination information."
        ),
        HumanMessage(
            content=DESTINATION_PROMPT.format(
                destination=destination,
                research_data=research_data[:2000],
                attractions_data=attractions_data[:2000],
            )
        ),
    ])
    if llm_result:
        destination_info = llm_result
    else:
        destination_info = attractions_data

    return {
        "destination_info": destination_info,
        "attractions_info": attractions_data,
    }

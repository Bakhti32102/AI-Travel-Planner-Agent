"""
Flight Agent — Searches for flight information and provides recommendations.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry
from tools.flight import search_flights

logger = logging.getLogger(__name__)

FLIGHT_PROMPT = """You are a travel flight expert. Based on flight data and user requirements, provide helpful guidance.

User Query: {query}
Origin: {origin}
Destination: {destination}
Travelers: {travelers}
Budget: {budget}

Flight Data:
{flight_data}

Provide:
1. **Recommended Route** — Best airports
2. **Airlines** — Suggested airlines
3. **Timing** — Best time to book, typical duration
4. **Price Guidance** — General expectations (clearly estimates)
5. **Booking Tips** — How to find best deals

Do NOT make up specific prices. Label all price info as estimates."""


def flight_agent(state: TravelState) -> dict:
    """Search for flights and generate flight recommendations."""
    trip_info = state.get("trip_info", {})
    query = state.get("user_query", "")
    origin = trip_info.get("origin", "")
    destination = trip_info.get("destination", "")
    travelers = trip_info.get("num_travelers", 1)
    budget = trip_info.get("budget")

    logger.info(f"Searching flights: {origin} -> {destination}")

    flight_data = search_flights(
        origin=origin or "not specified",
        destination=destination or "not specified",
        departure_date=trip_info.get("departure_date"),
        passengers=travelers,
    )

    llm_result = llm_invoke_with_retry([
        SystemMessage(content="You are an expert flight advisor."),
        HumanMessage(
            content=FLIGHT_PROMPT.format(
                query=query,
                origin=origin or "not specified",
                destination=destination or "not specified",
                travelers=travelers,
                budget=f"${budget}" if budget else "not specified",
                flight_data=flight_data[:2000],
            )
        ),
    ])
    if llm_result:
        flight_results = llm_result
    else:
        flight_results = flight_data

    return {
        "flight_results": flight_results,
    }

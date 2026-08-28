"""
Hotel Agent — Searches for accommodation options and provides recommendations.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry
from tools.hotel import search_hotels

logger = logging.getLogger(__name__)

HOTEL_PROMPT = """You are a hotel and accommodation expert. Provide helpful recommendations.

User Query: {query}
Destination: {destination}
Duration: {duration} nights
Budget: {budget}
Travel Style: {travel_style}
Travelers: {travelers}

Hotel Data:
{hotel_data}

Provide:
1. **Top Areas to Stay** — Best neighborhoods
2. **Hotel Recommendations** — 3-5 options at different price points
3. **Booking Tips** — How to get best rates
4. **Budget Allocation** — Suggested hotel budget

All prices are estimates. Do not claim live availability."""


def hotel_agent(state: TravelState) -> dict:
    """Search for hotels and generate accommodation recommendations."""
    trip_info = state.get("trip_info", {})
    query = state.get("user_query", "")
    destination = trip_info.get("destination", "")
    duration = trip_info.get("duration_days", 7)
    budget = trip_info.get("budget")
    travel_style = trip_info.get("travel_style", "mid-range")
    travelers = trip_info.get("num_travelers", 1)

    # Ensure numeric types
    try:
        duration = int(float(str(duration).replace(",", "").strip())) if duration else 7
    except (ValueError, TypeError):
        duration = 7
    try:
        budget = float(str(budget).replace(",", "").replace("$", "").strip()) if budget else None
    except (ValueError, TypeError):
        budget = None
    try:
        travelers = int(float(str(travelers).strip())) if travelers else 1
    except (ValueError, TypeError):
        travelers = 1

    logger.info(f"Searching hotels in: {destination}")

    hotel_data = search_hotels(
        destination=destination,
        budget=budget,
        num_nights=duration,
        hotel_type=travel_style or "mid-range",
    )

    llm_result = llm_invoke_with_retry([
        SystemMessage(
            content="You are an expert hotel advisor. Provide practical, budget-conscious recommendations."
        ),
        HumanMessage(
            content=HOTEL_PROMPT.format(
                query=query,
                destination=destination,
                duration=duration,
                budget=f"${budget}" if budget else "not specified",
                travel_style=travel_style or "mid-range",
                travelers=travelers,
                hotel_data=hotel_data[:2000],
            )
        ),
    ])
    if llm_result:
        hotel_results = llm_result
    else:
        hotel_results = hotel_data

    return {
        "hotel_results": hotel_results,
    }

"""
Missing Info Agent — Detects missing critical information and asks follow-up questions.

Only flags information that is TRULY needed for the specific query type.
Does not ask unnecessary questions.
"""

import logging
from graph.state import TravelState

logger = logging.getLogger(__name__)


def missing_info_node(state: TravelState) -> dict:
    """
    Check if critical information is missing.

    Only asks for info that is essential for the query type:
    - Visa queries: only need destination
    - Weather queries: only need destination
    - Trip planning: need destination; other info is helpful but not critical
    """
    trip_info = state.get("trip_info", {})
    query = state.get("user_query", "").lower()

    destination = trip_info.get("destination")
    origin = trip_info.get("origin")
    duration = trip_info.get("duration_days")
    budget = trip_info.get("budget")

    # Determine query intent
    is_visa_query = any(w in query for w in ["visa", "passport", "document", "entry requirement"])
    is_weather_query = any(w in query for w in ["weather", "climate", "temperature", "rain", "pack"])
    is_planning_query = any(w in query for w in [
        "plan", "trip", "travel", "visit", "itinerary", "vacation",
        "holiday", "journey",
    ])
    is_general_question = any(w in query for w in [
        "what is", "tell me", "describe", "explain", "how to",
        "where should", "recommend", "suggest",
    ])

    # --- Always need destination for most queries ---
    if not destination:
        # For general questions, no destination is fine (agent can still help)
        if is_general_question or is_weather_query or is_visa_query:
            # These might be questions about a specific place
            pass  # Proceed without destination

        elif is_planning_query:
            return {
                "missing_fields": ["destination"],
                "needs_clarification": True,
                "clarification_response": (
                    "I'd love to help you plan a trip! Could you tell me:\n"
                    "- **Where** would you like to go?\n\n"
                    "The more details you provide (origin, budget, dates, duration), "
                    "the better I can tailor your plan!"
                ),
            }
        else:
            # Unknown intent, but try to proceed anyway
            pass

    # --- For planning queries: ask about origin if missing (only if planning trip) ---
    if is_planning_query and not origin and destination:
        # Only ask origin for trip planning, not for weather/visa/general
        # And only if the query seems to be about actual travel (not just questions)
        has_travel_intent = any(w in query for w in [
            "from", "fly", "flight", "travel", "budget", "$",
        ])
        if has_travel_intent and not duration and not budget:
            # Very little info - ask for essentials
            return {
                "missing_fields": ["origin", "duration_days", "budget"],
                "needs_clarification": True,
                "clarification_response": (
                    f"Great choice — {destination} is amazing! To create the best plan, "
                    "could you share a bit more?\n"
                    "- Where are you traveling **from**?\n"
                    "- How many **days**?\n"
                    "- What's your **budget**?\n\n"
                    "Or just say **'use defaults'** for a general plan!"
                ),
            }

    # --- Enough info to proceed ---
    # Collect truly missing but not critical fields
    missing = []
    if not origin:
        missing.append("origin")
    if not duration:
        missing.append("duration_days")
    if not budget:
        missing.append("budget")

    logger.info(f"Missing info check: destination={destination}, missing={missing}")

    return {
        "missing_fields": missing,
        "needs_clarification": False,
        "clarification_response": "",
    }

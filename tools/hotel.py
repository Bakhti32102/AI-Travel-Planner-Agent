"""
Hotel Search Tool — Find accommodation recommendations.

Uses web search for hotel research.
Provides planning-level recommendations with clear estimates.
"""

import os
from typing import Optional


def search_hotels(
    destination: str,
    budget: Optional[float] = None,
    num_nights: int = 1,
    hotel_type: str = "mid-range",
    preferences: str = "",
) -> str:
    """
    Search for hotels in a destination.

    Returns hotel recommendations based on available data sources.
    Uses Tavily web search when available, falls back to general guidance.
    """
    # Try Tavily web search first
    tavily_result = _search_hotels_web(destination, budget, num_nights)
    if "Web search unavailable" not in tavily_result and "Web search failed" not in tavily_result:
        return tavily_result

    # Fallback to knowledge-based recommendations
    return _estimate_hotels(destination, budget, num_nights, hotel_type)


def _search_hotels_web(destination: str, budget: Optional[float], num_nights: int) -> str:
    """Use Tavily to search for hotel information."""
    try:
        from tools.search import tavily_search_tool

        budget_str = f" under ${budget}" if budget else ""
        query = f"best hotels in {destination}{budget_str} for {num_nights} nights booking"

        result = tavily_search_tool(query, max_results=3)
        if "Web search unavailable" in result or "not available" in result:
            return "Web search unavailable"

        return (
            f"Hotel Search Results for {destination}:\n\n"
            f"{result}\n\n"
            f"[Note: Verify prices and availability directly with booking sites]"
        )
    except Exception:
        return "Web search unavailable"


def _estimate_hotels(
    destination: str,
    budget: Optional[float],
    num_nights: int,
    hotel_type: str,
) -> str:
    """
    Knowledge-based hotel recommendations.
    Clearly labeled as estimates, NOT live availability or pricing.
    """
    hotel_tiers = {
        "budget": {
            "range": "$20-60/night",
            "types": "Hostels, guesthouses, budget chains",
            "examples": "Hostels, Airbnb private rooms, budget hotels",
        },
        "mid-range": {
            "range": "$60-150/night",
            "types": "3-4 star hotels, boutique hotels",
            "examples": "Hilton Garden Inn, Holiday Inn, local boutiques",
        },
        "luxury": {
            "range": "$150-400+/night",
            "types": "5 star hotels, resorts, luxury suites",
            "examples": "Marriott, Four Seasons, Ritz-Carlton",
        },
    }

    tier = hotel_tiers.get(hotel_type, hotel_tiers["mid-range"])

    result = (
        f"Hotel Recommendations for {destination}:\n\n"
        f"  ⚠️  These are planning-level estimates, NOT live availability.\n\n"
        f"  Accommodation Type: {hotel_type.title()}\n"
        f"  Typical Price Range: {tier['range']}\n"
        f"  Property Types: {tier['types']}\n"
        f"  Examples: {tier['examples']}\n"
        f"  Number of Nights: {num_nights}\n"
    )

    if budget:
        nightly_budget = budget / max(num_nights, 1)
        result += f"  Your Nightly Budget: ~${nightly_budget:.0f}/night\n"

    result += (
        f"\n  Booking Tips:\n"
        f"  - Book directly with hotels for best cancellation policies\n"
        f"  - Compare prices on Booking.com, Hotels.com, and Expedia\n"
        f"  - Consider location relative to attractions and transit\n"
        f"  - Check for breakfast inclusion and Wi-Fi\n\n"
        f"  [Note: For live pricing and availability, check booking.com or hotels.com]"
    )

    return result

"""
Budget Agent — Calculates detailed budget breakdown for the trip.
"""

import logging

from graph.state import TravelState
from tools.budget import calculate_budget

logger = logging.getLogger(__name__)


def budget_agent(state: TravelState) -> dict:
    """Calculate a comprehensive budget breakdown."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")
    duration = trip_info.get("duration_days")

    # Ensure duration is numeric
    try:
        if duration is not None:
            duration = int(float(str(duration).replace(",", "").strip()))
    except (ValueError, TypeError):
        duration = None

    if not destination or not duration:
        return {
            "budget_analysis": (
                f"Budget analysis for {destination or 'unknown destination'}:\n\n"
                f"  Cannot calculate budget breakdown without trip duration.\n"
                f"  Please specify the number of days for an accurate estimate."
            )
        }

    logger.info(f"Calculating budget for: {destination}")

    budget_analysis = calculate_budget(
        destination=destination,
        duration_days=duration,
        num_travelers=trip_info.get("num_travelers", 1),
        total_budget=trip_info.get("budget"),
        travel_style=trip_info.get("travel_style") or "mid-range",
        origin=trip_info.get("origin", ""),
    )

    return {"budget_analysis": budget_analysis}

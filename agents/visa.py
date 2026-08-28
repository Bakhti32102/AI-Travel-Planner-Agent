"""
Visa Agent — Checks visa and travel requirements for the destination.
"""

import logging

from graph.state import TravelState
from tools.visa import check_visa_requirements

logger = logging.getLogger(__name__)


def visa_agent(state: TravelState) -> dict:
    """Check visa and travel requirements."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")
    origin = trip_info.get("origin", "")

    if not destination:
        return {"visa_info": "No destination specified for visa check."}

    logger.info(f"Checking visa: {origin} -> {destination}")

    visa_info = check_visa_requirements(
        nationality=origin or "unknown",
        destination=destination,
    )

    return {"visa_info": visa_info}

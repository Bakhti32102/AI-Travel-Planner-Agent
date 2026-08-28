"""
Budget Planning Tool — Calculate and breakdown trip costs.

Provides realistic budget estimates based on destination, duration, and travel style.
All figures are clearly labeled as estimates.
"""

from typing import Optional


# Average daily cost estimates by destination category (USD)
DESTINATION_COSTS = {
    "thailand": {"budget": 35, "mid": 70, "luxury": 150},
    "vietnam": {"budget": 25, "mid": 55, "luxury": 120},
    "bali": {"budget": 30, "mid": 65, "luxury": 140},
    "malaysia": {"budget": 30, "mid": 60, "luxury": 130},
    "cambodia": {"budget": 20, "mid": 50, "luxury": 100},
    "dubai": {"budget": 80, "mid": 180, "luxury": 400},
    "istanbul": {"budget": 35, "mid": 80, "luxury": 200},
    "turkey": {"budget": 35, "mid": 80, "luxury": 200},
    "paris": {"budget": 80, "mid": 160, "luxury": 350},
    "london": {"budget": 90, "mid": 180, "luxury": 400},
    "rome": {"budget": 70, "mid": 140, "luxury": 300},
    "barcelona": {"budget": 65, "mid": 130, "luxury": 280},
    "berlin": {"budget": 60, "mid": 120, "luxury": 250},
    "amsterdam": {"budget": 80, "mid": 160, "luxury": 350},
    "tokyo": {"budget": 60, "mid": 130, "luxury": 300},
    "japan": {"budget": 60, "mid": 130, "luxury": 300},
    "seoul": {"budget": 50, "mid": 110, "luxury": 250},
    "new york": {"budget": 100, "mid": 220, "luxury": 500},
    "los angeles": {"budget": 80, "mid": 180, "luxury": 400},
    "mexico city": {"budget": 30, "mid": 70, "luxury": 160},
    "india": {"budget": 20, "mid": 50, "luxury": 120},
    "lahore": {"budget": 15, "mid": 40, "luxury": 100},
    "karachi": {"budget": 15, "mid": 40, "luxury": 100},
    "cairo": {"budget": 25, "mid": 60, "luxury": 140},
    "cape town": {"budget": 45, "mid": 100, "luxury": 230},
}

FLIGHT_ESTIMATES = {
    "istanbul": (350, 600),
    "dubai": (200, 450),
    "paris": (450, 800),
    "london": (500, 900),
    "tokyo": (550, 1000),
    "bangkok": (400, 700),
    "bali": (500, 900),
    "malaysia": (350, 650),
    "rome": (450, 800),
    "new york": (600, 1100),
}


def calculate_budget(
    destination: str,
    duration_days: int,
    num_travelers: int = 1,
    total_budget: Optional[float] = None,
    travel_style: str = "mid-range",
    origin: str = "",
) -> str:
    """Calculate a detailed budget breakdown for a trip."""
    # Handle None/missing duration
    if not duration_days:
        return (
            f"Budget estimation for {destination}:\n\n"
            f"  Trip duration not specified — cannot calculate budget breakdown.\n"
            f"  Please specify the number of days for an accurate estimate.\n"
            f"  [Note: All budget figures would be estimates, not live prices.]"
        )

    # Ensure numeric types throughout
    try:
        duration_days = int(float(str(duration_days).replace(",", "").strip()))
    except (ValueError, TypeError):
        duration_days = 1

    try:
        num_travelers = int(float(str(num_travelers).replace(",", "").strip())) if num_travelers else 1
    except (ValueError, TypeError):
        num_travelers = 1

    try:
        total_budget = float(str(total_budget).replace(",", "").replace("$", "").strip()) if total_budget else None
    except (ValueError, TypeError):
        total_budget = None
    dest_lower = destination.lower()

    costs = None
    for key in DESTINATION_COSTS:
        if key in dest_lower:
            costs = DESTINATION_COSTS[key]
            break

    if costs is None:
        costs = {"budget": 40, "mid": 90, "luxury": 200}

    style = travel_style.lower().replace("-", "").replace(" ", "")
    if "budget" in style or "cheap" in style:
        daily_cost = costs["budget"]
        style_label = "Budget"
    elif "luxury" in style or "high" in style or "premium" in style:
        daily_cost = costs["luxury"]
        style_label = "Luxury"
    else:
        daily_cost = costs["mid"]
        style_label = "Mid-Range"

    hotel_per_night = daily_cost * 0.40
    food_per_day = daily_cost * 0.25
    activities_per_day = daily_cost * 0.15
    transport_per_day = daily_cost * 0.10
    misc_per_day = daily_cost * 0.10

    hotel_total = hotel_per_night * duration_days
    food_total = food_per_day * duration_days
    activities_total = activities_per_day * duration_days
    transport_total = transport_per_day * duration_days
    misc_total = misc_per_day * duration_days

    flight_total = 0
    flight_note = ""
    if origin:
        for key, (low, high) in FLIGHT_ESTIMATES.items():
            if key in dest_lower:
                flight_total = (low + high) / 2
                flight_note = f"  Estimated from {origin}: ${low}-${high} round-trip"
                break
        if not flight_note:
            flight_total = 450
            flight_note = "  Estimated: $300-$600 round-trip (check flight booking sites)"
    else:
        flight_note = "  Origin not specified — estimate unavailable"

    daily_total_pp = hotel_per_night + food_per_day + activities_per_day + transport_per_day + misc_per_day
    ground_total = daily_total_pp * duration_days * num_travelers
    flight_total_all = flight_total * num_travelers
    grand_total = ground_total + flight_total_all

    result = (
        f"{'='*55}\n"
        f"  BUDGET ESTIMATE — {destination.upper()}\n"
        f"  {style_label} Travel · {duration_days} Days · {num_travelers} Traveler(s)\n"
        f"{'='*55}\n\n"
        f"  ALL FIGURES BELOW ARE ESTIMATES, NOT LIVE PRICES.\n\n"
        f"  {'—'*45}\n"
        f"  COST BREAKDOWN (per traveler)\n"
        f"  {'—'*45}\n\n"
    )

    if flight_total > 0:
        result += f"  Flights (round-trip):     ${flight_total:.0f}\n"
        result += f"     {flight_note}\n\n"
    else:
        result += f"  Flights:                   Unknown (specify origin for estimate)\n\n"

    result += (
        f"  Hotel ({duration_days} nights):     ${hotel_total:.0f}\n"
        f"     (${hotel_per_night:.0f}/night)\n\n"
        f"  Food ({duration_days} days):        ${food_total:.0f}\n"
        f"     (${food_per_day:.0f}/day)\n\n"
        f"  Activities ({duration_days} days):    ${activities_total:.0f}\n"
        f"     (${activities_per_day:.0f}/day)\n\n"
        f"  Local Transport ({duration_days} days): ${transport_total:.0f}\n"
        f"     (${transport_per_day:.0f}/day)\n\n"
        f"  Miscellaneous ({duration_days} days):  ${misc_total:.0f}\n"
        f"     (${misc_per_day:.0f}/day)\n\n"
        f"  {'—'*45}\n"
    )

    result += f"  ESTIMATED TOTAL:            ${grand_total:.0f}\n"

    if num_travelers > 1:
        result += f"     (${grand_total / num_travelers:.0f} per person)\n"

    if total_budget:
        result += f"\n  Your Budget: ${total_budget:.0f}\n"
        diff = total_budget - grand_total
        if diff > 0:
            result += f"     Budget surplus: ${diff:.0f}\n"
        elif diff < 0:
            result += f"     Budget shortfall: ${abs(diff):.0f}\n"
        else:
            result += f"     Budget matches estimate perfectly.\n"

    result += (
        f"\n  {'—'*45}\n"
        f"  IMPORTANT NOTES\n"
        f"  {'—'*45}\n"
        f"  - These are planning estimates based on average costs.\n"
        f"  - Actual costs vary by season, booking time, and availability.\n"
        f"  - Flights are the most variable — book early for best prices.\n"
        f"  - Taxis/rideshares can add up — consider public transit.\n"
        f"  - Budget extra for emergencies and souvenirs.\n"
        f"{'='*55}"
    )

    return result

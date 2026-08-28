"""
Final Planner Agent — Synthesizes all research into a cohesive travel plan.

Uses LLM when available, falls back to template-based synthesis from all tool data.
Preserves itinerary day numbers exactly as provided.
"""

import logging
from datetime import datetime

from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry

logger = logging.getLogger(__name__)

FINAL_PLAN_PROMPT = """You are an expert travel planner presenting a final travel plan to a traveler.
Combine ALL the following information into a single, well-organized, and engaging travel plan.

USER REQUEST: {user_query}

TRIP DETAILS:
- From: {origin} | To: {destination}
- Duration: {duration} days | Travelers: {travelers}
- Budget: {budget}

DESTINATION OVERVIEW:
{destination_info}

FLIGHT RECOMMENDATIONS:
{flight_results}

HOTEL RECOMMENDATIONS:
{hotel_results}

WEATHER OUTLOOK:
{weather_results}

VISA REQUIREMENTS:
{visa_info}

BUDGET SUMMARY:
{budget_analysis}

DAY-BY-DAY ITINERARY (YOU MUST PRESERVE THIS EXACTLY):
{itinerary}

CRITICAL RULES:
1. You MUST preserve ALL day numbers from the itinerary above EXACTLY as they are.
2. Do NOT create new day numbers. Do NOT modify day numbers.
3. Do NOT merge, skip, or add any days.
4. If the itinerary shows Day 1 through Day {duration}, your output must also show Day 1 through Day {duration}.
5. You may improve descriptions and add details, but day numbering must stay identical.

Create a FINAL TRAVEL PLAN that:
1. Opens with an exciting trip summary
2. Presents essential quick-reference info
3. Highlights the TOP 5 must-do experiences
4. Summarizes flights and hotels briefly
5. Includes the itinerary (reference the detailed version)
6. Provides budget summary with breakdown
7. Lists practical destination-specific tips
8. Ends with important reminders (visa, insurance, packing)
9. Includes a "Before You Go" checklist

Make it exciting, practical, well-organized. Like a premium travel guide.
Do NOT repeat all raw data — synthesize the best information."""


def _generate_fallback_plan(state: TravelState) -> str:
    """
    Generate a template-based final travel plan from all available tool data.
    Used when LLM is unavailable.
    """
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "your destination")
    origin = trip_info.get("origin", "not specified")
    duration = trip_info.get("duration_days") or 5
    budget = trip_info.get("budget")
    num_travelers = trip_info.get("num_travelers", 1)
    travel_style = trip_info.get("travel_style") or "mid-range"

    dest_info = state.get("destination_info", "")
    flights = state.get("flight_results", "")
    hotels = state.get("hotel_results", "")
    weather = state.get("weather_results", "")
    visa = state.get("visa_info", "")
    budget_info = state.get("budget_analysis", "")
    itinerary = state.get("itinerary", "")

    lines = []
    lines.append(f"{'🌍'*3} TRAVEL PLAN: {destination.upper()} {'🌍'*3}")
    lines.append("")
    lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    lines.append(f"{'='*60}")
    lines.append("")

    # Trip summary
    lines.append("📋 TRIP SUMMARY")
    lines.append("─"*40)
    lines.append(f"  Destination:  {destination}")
    if origin:
        lines.append(f"  From:         {origin}")
    lines.append(f"  Duration:     {duration} days")
    lines.append(f"  Travelers:    {num_travelers}")
    lines.append(f"  Budget:       {'$' + str(int(budget)) if budget else 'Not specified'}")
    lines.append(f"  Style:        {travel_style.title()}")
    lines.append("")

    # Destination overview
    if dest_info:
        lines.append("🏛️ DESTINATION OVERVIEW")
        lines.append("─"*40)
        lines.append(dest_info[:2000])
        lines.append("")

    # Weather
    if weather:
        lines.append("🌤️ WEATHER")
        lines.append("─"*40)
        lines.append(weather[:1000])
        lines.append("")

    # Flights
    if flights:
        lines.append("✈️ FLIGHTS")
        lines.append("─"*40)
        lines.append(flights[:1000])
        lines.append("")

    # Hotels
    if hotels:
        lines.append("🏨 ACCOMMODATION")
        lines.append("─"*40)
        lines.append(hotels[:1000])
        lines.append("")

    # Budget
    if budget_info:
        lines.append("💰 BUDGET BREAKDOWN")
        lines.append("─"*40)
        lines.append(budget_info[:1500])
        lines.append("")

    # Visa
    if visa:
        lines.append("📄 VISA & TRAVEL REQUIREMENTS")
        lines.append("─"*40)
        lines.append(visa[:1000])
        lines.append("")

    # Itinerary — preserve exactly as generated
    if itinerary:
        lines.append("📅 DAY-BY-DAY ITINERARY")
        lines.append("─"*40)
        lines.append(itinerary[:3000])
        lines.append("")

    # Before you go checklist
    lines.append("✅ BEFORE YOU GO CHECKLIST")
    lines.append("─"*40)
    lines.append("  □ Passport valid for 6+ months")
    lines.append("  □ Visa confirmed (if required)")
    lines.append("  □ Travel insurance purchased")
    lines.append("  □ Flights booked")
    lines.append("  □ Hotel reserved")
    lines.append("  □ Copies of documents saved digitally")
    lines.append("  □ Bank notified of travel dates")
    lines.append("  □ Emergency contacts shared")
    lines.append("  □ Packing list prepared")
    lines.append("  □ Offline maps downloaded")
    lines.append("")

    lines.append("="*60)
    lines.append("")
    lines.append("[Note: This plan was generated using template-based synthesis.")
    lines.append(" For a personalized, AI-generated plan, set a valid GROQ_API_KEY")
    lines.append(" in .env and restart the application.]")

    return "\n".join(lines)


def final_planner_agent(state: TravelState) -> dict:
    """Create the final, comprehensive travel plan. Preserves itinerary day numbers."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")

    logger.info(f"Creating final plan for: {destination}")

    # Get the validated itinerary — this is the authoritative source
    validated_itinerary = state.get("itinerary", "Not available")

    llm_result = llm_invoke_with_retry([
            SystemMessage(
                content="You are a world-class travel planner presenting a premium travel plan."
            ),
            HumanMessage(
                content=FINAL_PLAN_PROMPT.format(
                    user_query=state.get("user_query", ""),
                    origin=trip_info.get("origin", "not specified"),
                    destination=destination,
                    duration=trip_info.get("duration_days", 7),
                    travelers=trip_info.get("num_travelers", 1),
                    budget=f"${trip_info.get('budget')}" if trip_info.get("budget") else "not specified",
                    destination_info=state.get("destination_info", "Not available")[:1500],
                    flight_results=state.get("flight_results", "Not available")[:1000],
                    hotel_results=state.get("hotel_results", "Not available")[:1000],
                    weather_results=state.get("weather_results", "Not available")[:1000],
                    visa_info=state.get("visa_info", "Not available")[:1000],
                    budget_analysis=state.get("budget_analysis", "Not available")[:1000],
                    itinerary=validated_itinerary[:3000],
                )
            ),
        ])
    if llm_result:
        # Post-process: verify the LLM didn't corrupt day numbers
        final_plan = _protect_itinerary_days(llm_result, validated_itinerary, destination)
    else:
        final_plan = _generate_fallback_plan(state)

    return {
        "final_plan": final_plan,
        "messages": [HumanMessage(content=final_plan)],
    }


def _protect_itinerary_days(llm_plan: str, validated_itinerary: str, destination: str) -> str:
    """
    Ensure the final plan preserves correct itinerary day numbers.
    If the LLM corrupted day numbers, replace the itinerary section
    with the validated version.
    """
    import re

    # Extract day numbers from the validated itinerary
    validated_days = set(int(m) for m in re.findall(r"DAY\s+(\d+)", validated_itinerary, re.IGNORECASE))

    if not validated_days:
        return llm_plan

    max_day = max(validated_days)

    # Extract day numbers from LLM plan
    llm_days = [int(m) for m in re.findall(r"DAY\s+(\d+)", llm_plan, re.IGNORECASE)]

    # Check if LLM introduced invalid day numbers
    has_invalid = any(d < 1 or d > max_day for d in llm_days)
    has_duplicates = len(llm_days) != len(set(llm_days))
    has_missing = not all(d in set(llm_days) for d in range(1, max_day + 1))

    if has_invalid or has_duplicates or has_missing:
        logger.warning(
            f"LLM corrupted itinerary day numbers ({llm_days}), "
            f"falling back to template plan"
        )
        # Build a safe plan that preserves the validated itinerary
        trip_info = {}  # We don't need full trip_info for the fallback
        # Use a minimal approach: extract the plan structure but inject validated itinerary
        plan_lines = llm_plan.split("\n")
        new_lines = []
        skip_itinerary = False
        in_itinerary = False

        for line in plan_lines:
            # Detect itinerary section start
            if re.match(r"^\s*(📅|DAY-BY-DAY|Itinerary)", line, re.IGNORECASE):
                in_itinerary = True
                skip_itinerary = True
                # Write validated itinerary instead
                new_lines.append("📅 DAY-BY-DAY ITINERARY")
                new_lines.append("─" * 40)
                new_lines.append(validated_itinerary)
                new_lines.append("")
                continue

            # Detect next section after itinerary
            if skip_itinerary and re.match(r"^\s*(✅|BEFORE|PRACTICAL|CHECKLIST|TIPS|IMPORTANT)", line, re.IGNORECASE):
                skip_itinerary = False
                in_itinerary = False

            if not skip_itinerary:
                new_lines.append(line)

        return "\n".join(new_lines)

    return llm_plan

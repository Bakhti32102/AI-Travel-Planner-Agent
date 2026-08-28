"""
Itinerary Agent — Generates a structured day-by-day travel itinerary.

Day numbers are ALWAYS controlled by the program (1 through N).
The LLM may generate content, but never controls day numbering.
Validation ensures exactly N days with correct numbering.
"""

import logging
import re
from typing import List, Dict, Optional

from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry

logger = logging.getLogger(__name__)


# ── Itinerary generation templates by destination type ──

DESTINATION_THEMES = {
    "jeddah": {
        "landmarks": [
            "Al-Balad (Historic District)", "Jeddah Corniche", "King Fahd Fountain",
            "Jeddah Waterfront", "Al-Rawnaq Mall", "Naseef House",
            "Jeddah Sculpture Museum", "Red Sea Mall", "Floating Mosque",
            "King Abdulaziz International Airport area",
        ],
        "foods": [
            "Saudi Kabsa", "Mandi rice", "Shawarma", "Falafel",
            "Hummus", "Fresh seafood at the Corniche", "Arabic coffee & dates",
            "Luqaimat (sweet dumplings)", "Jareesh", "Saleeg",
        ],
        "neighborhoods": [
            "Al-Balad", "Al-Hamra", "Al-Rawda", "Corniche area",
            "Al-Andalus", "Shati District",
        ],
        "activities": [
            "Walking tour of Al-Balad", "Snorkeling at the Red Sea",
            "Visit Jeddah Sculpture Museum", "Shopping at Gold Souq",
            "Sunset at the Corniche", "Dhow boat ride",
            "Visit Naseef House", "Explore Floating Mosque",
            "Red Sea diving excursion", "Traditional Saudi cooking class",
            "Visit King Fahd Fountain viewpoint", "Day trip to Al-Ula or Taif",
        ],
    },
    "default": {
        "landmarks": [
            "City center", "Historic district", "Main market/bazaar",
            "Waterfront/promenade", "Central park", "Museum district",
        ],
        "foods": [
            "Local cuisine restaurant", "Street food market", "Traditional cafe",
            "Breakfast spot", "Rooftop dining", "Seafood restaurant",
        ],
        "neighborhoods": [
            "Old town", "Downtown", "Cultural quarter",
            "Market district", "Riverside area",
        ],
        "activities": [
            "Walking tour", "Museum visit", "Market exploration",
            "Local cooking experience", "Sunset viewpoint",
            "Cultural show", "Boat ride", "Shopping district",
        ],
    },
}


def _get_theme(destination: str) -> dict:
    """Get destination-specific theme data."""
    dest_lower = destination.lower()
    for key, theme in DESTINATION_THEMES.items():
        if key in dest_lower:
            return theme
    return DESTINATION_THEMES["default"]


def _generate_structured_itinerary(state: TravelState) -> List[Dict]:
    """
    Generate a structured itinerary with PROGRAM-CONTROLLED day numbers.
    Each day has: day (int), title, morning, afternoon, evening, meals.
    """
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "your destination")
    origin = trip_info.get("origin", "your origin")
    duration = trip_info.get("duration_days") or 5
    num_travelers = trip_info.get("num_travelers", 1)

    theme = _get_theme(destination)
    landmarks = theme["landmarks"]
    foods = theme["foods"]
    neighborhoods = theme["neighborhoods"]
    activities = theme["activities"]

    itinerary = []

    for day_num in range(1, duration + 1):
        entry = {"day": day_num}

        if day_num == 1:
            # Arrival day
            entry["title"] = "Arrival & First Impressions"
            entry["morning"] = (
                f"Arrive at {destination}"
                + (f" (flight from {origin})" if origin else "")
                + ". Transfer to hotel and check in. Freshen up and rest."
            )
            entry["afternoon"] = (
                f"Gentle exploration of {neighborhoods[0]}. "
                f"Find a local restaurant for lunch. Try {foods[0]}."
            )
            entry["evening"] = (
                f"Evening stroll along {neighborhoods[1] if len(neighborhoods) > 1 else neighborhoods[0]}. "
                f"Dinner at a local restaurant. Try {foods[1] if len(foods) > 1 else foods[0]}."
            )
            entry["meals"] = f"Lunch: {foods[0]} | Dinner: {foods[1] if len(foods) > 1 else foods[0]}"

        elif day_num == duration:
            # Departure day
            entry["title"] = "Departure Day"
            entry["morning"] = (
                "Final packing and checkout. "
                + (f"Last-minute visit to {landmarks[-1]}. " if landmarks else "")
                + "Grab a final meal."
            )
            entry["afternoon"] = "Transfer to airport. Depart from destination."
            entry["evening"] = ""
            entry["meals"] = f"Breakfast: {foods[0]} | Lunch: {foods[-1]}"

        else:
            # Middle days — rotate through landmarks and activities
            idx = day_num - 2  # 0-based for middle days
            lm1 = landmarks[idx % len(landmarks)]
            lm2 = landmarks[(idx + 1) % len(landmarks)]
            act1 = activities[idx % len(activities)]
            act2 = activities[(idx + 1) % len(activities)]
            nb = neighborhoods[idx % len(neighborhoods)]
            food_morning = foods[idx % len(foods)]
            food_evening = foods[(idx + 1) % len(foods)]

            entry["title"] = f"Exploring {destination}"
            entry["morning"] = (
                f"Visit {lm1}. Enjoy a traditional breakfast at a local spot. "
                f"Morning activity: {act1}."
            )
            entry["afternoon"] = (
                f"Explore {lm2}. "
                f"Lunch: {food_morning}. "
                f"Afternoon: {act2}."
            )
            entry["evening"] = (
                f"Evening in {nb}. Dinner at a local restaurant. "
                f"Try {food_evening}."
            )
            entry["meals"] = (
                f"Breakfast: local spot | Lunch: {food_morning} | Dinner: {food_evening}"
            )

        itinerary.append(entry)

    return itinerary


def _validate_itinerary(itinerary: List[Dict], duration: int) -> bool:
    """
    Validate that itinerary has exactly N days with correct numbering.
    Returns True if valid, False otherwise.
    """
    if not itinerary:
        return False

    if len(itinerary) != duration:
        logger.warning(
            f"Itinerary validation failed: expected {duration} days, got {len(itinerary)}"
        )
        return False

    expected_days = list(range(1, duration + 1))
    actual_days = [entry.get("day") for entry in itinerary]

    if actual_days != expected_days:
        logger.warning(
            f"Itinerary validation failed: day numbers {actual_days} != expected {expected_days}"
        )
        return False

    return True


def _format_itinerary_text(itinerary: List[Dict], destination: str, duration: int) -> str:
    """Format structured itinerary into readable text."""
    lines = []
    lines.append(f"📅 Day-by-Day Itinerary: {destination}")
    lines.append(f"Duration: {duration} days")
    lines.append("")

    for entry in itinerary:
        day = entry["day"]
        title = entry.get("title", "")
        lines.append(f"{'─' * 50}")
        lines.append(f"DAY {day} — {title}")
        lines.append("")
        lines.append(f"  🌅 Morning:")
        for sentence in entry.get("morning", "").split(". "):
            sentence = sentence.strip()
            if sentence:
                lines.append(f"    • {sentence.rstrip('.')}.")
        lines.append("")
        lines.append(f"  ☀️ Afternoon:")
        for sentence in entry.get("afternoon", "").split(". "):
            sentence = sentence.strip()
            if sentence:
                lines.append(f"    • {sentence.rstrip('.')}.")
        if entry.get("evening"):
            lines.append("")
            lines.append(f"  🌙 Evening:")
            for sentence in entry.get("evening", "").split(". "):
                sentence = sentence.strip()
                if sentence:
                    lines.append(f"    • {sentence.rstrip('.')}.")
        lines.append("")

    lines.append(f"{'─' * 50}")
    lines.append("PRACTICAL TIPS")
    lines.append(f"{'─' * 50}")
    lines.append("  • Carry local currency for small vendors")
    lines.append("  • Keep a copy of important documents")
    lines.append("  • Stay hydrated and wear comfortable shoes")
    lines.append("  • Use public transport where available")
    lines.append("  • Download offline maps before you go")
    lines.append(f"{'─' * 50}")

    return "\n".join(lines)


def _enhance_itinerary_with_llm(
    structured_itinerary: List[Dict], state: TravelState
) -> Optional[List[Dict]]:
    """
    Use LLM to enhance the CONTENT of each day, but keep day numbers fixed.
    Returns enhanced itinerary or None if LLM fails.
    """
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")
    duration = trip_info.get("duration_days") or 5

    # Build prompt with structured data
    itinerary_text = ""
    for entry in structured_itinerary:
        itinerary_text += (
            f"Day {entry['day']}: {entry.get('title', '')}\n"
            f"  Morning: {entry.get('morning', '')}\n"
            f"  Afternoon: {entry.get('afternoon', '')}\n"
            f"  Evening: {entry.get('evening', '')}\n\n"
        )

    prompt = f"""You are a travel planner. Enhance the CONTENT of this {duration}-day itinerary for {destination}.

IMPORTANT RULES:
- You MUST keep EXACTLY {duration} days.
- Day numbers MUST be 1, 2, 3, ... {duration} — in order.
- Do NOT add, remove, or merge any days.
- Do NOT change the day numbers.
- Only improve the descriptions and add specific details.

Current itinerary:
{itinerary_text}

Return the enhanced itinerary in this EXACT format for EACH day:

Day <number> - <title>
Morning: <activities>
Afternoon: <activities>
Evening: <activities>

Keep it to {duration} days only. Do NOT go beyond Day {duration}."""

    result = llm_invoke_with_retry([
        SystemMessage(
            content="You are a travel planner. You must output exactly the number of days requested."
        ),
        HumanMessage(content=prompt),
    ])

    if not result:
        return None

    # Parse LLM response back into structured format
    enhanced = _parse_llm_itinerary(result, duration)
    if enhanced and _validate_itinerary(enhanced, duration):
        return enhanced

    logger.warning("LLM-enhanced itinerary failed validation, using original")
    return None


def _parse_llm_itinerary(text: str, expected_duration: int) -> Optional[List[Dict]]:
    """Parse LLM-generated itinerary text back into structured format."""
    entries = []

    # Split by "Day <number>" pattern
    day_pattern = re.compile(r"^Day\s+(\d+)\s*[-–—]\s*(.*)$", re.MULTILINE | re.IGNORECASE)
    matches = list(day_pattern.finditer(text))

    if not matches:
        return None

    for i, match in enumerate(matches):
        day_num = int(match.group(1))
        title = match.group(2).strip()

        # Extract content until next day or end
        start = match.end()
        end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
        block = text[start:end]

        morning = ""
        afternoon = ""
        evening = ""

        morning_match = re.search(r"Morning:\s*(.+?)(?=Afternoon:|$)", block, re.IGNORECASE | re.DOTALL)
        afternoon_match = re.search(r"Afternoon:\s*(.+?)(?=Evening:|$)", block, re.IGNORECASE | re.DOTALL)
        evening_match = re.search(r"Evening:\s*(.+?)$", block, re.IGNORECASE | re.DOTALL)

        if morning_match:
            morning = morning_match.group(1).strip()
        if afternoon_match:
            afternoon = afternoon_match.group(1).strip()
        if evening_match:
            evening = evening_match.group(1).strip()

        entries.append({
            "day": day_num,
            "title": title,
            "morning": morning,
            "afternoon": afternoon,
            "evening": evening,
        })

    if len(entries) != expected_duration:
        return None

    return entries


def itinerary_agent(state: TravelState) -> dict:
    """Generate a complete day-by-day itinerary with program-controlled day numbers."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")
    duration = trip_info.get("duration_days") or 5

    # Ensure duration is a proper int
    try:
        duration = int(float(str(duration)))
    except (ValueError, TypeError):
        duration = 5

    logger.info(f"Generating itinerary: {destination} ({duration} days)")

    # Step 1: Generate structured itinerary with program-controlled day numbers
    structured = _generate_structured_itinerary(state)

    # Step 2: Validate
    if not _validate_itinerary(structured, duration):
        logger.error("Base itinerary generation failed validation")
        return {"itinerary": f"Error: Could not generate valid {duration}-day itinerary."}

    # Step 3: Try to enhance with LLM (content only, day numbers stay fixed)
    enhanced = _enhance_itinerary_with_llm(structured, state)
    if enhanced:
        structured = enhanced

    # Step 4: Final validation
    if not _validate_itinerary(structured, duration):
        logger.warning("Enhanced itinerary failed validation, using base")
        # Regenerate base
        structured = _generate_structured_itinerary(state)

    # Step 5: Format to text
    itinerary_text = _format_itinerary_text(structured, destination, duration)

    return {"itinerary": itinerary_text}

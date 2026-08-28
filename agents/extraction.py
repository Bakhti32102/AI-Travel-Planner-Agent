"""
Extraction Agent — Parses user natural language query into structured TripInfo.
"""

import re
import json
import logging

from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import (
    get_llm,
    llm_invoke_with_retry,
    parse_duration,
    parse_budget,
    parse_num_travelers,
)

logger = logging.getLogger(__name__)

EXTRACTION_PROMPT = """You are a travel request parser. Extract structured information from the user's travel query.

Return a JSON object with these fields (use null for missing info):
{{
    "origin": "city or country the user is traveling FROM",
    "destination": "city or country the user is traveling TO",
    "departure_date": "departure date if mentioned (YYYY-MM-DD or natural language)",
    "return_date": "return date if mentioned",
    "duration_days": "number of days for the trip",
    "num_travelers": "number of people traveling",
    "budget": "total budget amount as a number (in USD)",
    "currency": "currency if mentioned",
    "hotel_preference": "hotel type preference (budget/mid-range/luxury)",
    "travel_style": "travel style (budget/mid-range/luxury/backpacking)",
    "trip_type": "solo/couple/family/group",
    "food_preferences": "food preferences if mentioned",
    "activities": ["list of specific activities mentioned"],
    "special_requests": "any other special requirements"
}}

User Query: {query}

Return ONLY valid JSON. Do not include any explanation."""


def _clean_name(name: str) -> str:
    """Clean up extracted place names."""
    name = name.strip().title()
    name = re.sub(r'\s+(For|With|Under|In|On|And|The|A|An|Do|Is|Are|It|Should|Will|Need|Can|What|How|Where|When|Why|My|I)\s*$', '', name).strip()
    name = re.sub(r'^(The|A|An|And|Or|But)\s+', '', name).strip()
    if len(name) < 2 or name.lower() in ("the", "a", "an", "and", "or", "but"):
        return None
    return name


def _regex_extract_origin_destination(query: str):
    """Regex-based extraction of origin and destination."""
    origin = None
    destination = None
    query_lower = query.lower()

    # Pattern 1: "from X to Y"
    for pattern in [
        r"from\s+([A-Za-z\s]+?)\s+to\s+([A-Za-z\s]+?)(?:\s+for|\s+with|\s+under|\s+\(|\.|,|\?|$)",
        r"travel(?:ling)?\s+(?:from|in)\s+([A-Za-z\s]+?)\s+to\s+([A-Za-z\s]+?)(?:\s+for|\s+with|\s+under|$)",
    ]:
        match = re.search(pattern, query_lower)
        if match:
            o = _clean_name(match.group(1))
            d = _clean_name(match.group(2))
            if o and d:
                origin = o
                destination = d
                break

    # Pattern 2: "from X" for origin
    if not origin:
        match = re.search(r"from\s+([A-Za-z\s]+?)(?:\s+to|\s+for|\s+with|\s+under|\.|,|\?|$)", query_lower)
        if match:
            o = _clean_name(match.group(1))
            if o and len(o) > 2:
                origin = o

    # Pattern 3: Destination
    if not destination:
        for pattern in [
            r"(?:to|visit|visiting|trip\s+to|travel\s+to|go\s+to|going\s+to|in)\s+([A-Za-z\s]+?)(?:\s+for|\s+with|\s+under|\s+\(|\.|,|\?|$)",
            r"visa\s+(?:for|to|in)\s+([A-Za-z\s]+?)(?:\s*\?|$)",
            r"weather\s+(?:in|at|for)\s+([A-Za-z\s]+?)(?:\s*\?|$)",
            r"(?:trip|travel|vacation|holiday)\s+(?:to|in)\s+([A-Za-z\s]+?)(?:\s+for|\s+with|\s+under|$)",
        ]:
            match = re.search(pattern, query_lower)
            if match:
                d = _clean_name(match.group(1))
                if d:
                    destination = d
                    break

    return origin, destination


def _regex_extract_travel_style(query: str):
    query_lower = query.lower()
    if "cheap" in query_lower or "budget" in query_lower or "backpacking" in query_lower:
        return "budget"
    if "luxury" in query_lower or "premium" in query_lower or "five star" in query_lower:
        return "luxury"
    return None


def _regex_extract_trip_type(query: str):
    query_lower = query.lower()
    if "family" in query_lower:
        return "family"
    if "couple" in query_lower or "honeymoon" in query_lower:
        return "couple"
    if "solo" in query_lower:
        return "solo"
    if "group" in query_lower or "friends" in query_lower:
        return "group"
    return None


def extraction_node(state: TravelState) -> dict:
    """Extract structured trip information from the user's query."""
    query = state["user_query"]
    logger.info(f"Extracting trip info from: {query[:100]}...")

    origin_regex, dest_regex = _regex_extract_origin_destination(query)

    trip_info = {
        "origin": origin_regex,
        "destination": dest_regex,
        "departure_date": None,
        "return_date": None,
        "duration_days": parse_duration(query),
        "num_travelers": parse_num_travelers(query),
        "budget": parse_budget(query),
        "currency": "USD",
        "hotel_preference": None,
        "travel_style": _regex_extract_travel_style(query),
        "trip_type": _regex_extract_trip_type(query),
        "food_preferences": None,
        "activities": [],
        "special_requests": None,
    }

    # LLM-based extraction
    content = llm_invoke_with_retry([
        SystemMessage(content="You are a precise travel request parser. Return only valid JSON."),
        HumanMessage(content=EXTRACTION_PROMPT.format(query=query)),
    ])
    if content:
        try:
            content = content.strip()
            if content.startswith("```"):
                content = content.split("```")[1]
                if content.startswith("json"):
                    content = content[4:]
                content = content.strip()
            extracted = json.loads(content)
            for key in trip_info:
                if key in extracted and extracted[key] is not None:
                    trip_info[key] = extracted[key]
        except Exception as e:
            logger.warning(f"LLM extraction failed, using regex results: {e}")

    # --- Normalize numeric fields ---
    # The LLM may return strings like "15" or "$1500".
    # Ensure consistent types throughout the pipeline.
    try:
        if trip_info["duration_days"] is not None:
            trip_info["duration_days"] = int(float(str(trip_info["duration_days"]).replace(",", "").strip("$ ")))
    except (ValueError, TypeError):
        trip_info["duration_days"] = None

    try:
        if trip_info["budget"] is not None:
            trip_info["budget"] = float(str(trip_info["budget"]).replace(",", "").replace("$", "").replace("USD", "").replace("usd", "").strip())
    except (ValueError, TypeError):
        trip_info["budget"] = None

    try:
        if trip_info["num_travelers"] is not None:
            trip_info["num_travelers"] = int(float(str(trip_info["num_travelers"]).strip()))
    except (ValueError, TypeError):
        trip_info["num_travelers"] = 1

    if trip_info["duration_days"] and trip_info["duration_days"] < 1:
        trip_info["duration_days"] = 1

    if trip_info["num_travelers"] and trip_info["num_travelers"] < 1:
        trip_info["num_travelers"] = 1

    logger.info(f"Extracted: dest={trip_info['destination']}, origin={trip_info['origin']}, "
                f"days={trip_info['duration_days']}, budget=${trip_info['budget']}")

    return {"trip_info": trip_info}

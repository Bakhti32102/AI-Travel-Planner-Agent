"""
Utility Helpers — Shared functions for the Travel AI Agent.

Includes LLM initialization, output generation, and common operations.
"""

import os
import logging
from datetime import datetime
from typing import Optional

from dotenv import load_dotenv

load_dotenv(override=True)

logger = logging.getLogger(__name__)

# --- LLM Initialization ---

_llm_instance = None
_llm_available = None  # None = unknown, True/False = checked


def is_llm_available() -> bool:
    """Check if the LLM is available and working. Caches result."""
    global _llm_available
    if _llm_available is not None:
        return _llm_available
    try:
        llm = get_llm()
        llm.invoke("Say OK")
        _llm_available = True
    except Exception:
        _llm_available = False
    return _llm_available


def get_llm():
    """
    Get the configured LLM instance.
    Supports Groq (default) and OpenAI providers.
    """
    global _llm_instance
    if _llm_instance is not None:
        return _llm_instance

    provider = os.getenv("LLM_PROVIDER", "groq").lower()
    model = os.getenv("LLM_MODEL", "allam-2-7b")

    if provider == "openai":
        try:
            from langchain_openai import ChatOpenAI
            _llm_instance = ChatOpenAI(model=model)
            logger.info(f"LLM initialized: OpenAI/{model}")
        except Exception as e:
            logger.warning(f"OpenAI init failed: {e}. Trying Groq...")
            _llm_instance = _init_groq(model)
    else:
        _llm_instance = _init_groq(model)

    return _llm_instance


def llm_invoke_with_retry(messages, max_retries=3, base_delay=12):
    """Invoke LLM with retry on rate limits. Returns content string or None."""
    import time
    llm = get_llm()
    for attempt in range(max_retries):
        try:
            response = llm.invoke(messages)
            return response.content
        except Exception as e:
            error_str = str(e)
            if '429' in error_str or 'rate_limit' in error_str.lower():
                delay = base_delay * (attempt + 1)
                logger.warning(f"Rate limited (attempt {attempt+1}/{max_retries}), waiting {delay}s...")
                time.sleep(delay)
            else:
                logger.warning(f"LLM error (non-retryable): {e}")
                return None
    logger.warning(f"LLM failed after {max_retries} retries")
    return None


def _init_groq(model: str):
    """Initialize Groq LLM."""
    try:
        from langchain_groq import ChatGroq
        llm = ChatGroq(model=model)
        logger.info(f"LLM initialized: Groq/{model}")
        return llm
    except Exception as e:
        logger.error(f"Groq LLM init failed: {e}")
        raise RuntimeError(
            f"Cannot initialize LLM. Check your GROQ_API_KEY in .env.\n"
            f"Error: {e}"
        )


# --- Date & Duration Helpers ---

def parse_duration(query: str) -> Optional[int]:
    """Extract trip duration in days from a natural language query."""
    import re

    patterns = [
        r"(\d+)\s*(?:day|days)",
        r"for\s+(\d+)\s*day",
        r"(\d+)\s*-\s*day",
    ]
    for pattern in patterns:
        match = re.search(pattern, query.lower())
        if match:
            return int(match.group(1))
    return None


def parse_budget(query: str) -> Optional[float]:
    """Extract budget amount from a natural language query."""
    import re

    patterns = [
        r"\$\s*(\d[\d,]*(?:\.\d+)?)",
        r"budget\s*(?:of|is|:)?\s*\$?\s*(\d[\d,]*(?:\.\d+)?)",
        r"(\d[\d,]*(?:\.\d+)?)\s*(?:dollars|usd|us\$)",
        r"(?:dollars|usd|us\$)\s*(\d[\d,]*(?:\.\d+)?)",
        r"under\s*\$?\s*(\d[\d,]*(?:\.\d+)?)",
    ]
    for pattern in patterns:
        match = re.search(pattern, query.lower())
        if match:
            val = match.group(1).replace(",", "")
            return float(val)
    return None


def parse_num_travelers(query: str) -> int:
    """Extract number of travelers from a natural language query."""
    import re

    patterns = [
        r"(\d+)\s*(?:people|persons?|travelers?|pax|adults?|guests?)",
        r"(?:for|with)\s*(\d+)\s*(?:of\s+)?(?:us|them)",
        r"(?:party|group)\s*(?:of)?\s*(\d+)",
    ]
    for pattern in patterns:
        match = re.search(pattern, query.lower())
        if match:
            return int(match.group(1))
    return 1


# --- File Output Helpers ---

def save_travel_plan(
    query: str,
    plan_content: str,
    output_dir: str = "output",
) -> str:
    """
    Save the generated travel plan to a Markdown file.
    Returns the path to the saved file.
    """
    os.makedirs(output_dir, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"travel_plan_{timestamp}.md"
    filepath = os.path.join(output_dir, filename)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(plan_content)

    logger.info(f"Travel plan saved to: {filepath}")
    return filepath


def format_travel_plan_markdown(
    query: str,
    trip_info: dict,
    destination_info: str,
    flight_results: str,
    hotel_results: str,
    weather_results: str,
    attractions_info: str,
    visa_info: str,
    budget_analysis: str,
    itinerary: str,
    final_plan: str,
) -> str:
    """Format all results into a complete Markdown travel plan."""
    dest = trip_info.get("destination", "N/A")
    origin = trip_info.get("origin", "N/A")
    duration = trip_info.get("duration_days", "N/A")
    budget = trip_info.get("budget", "N/A")
    travelers = trip_info.get("num_travelers", 1)

    md = f"""# 🌍 Travel Plan — {dest}

**Generated:** {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
**Query:** {query}

---

## 📋 Trip Summary

| Field | Value |
|-------|-------|
| Origin | {origin} |
| Destination | {dest} |
| Duration | {duration} days |
| Travelers | {travelers} |
| Budget | {"$" + str(budget) if budget and budget != "N/A" else "Not specified"} |

---

## 🏛️ Destination Information

{destination_info or "_No destination information available._"}

---

## ✈️ Flight Information

{flight_results or "_No flight data available._"}

---

## 🏨 Hotel Information

{hotel_results or "_No hotel data available._"}

---

## 🌤️ Weather

{weather_results or "_No weather data available._"}

---

## 🎯 Attractions & Things to Do

{attractions_info or "_No attraction data available._"}

---

## 📄 Visa & Travel Requirements

{visa_info or "_No visa information available._"}

---

## 💰 Budget Breakdown

{budget_analysis or "_No budget analysis available._"}

---

## 🗓️ Day-by-Day Itinerary

{itinerary or "_No itinerary generated._"}

---

## 📝 Final Travel Plan

{final_plan or "_No final plan available._"}

---

*This travel plan was generated by the AI Travel Agent.*
*All estimates are approximate — verify with official sources before booking.*
"""
    return md


def extract_destination_from_query(query: str) -> str:
    """Extract destination city/country from a natural language query using LLM."""
    from langchain_core.messages import HumanMessage, SystemMessage

    llm = get_llm()
    prompt = f"""Extract the destination city or country from this travel query.
Return ONLY the destination name (e.g., "Istanbul", "Dubai", "Paris").
If no destination is clear, return "UNKNOWN".

Query: {query}"""

    response = llm.invoke([
        SystemMessage(content="You are a travel query parser. Extract destination names."),
        HumanMessage(content=prompt),
    ])
    return response.content.strip().replace('"', "").replace("'", "")

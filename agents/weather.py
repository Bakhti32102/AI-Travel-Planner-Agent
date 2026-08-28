"""
Weather Agent — Fetches weather data and provides packing/clothing advice.
"""

import logging
from langchain_core.messages import HumanMessage, SystemMessage

from graph.state import TravelState
from utils.helpers import get_llm, llm_invoke_with_retry
from tools.weather import get_weather, get_forecast

logger = logging.getLogger(__name__)

WEATHER_PROMPT = """You are a travel weather advisor. Provide practical weather guidance for a traveler.

Destination: {destination}
Current Weather:
{current_weather}

Forecast:
{forecast}
Trip Dates: {dates}
Duration: {duration} days

Provide:
1. **Weather Overview** — What to expect
2. **Packing Recommendations** — What clothes to bring
3. **Best/Worst Times to Visit**
4. **Weather Tips** — umbrella, sunscreen, etc.
5. **Weather Impact on Plans** — How it affects outdoor activities"""


def weather_agent(state: TravelState) -> dict:
    """Fetch weather data and provide weather guidance."""
    trip_info = state.get("trip_info", {})
    destination = trip_info.get("destination", "")

    if not destination:
        return {"weather_results": "No destination specified for weather lookup."}

    logger.info(f"Fetching weather for: {destination}")

    current_weather = get_weather(destination)
    forecast = get_forecast(destination, days=5)

    llm_result = llm_invoke_with_retry([
        SystemMessage(
            content="You are an expert travel weather advisor."
        ),
        HumanMessage(
            content=WEATHER_PROMPT.format(
                destination=destination,
                current_weather=current_weather[:1500],
                forecast=forecast[:1500],
                dates=trip_info.get("departure_date", "not specified"),
                duration=trip_info.get("duration_days", "unknown"),
            )
        ),
    ])
    if llm_result:
        weather_results = llm_result
    else:
        weather_results = f"Current Weather:\n{current_weather}\n\nForecast:\n{forecast}"

    return {"weather_results": weather_results}

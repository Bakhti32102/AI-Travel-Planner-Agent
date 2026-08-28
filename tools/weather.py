"""
Weather Tool — Get current weather and forecasts for any city.

Uses OpenWeatherMap API directly (bypasses MCP overhead for reliability).
Falls back to knowledge-based estimates when API key is unavailable.
"""

import os
import requests
from typing import Optional

OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")


def get_weather(city: str) -> str:
    """
    Get current weather for a city.

    Returns a formatted string with temperature, conditions, humidity, etc.
    Falls back to knowledge-based estimates if the API is unavailable.
    """
    if not OPENWEATHER_API_KEY:
        return _estimate_weather(city)

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        data = response.json()

        if response.status_code != 200:
            # Try Tavily search as fallback before knowledge estimates
            tavily_result = _search_weather_tavily(city)
            if tavily_result:
                return tavily_result
            return _estimate_weather(city)

        temp = data["main"]["temp"]
        feels_like = data["main"]["feels_like"]
        humidity = data["main"]["humidity"]
        condition = data["weather"][0]["description"]
        wind = data["wind"]["speed"]

        return (
            f"Current Weather in {data['name']}:\n"
            f"  Temperature: {temp}°C (feels like {feels_like}°C)\n"
            f"  Condition: {condition}\n"
            f"  Humidity: {humidity}%\n"
            f"  Wind Speed: {wind} m/s\n"
            f"  [Source: OpenWeatherMap live data]"
        )
    except Exception:
        tavily_result = _search_weather_tavily(city)
        if tavily_result:
            return tavily_result
        return _estimate_weather(city)


def get_forecast(city: str, days: int = 5) -> str:
    """
    Get multi-day weather forecast for a city.

    Returns formatted forecast data.
    Falls back to knowledge-based estimates if the API is unavailable.
    """
    if not OPENWEATHER_API_KEY:
        return _estimate_forecast(city)

    try:
        response = requests.get(
            "https://api.openweathermap.org/data/2.5/forecast",
            params={
                "q": city,
                "appid": OPENWEATHER_API_KEY,
                "units": "metric",
            },
            timeout=10,
        )
        data = response.json()

        if response.status_code != 200:
            tavily_result = _search_weather_tavily(city)
            if tavily_result:
                return tavily_result
            return _estimate_forecast(city)

        forecasts = []
        seen_dates = set()
        for item in data["list"]:
            date_str = item["dt_txt"].split(" ")[0]
            if date_str in seen_dates:
                continue
            seen_dates.add(date_str)
            forecasts.append({
                "date": date_str,
                "temp": item["main"]["temp"],
                "weather": item["weather"][0]["description"],
                "humidity": item["main"]["humidity"],
            })
            if len(forecasts) >= days:
                break

        result = f"Weather Forecast for {data.get('city', city)}:\n"
        for f in forecasts:
            result += (
                f"  {f['date']}: {f['temp']}°C, {f['weather']}, "
                f"humidity {f['humidity']}%\n"
            )
        result += "  [Source: OpenWeatherMap live data]"
        return result

    except Exception:
        tavily_result = _search_weather_tavily(city)
        if tavily_result:
            return tavily_result
        return _estimate_forecast(city)


def _search_weather_tavily(city: str) -> Optional[str]:
    """
    Search for current weather using Tavily when OpenWeather API fails.
    Returns formatted weather info or None if search fails.
    """
    try:
        from tavily import TavilyClient
        key = os.getenv('TAVILY_API_KEY', '')
        if not key:
            return None
        client = TavilyClient(api_key=key)
        result = client.search(f'current weather {city} today temperature conditions', max_results=3)
        results = result.get('results', [])
        if not results:
            return None
        weather_info = f"Weather information for {city.title()} (from web search):\n"
        for r in results:
            title = r.get('title', '')
            content = r.get('content', '')[:200]
            weather_info += f"  - {title}: {content}\n"
        weather_info += "  [Source: Tavily web search — not live weather data]"
        return weather_info
    except Exception:
        return None


def _estimate_weather(city: str) -> str:
    """
    Knowledge-based weather estimate when API is unavailable.
    Clearly labeled as estimate, NOT live data.
    """
    city_lower = city.lower()
    climates = {
        "istanbul": ("15-25°C", "Mediterranean — warm summers, mild winters"),
        "dubai": ("25-45°C", "Desert — very hot in summer, pleasant in winter"),
        "paris": ("10-25°C", "Oceanic — mild, rain possible year-round"),
        "tokyo": ("15-30°C", "Humid subtropical — hot summers, cool winters"),
        "bangkok": ("25-35°C", "Tropical — hot year-round, rainy season Jun-Oct"),
        "bali": ("24-33°C", "Tropical — warm year-round, dry season Apr-Oct"),
        "rome": ("10-30°C", "Mediterranean — hot dry summers, mild winters"),
        "malaysia": ("24-33°C", "Equatorial — hot and humid year-round"),
        "thailand": ("24-35°C", "Tropical — hot, rainy season Jun-Oct"),
        "japan": ("10-30°C", "Varies by season — cherry blossoms in spring"),
        "london": ("5-22°C", "Oceanic — cool, often cloudy and rainy"),
        "new york": ("-5-30°C", "Continental — cold winters, hot summers"),
        "cairo": ("15-40°C", "Desert — hot dry, minimal rain"),
        "lahore": ("5-45°C", "Semi-arid — very hot summers, cool winters"),
    }

    for key, (temp, desc) in climates.items():
        if key in city_lower:
            return (
                f"Estimated Weather in {city.title()}:\n"
                f"  Typical temperature range: {temp}\n"
                f"  Climate: {desc}\n"
                f"  [Note: This is a knowledge-based estimate, not live data. "
                f"Set OPENWEATHER_API_KEY in .env for live weather.]"
            )

    # Generic fallback with seasonal info
    return (
        f"Estimated Weather in {city.title()}:\n"
        f"  Specific climate data unavailable for this city.\n"
        f"  General tip: Check a weather service for current conditions.\n"
        f"  [Note: Set OPENWEATHER_API_KEY in .env for live weather data.]"
    )


def _estimate_forecast(city: str) -> str:
    """Knowledge-based forecast estimate when API is unavailable."""
    return (
        f"Detailed forecast for {city.title()} is not available.\n"
        f"  For accurate forecasts, check weather.com or set OPENWEATHER_API_KEY.\n"
        f"  [Note: This is a limitation — live forecast data requires an API key.]"
    )

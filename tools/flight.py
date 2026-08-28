"""
Flight Search Tool — Search for flight information.

Uses AviationStack API when available.
Falls back to knowledge-based estimates when API is unavailable.
Clearly labels all data as live or estimated.
"""

import os
import requests
from typing import Optional

AVIATIONSTACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY", "")

# City name to IATA code mapping
CITY_TO_IATA = {
    "lahore": "LHE",
    "islamabad": "ISB",
    "karachi": "KHI",
    "istanbul": "IST",
    "dubai": "DXB",
    "london": "LHR",
    "paris": "CDG",
    "tokyo": "NRT",
    "bangkok": "BKK",
    "rome": "FCO",
    "malaysia": "KUL",
    "thailand": "BKK",
    "new york": "JFK",
    "cairo": "CAI",
    "istanbul sabiha": "SAW",
}


def _get_iata_code(city: str) -> str:
    """Convert city name to IATA airport code."""
    city_lower = city.lower().strip()
    if city_lower in CITY_TO_IATA:
        return CITY_TO_IATA[city_lower]
    # Try partial match
    for name, code in CITY_TO_IATA.items():
        if name in city_lower or city_lower in name:
            return code
    # Fallback: first 3 chars uppercase
    return city[:3].upper()


def search_flights(
    origin: str,
    destination: str,
    departure_date: Optional[str] = None,
    passengers: int = 1,
) -> str:
    """
    Search for flights between origin and destination.

    Returns formatted flight information.
    When live API is unavailable, returns clearly-labeled estimates.
    """
    if AVIATIONSTACK_API_KEY:
        return _search_aviationstack(origin, destination, departure_date)
    else:
        return _estimate_flights(origin, destination)


def _search_aviationstack(origin: str, destination: str, departure_date: Optional[str] = None) -> str:
    """Use AviationStack API for flight data."""
    try:
        # Try to find flights on the route using IATA codes
        dep_code = _get_iata_code(origin)
        arr_code = _get_iata_code(destination)
        response = requests.get(
            "http://api.aviationstack.com/v1/flights",
            params={
                "access_key": AVIATIONSTACK_API_KEY,
                "dep_iata": dep_code,
                "arr_iata": arr_code,
                "limit": 5,
            },
            timeout=15,
        )
        data = response.json()

        if "data" in data and data["data"]:
            output = f"Flight Information: {origin} → {destination}\n\n"
            for flight in data["data"][:3]:
                airline = flight.get("airline", {}).get("name", "Unknown")
                flight_num = flight.get("flight", {}).get("iata", "N/A")
                dep_time = flight.get("departure", {}).get("scheduled", "N/A")
                arr_time = flight.get("arrival", {}).get("scheduled", "N/A")
                status = flight.get("flight_status", "N/A")
                output += (
                    f"  Flight: {airline} {flight_num}\n"
                    f"  Departure: {dep_time}\n"
                    f"  Arrival: {arr_time}\n"
                    f"  Status: {status}\n\n"
                )
            output += "[Source: AviationStack live data]"
            return output
        else:
            return _estimate_flights(origin, destination)

    except Exception:
        return _estimate_flights(origin, destination)


def _estimate_flights(origin: str, destination: str) -> str:
    """
    Knowledge-based flight estimates.
    Clearly labeled as estimates, NOT live pricing.
    """
    return (
        f"Flight Information: {origin} → {destination}\n\n"
        f"  ⚠️  Live flight data is not available (AVIATIONSTACK_API_KEY not configured).\n\n"
        f"  General Guidance:\n"
        f"  - Major international routes typically have multiple daily flights\n"
        f"  - Booking 4-8 weeks in advance usually offers best prices\n"
        f"  - Consider connecting flights for potentially lower fares\n"
        f"  - Budget airlines may offer one-way deals\n\n"
        f"  To get live flight data and pricing:\n"
        f"  1. Set AVIATIONSTACK_API_KEY in .env\n"
        f"  2. Or check directly: Google Flights, Skyscanner, Kayak\n\n"
        f"  [Note: No live flight prices are being shown. "
        f"Check flight booking sites for current pricing.]"
    )

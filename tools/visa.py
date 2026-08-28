"""
Visa & Travel Requirements Tool

Provides visa information and travel document requirements.
Uses web search when available.
IMPORTANT: Does NOT hallucinate visa rules — clearly directs users to
official sources when uncertain.
"""

from typing import Optional


def _normalize_nationality(origin: str) -> str:
    """Convert origin city/country to nationality for visa lookup."""
    origin_lower = origin.lower().strip()
    city_to_nationality = {
        "lahore": "Pakistani",
        "karachi": "Pakistani",
        "islamabad": "Pakistani",
        "pakistan": "Pakistani",
        "india": "Indian",
        "delhi": "Indian",
        "mumbai": "Indian",
        "bangladesh": "Bangladeshi",
        "dhaka": "Bangladeshi",
        "uk": "British",
        "london": "British",
        "united kingdom": "British",
        "usa": "American",
        "united states": "American",
        "us": "American",
        "america": "American",
        "canada": "Canadian",
        "australia": "Australian",
    }
    for key, nationality in city_to_nationality.items():
        if key in origin_lower:
            return nationality
    return origin.title()  # Return as-is if unknown


def check_visa_requirements(
    nationality: str,
    destination: str,
) -> str:
    """
    Check visa requirements for a traveler.

    Returns visa information with clear disclaimers about verifying
    with official government sources.
    """
    # Normalize nationality
    normalized_nationality = _normalize_nationality(nationality)

    # Try to search for current visa info
    from tools.search import tavily_search_tool

    query = f"visa requirements for {normalized_nationality} passport holders visiting {destination} 2026"
    search_result = tavily_search_tool(query, max_results=3)

    if "Web search unavailable" in search_result or "Web search failed" in search_result:
        return _general_visa_info(normalized_nationality, destination)
    else:
        # Augment search results with official source warnings
        return (
            f"Visa Information: {nationality} → {destination}\n\n"
            f"{search_result}\n\n"
            f"{'='*55}\n"
            f"⚠️  IMPORTANT DISCLAIMER\n"
            f"{'='*55}\n"
            f"Visa requirements change frequently. The information above\n"
            f"is based on web search results and may not reflect the\n"
            f"latest requirements.\n\n"
            f"ALWAYS verify with:\n"
            f"  • The destination country's embassy/consulate\n"
            f"  • Official government immigration website\n"
            f"  • Your country's foreign affairs ministry\n\n"
            f"Do NOT book flights or hotels until you have confirmed\n"
            f"your visa status with official sources.\n"
        )


def _general_visa_info(nationality: str, destination: str) -> str:
    """
    General visa guidance when no API is available.
    Always recommends checking official sources.
    """
    dest_lower = destination.lower()
    nat_lower = nationality.lower()

    # Well-known visa-free or visa-on-arrival relationships
    known_info = {
        ("pakistani", "turkey"): {
            "status": "e-Visa available",
            "note": "Pakistani citizens can apply for an e-Visa online before travel.",
        },
        ("pakistani", "dubai"): {
            "status": "Visa required",
            "note": "Pakistani citizens typically need a visa. Check UAE embassy.",
        },
        ("pakistani", "malaysia"): {
            "status": "e-Visa available",
            "note": "Pakistani citizens can apply for e-Visa. Verify at Malaysian embassy.",
        },
        ("pakistani", "thailand"): {
            "status": "Visa on Arrival / e-Visa",
            "note": "Check current requirements with Thai embassy.",
        },
        ("pakistani", "japan"): {
            "status": "Visa required",
            "note": "Japanese tourist visa required. Apply at the embassy.",
        },
        ("pakistani", "uk"): {
            "status": "Visa required",
            "note": "UK Standard Visitor Visa required.",
        },
        ("pakistani", "usa"): {
            "status": "Visa required",
            "note": "US B1/B2 visa required. Schedule embassy interview.",
        },
    }

    # Check for known info
    info = known_info.get((nat_lower, dest_lower))
    if not info:
        # Try partial match
        for (nat, dest), val in known_info.items():
            if nat in nat_lower or dest in dest_lower:
                info = val
                break

    result = f"Visa Information: {nationality} → {destination}\n\n"

    if info:
        result += (
            f"  General Status: {info['status']}\n"
            f"  Details: {info['note']}\n\n"
        )
    else:
        result += (
            f"  Visa information not available for this specific route.\n"
        )

    result += (
        f"\n{'='*55}\n"
        f"⚠️  IMPORTANT — VERIFY WITH OFFICIAL SOURCES\n"
        f"{'='*55}\n"
        f"This information is general guidance only.\n"
        f"Visa rules change frequently and vary by nationality.\n\n"
        f"You MUST verify current requirements from:\n"
        f"  1. {destination.title()} Embassy/Consulate\n"
        f"  2. {destination.title()} Government Immigration Website\n"
        f"  3. Your country's Foreign Affairs Ministry\n\n"
        f"Typical documents needed for tourist visas:\n"
        f"  • Valid passport (6+ months validity)\n"
        f"  • Passport-size photographs\n"
        f"  • Hotel booking confirmation\n"
        f"  • Return flight ticket\n"
        f"  • Bank statements / proof of funds\n"
        f"  • Travel insurance (recommended)\n\n"
        f"Do NOT book non-refundable tickets until visa is confirmed.\n"
    )

    return result

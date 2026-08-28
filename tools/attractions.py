"""
Attractions Search Tool — Find places to visit, things to do, food spots.

Uses Tavily web search when available, falls back to knowledge base.
"""

from typing import Optional, List


# Knowledge base of popular attractions by destination
ATTRACTIONS_DB = {
    "istanbul": {
        "landmarks": [
            "Hagia Sophia", "Blue Mosque (Sultan Ahmed)", "Topkapi Palace",
            "Grand Bazaar", "Basilica Cistern", "Galata Tower",
            "Dolmabahce Palace", "Spice Bazaar",
        ],
        "neighborhoods": [
            "Sultanahmet (historic core)", "Beyoglu/Istiklal (modern nightlife)",
            "Kadikoy (Asian side, food scene)", "Balat (colorful, artsy)",
        ],
        "food": [
            "Turkish breakfast (kahvalti)", "Kebabs (Iskender, Adana)",
            "Baklava", "Turkish tea and coffee", "Balik ekmek (fish sandwich)",
            "Lahmacun", "Meze platters",
        ],
        "tips": "Istanbul has excellent public transit. Get an Istanbulkart. The city straddles Europe and Asia — take the ferry for amazing views.",
    },
    "dubai": {
        "landmarks": [
            "Burj Khalifa", "Dubai Mall", "Palm Jumeirah",
            "Dubai Marina", "Desert Safari", "Gold Souk",
            "Dubai Creek", "Museum of the Future",
        ],
        "neighborhoods": [
            "Downtown Dubai (Burj Khalifa area)", "Dubai Marina (waterfront)",
            "Deira (old Dubai, souks)", "JBR (beach, casual dining)",
        ],
        "food": [
            "Emirati cuisine (machboos, luqaimat)", "Arabic mezze",
            "Shawarma", "Fine dining (world-class restaurants)",
            "Street food at Al Mallah",
        ],
        "tips": "Dubai is expensive but has free attractions too. Visit during winter (Nov-Mar) for pleasant weather. Metro is efficient and affordable.",
    },
    "paris": {
        "landmarks": [
            "Eiffel Tower", "Louvre Museum", "Notre-Dame Cathedral",
            "Arc de Triomphe", "Montmartre & Sacre-Coeur",
            "Seine River Cruise", "Musee d'Orsay", "Palace of Versailles",
        ],
        "neighborhoods": [
            "Le Marais (trendy, historic)", "Montmartre (artistic, bohemian)",
            "Latin Quarter (student area, cafes)", "Saint-Germain (classic Parisian)",
        ],
        "food": [
            "Croissants and pain au chocolat", "French onion soup",
            "Escargots", "Creperies", "Cheese and wine",
            "Macarons (Laduree, Pierre Herme)",
        ],
        "tips": "Buy a Museum Pass for skip-the-line access. Walk along the Seine. Many bakeries close on Mondays.",
    },
    "tokyo": {
        "landmarks": [
            "Senso-ji Temple", "Shibuya Crossing", "Tokyo Tower",
            "Meiji Shrine", "Tsukiji Outer Market", "Akihabara",
            "Shinjuku Gyoen Park", "TeamLab exhibits",
        ],
        "neighborhoods": [
            "Shinjuku (nightlife, trains)", "Shibuya (youth culture)",
            "Asakusa (traditional, temples)", "Harajuku (fashion, quirky)",
            "Ginza (upscale shopping)",
        ],
        "food": [
            "Sushi and sashimi", "Ramen (try different regional styles)",
            "Tempura", "Yakitori", "Tonkatsu",
            "Convenience store food (surprisingly good!)",
        ],
        "tips": "Get a Suica/Pasmo card for trains. Japan is cash-heavy — carry yen. Many restaurants are cash-only.",
    },
    "malaysia": {
        "landmarks": [
            "Petronas Twin Towers", "Batu Caves", "George Town (Penang)",
            "Langkawi Island", "Mount Kinabalu", "Cameron Highlands",
            "KL Tower", "Jalan Alor (street food)",
        ],
        "neighborhoods": [
            "Bukit Bintang (shopping, food)", "Chinatown (Petaling Street)",
            "KLCC (modern, Petronas area)", "George Town (heritage)",
        ],
        "food": [
            "Nasi lemak", "Char kway teow", "Roti canai",
            "Satay", "Laksa", "Durian (for the brave!)",
            "Mamak stalls (24-hour Indian-Muslim food)",
        ],
        "tips": "Malaysia is very affordable. Grab app works well. English is widely spoken. Try the incredible street food.",
    },
    "thailand": {
        "landmarks": [
            "Grand Palace (Bangkok)", "Wat Arun", "Phi Phi Islands",
            "Chiang Mai Old City", "Floating Markets",
            "Sukhothai Historical Park", "Railay Beach",
        ],
        "neighborhoods": [
            "Bangkok Old Town (temples)", "Sukhumvit (modern Bangkok)",
            "Chiang Mai (mountains, temples)", "Phuket (beaches)",
        ],
        "food": [
            "Pad Thai", "Green/Red Curry", "Som Tum (papaya salad)",
            "Mango sticky rice", "Tom Yum Goong",
            "Street food (night markets are incredible)",
        ],
        "tips": "Thailand is extremely budget-friendly. Use Grab for taxis. Street food is safe and delicious. Respect temple dress codes.",
    },
    "lahore": {
        "landmarks": [
            "Badshahi Mosque", "Lahore Fort (Shahi Qila)",
            "Shalimar Gardens", "Minar-e-Pakistan",
            "Walled City (Androon Lahore)", "Lahore Museum",
            "Wagah Border Ceremony",
        ],
        "neighborhoods": [
            "Gulberg (modern, restaurants)", "Liberty Market (shopping)",
            "Fort Road (heritage cafes)", "Mall Road (colonial architecture)",
        ],
        "food": [
            "Nihari", "Paye", "Seekh Kabab",
            "Haleem", "Lassi", "Gol gappay",
            "Fish (from the Ravi)",
        ],
        "tips": "Lahore is Pakistan's food capital. Visit in winter (Nov-Feb) for best weather. Traffic can be intense — use Careem/Bykea.",
    },
}


def search_attractions(
    destination: str,
    interests: Optional[List[str]] = None,
    trip_type: str = "general",
) -> str:
    """
    Search for attractions, activities, and things to do.
    Uses web search when available, falls back to knowledge base.
    """
    dest_lower = destination.lower().strip()

    # Check knowledge base first
    for key, info in ATTRACTIONS_DB.items():
        if key in dest_lower:
            return _format_attractions(destination, info)

    # Try web search
    from tools.search import tavily_search_tool
    query = f"top things to do and see in {destination} for tourists"
    search_result = tavily_search_tool(query, max_results=3)

    if "Web search unavailable" not in search_result:
        return (
            f"Attractions & Things to Do in {destination.title()}:\n\n"
            f"{search_result}\n\n"
            f"[Note: Verify opening hours and prices before visiting]"
        )

    # Fallback
    return (
        f"Attractions information for {destination.title()}:\n"
        f"  Detailed attraction data is not available offline.\n"
        f"  For the best results, set TAVILY_API_KEY in .env for web search.\n"
        f"  [Note: Check TripAdvisor, Lonely Planet, or Visit a City for attractions.]"
    )


def _format_attractions(destination: str, info: dict) -> str:
    """Format attraction data from knowledge base."""
    result = f"Places to Visit & Things to Do in {destination.title()}:\n\n"

    result += "  🏛️  Top Landmarks & Attractions:\n"
    for item in info["landmarks"]:
        result += f"    • {item}\n"

    result += f"\n  📍 Neighborhoods to Explore:\n"
    for item in info["neighborhoods"]:
        result += f"    • {item}\n"

    result += f"\n  🍜 Must-Try Food:\n"
    for item in info["food"]:
        result += f"    • {item}\n"

    result += f"\n  💡 Tips: {info['tips']}\n"

    result += (
        f"\n  [Note: This is from a knowledge base. "
        f"Set TAVILY_API_KEY for live web search with current info.]"
    )

    return result

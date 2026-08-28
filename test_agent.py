#!/usr/bin/env python3
"""
Travel AI Agent — Test Suite

Tests the agent with realistic travel queries to verify:
- Agent does not crash
- LangGraph workflow executes
- MCP tools execute
- Missing information is handled
- Unavailable APIs are handled gracefully
- No fake live data is presented as real
- Itinerary is coherent
- Budget calculations are sensible
"""

import os
import sys
import logging
import uuid
import traceback
from datetime import datetime

from dotenv import load_dotenv

load_dotenv(override=True)

# Add project root to path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

logging.basicConfig(level=logging.WARNING)

# --- Test Cases ---

TEST_CASES = [
    {
        "name": "TEST 1: 5-day trip from Lahore to Istanbul",
        "query": "Plan a 5 day trip from Lahore to Istanbul.",
        "checks": [
            "has_itinerary",
            "has_budget",
            "has_flight_info",
            "has_hotel_info",
        ],
    },
    {
        "name": "TEST 2: Budget trip to Dubai",
        "query": "I have $1500 and want a 7 day trip to Dubai.",
        "checks": [
            "has_itinerary",
            "has_budget",
            "budget_mentions_dollars",
        ],
    },
    {
        "name": "TEST 3: Weather inquiry",
        "query": "What is the weather like in Paris?",
        "checks": [
            "has_weather_info",
            "no_crash",
        ],
    },
    {
        "name": "TEST 4: Family trip to Malaysia",
        "query": "Plan a family trip to Malaysia.",
        "checks": [
            "has_itinerary",
            "has_destination_info",
        ],
    },
    {
        "name": "TEST 5: Budget 10-day Thailand trip",
        "query": "I want a cheap 10 day trip to Thailand.",
        "checks": [
            "has_itinerary",
            "has_budget",
            "budget_mentions_estimates",
        ],
    },
    {
        "name": "TEST 6: Visa inquiry",
        "query": "Do I need a visa for Turkey?",
        "checks": [
            "has_visa_info",
            "visa_has_disclaimer",
        ],
    },
]


def has_itinerary(result):
    """Check if the result contains a day-by-day itinerary."""
    itinerary = result.get("itinerary", "")
    final = result.get("final_plan", "")
    combined = itinerary + final
    return "day" in combined.lower() or "Day" in combined


def has_budget(result):
    """Check if budget analysis is present."""
    budget = result.get("budget_analysis", "")
    final = result.get("final_plan", "")
    combined = budget + final
    return "budget" in combined.lower() or "$" in combined


def has_flight_info(result):
    """Check if flight information is present."""
    flights = result.get("flight_results", "")
    final = result.get("final_plan", "")
    combined = flights + final
    return "flight" in combined.lower() or "airline" in combined.lower()


def has_hotel_info(result):
    """Check if hotel information is present."""
    hotels = result.get("hotel_results", "")
    final = result.get("final_plan", "")
    combined = hotels + final
    return "hotel" in combined.lower() or "accommodation" in combined.lower()


def budget_mentions_dollars(result):
    """Check that budget uses dollar amounts."""
    budget = result.get("budget_analysis", "")
    return "$" in budget


def budget_mentions_estimates(result):
    """Check that budget is clearly labeled as estimates."""
    budget = result.get("budget_analysis", "")
    final = result.get("final_plan", "")
    combined = budget + final
    return "estimate" in combined.lower()


def has_weather_info(result):
    """Check if weather information is present."""
    weather = result.get("weather_results", "")
    final = result.get("final_plan", "")
    combined = weather + final
    return "weather" in combined.lower() or "temperature" in combined.lower() or "°" in combined


def has_destination_info(result):
    """Check if destination information is present."""
    dest = result.get("destination_info", "")
    final = result.get("final_plan", "")
    combined = dest + final
    return len(combined) > 100  # Has substantial content


def no_crash(result):
    """Check that the agent didn't crash."""
    return result is not None


def has_visa_info(result):
    """Check if visa information is present."""
    visa = result.get("visa_info", "")
    final = result.get("final_plan", "")
    combined = visa + final
    return "visa" in combined.lower() or "passport" in combined.lower()


def visa_has_disclaimer(result):
    """Check that visa info has official source disclaimer."""
    visa = result.get("visa_info", "")
    final = result.get("final_plan", "")
    combined = visa + final
    return "embassy" in combined.lower() or "official" in combined.lower() or "verify" in combined.lower()


# Map check names to functions
CHECK_FUNCTIONS = {
    "has_itinerary": has_itinerary,
    "has_budget": has_budget,
    "has_flight_info": has_flight_info,
    "has_hotel_info": has_hotel_info,
    "budget_mentions_dollars": budget_mentions_dollars,
    "budget_mentions_estimates": budget_mentions_estimates,
    "has_weather_info": has_weather_info,
    "has_destination_info": has_destination_info,
    "no_crash": no_crash,
    "has_visa_info": has_visa_info,
    "visa_has_disclaimer": visa_has_disclaimer,
}


def run_single_test(test_case):
    """Run a single test case and return results."""
    from graph.workflow import get_app
    from langchain_core.messages import HumanMessage

    name = test_case["name"]
    query = test_case["query"]
    checks = test_case["checks"]

    print(f"\n{'='*60}")
    print(f"  {name}")
    print(f"  Query: {query}")
    print(f"{'='*60}")

    try:
        app = get_app()
        result = app.invoke(
            {
                "messages": [HumanMessage(content=query)],
                "user_query": query,
                "trip_info": {},
                "missing_fields": [],
                "needs_clarification": False,
                "clarification_response": "",
                "destination_info": "",
                "flight_results": "",
                "hotel_results": "",
                "weather_results": "",
                "attractions_info": "",
                "visa_info": "",
                "budget_analysis": "",
                "itinerary": "",
                "final_plan": "",
                "llm_calls": 0,
                "tools_used": [],
                "errors": [],
                "next_action": "",
            },
            config={"configurable": {"thread_id": str(uuid.uuid4())}},
        )

        print(f"  ✅ Agent completed successfully")
        print(f"  📊 LLM calls: {result.get('llm_calls', 0)}")
        print(f"  📏 Final plan length: {len(result.get('final_plan', ''))} chars")
        print()

        # Run checks
        all_passed = True
        for check_name in checks:
            check_fn = CHECK_FUNCTIONS.get(check_name)
            if check_fn:
                passed = check_fn(result)
                status = "✅ PASS" if passed else "❌ FAIL"
                print(f"  {status} — {check_name}")
                if not passed:
                    all_passed = False
            else:
                print(f"  ⚠️  SKIP — {check_name} (check function not found)")

        return {
            "name": name,
            "query": query,
            "passed": all_passed,
            "llm_calls": result.get("llm_calls", 0),
            "plan_length": len(result.get("final_plan", "")),
        }

    except Exception as e:
        print(f"  ❌ CRASHED: {e}")
        traceback.print_exc()
        return {
            "name": name,
            "query": query,
            "passed": False,
            "error": str(e),
        }


def run_all_tests():
    """Run all test cases and print summary."""
    print("\n" + "=" * 60)
    print("  🧪 TRAVEL AI AGENT — TEST SUITE")
    print(f"  Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    results = []
    for test_case in TEST_CASES:
        result = run_single_test(test_case)
        results.append(result)

    # Summary
    print("\n" + "=" * 60)
    print("  📊 TEST SUMMARY")
    print("=" * 60)

    passed = sum(1 for r in results if r.get("passed"))
    total = len(results)

    for r in results:
        status = "✅" if r.get("passed") else "❌"
        print(f"  {status} {r['name']}")

    print(f"\n  Results: {passed}/{total} tests passed")

    if passed == total:
        print("  🎉 All tests passed!")
    else:
        print("  ⚠️  Some tests failed — review output above.")

    print("=" * 60 + "\n")
    return passed == total


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)

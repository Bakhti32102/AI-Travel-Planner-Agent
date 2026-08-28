#!/usr/bin/env python3
"""
Travel AI Agent — CLI Entry Point

A complete AI travel planning agent powered by LangGraph and MCP.

Usage:
    python main.py              # Interactive mode
    python main.py --query "..." # Single query mode
    python main.py --test       # Run test cases
"""

import os
import sys
import logging
import uuid
import argparse

from dotenv import load_dotenv

load_dotenv(override=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler("logs/travel_agent.log", mode="a", encoding="utf-8"),
    ],
)
logger = logging.getLogger("travel_agent")

# Ensure log directory exists
os.makedirs("logs", exist_ok=True)


def run_interactive():
    """Run the travel agent in interactive mode."""
    from graph.workflow import get_app
    from langchain_core.messages import HumanMessage

    app = get_app()

    print("\n" + "=" * 60)
    print("  🌍 TRAVEL AI AGENT")
    print("  Powered by LangGraph + MCP")
    print("=" * 60)
    print("\n  I'm your AI travel planner. Tell me about your trip!")
    print("  Type 'quit' or 'exit' to stop.\n")

    while True:
        try:
            user_input = input("🗺️  You: ").strip()

            if not user_input:
                continue
            if user_input.lower() in ("quit", "exit", "q"):
                print("\n  ✈️  Happy travels! Goodbye!\n")
                break

            thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": thread_id}}

            print("\n  🤖 Planning your trip...\n")

            result = app.invoke(
                {
                    "messages": [HumanMessage(content=user_input)],
                    "user_query": user_input,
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
                config=config,
            )

            # Display the final plan
            final = result.get("final_plan", "")
            if final:
                print("\n" + "=" * 60)
                print("  📋 YOUR TRAVEL PLAN")
                print("=" * 60)
                print(f"\n{final}\n")

            # Save to file
            from utils.helpers import save_travel_plan, format_travel_plan_markdown

            trip_info = result.get("trip_info", {})
            md_content = format_travel_plan_markdown(
                query=user_input,
                trip_info=trip_info,
                destination_info=result.get("destination_info", ""),
                flight_results=result.get("flight_results", ""),
                hotel_results=result.get("hotel_results", ""),
                weather_results=result.get("weather_results", ""),
                attractions_info=result.get("attractions_info", ""),
                visa_info=result.get("visa_info", ""),
                budget_analysis=result.get("budget_analysis", ""),
                itinerary=result.get("itinerary", ""),
                final_plan=final,
            )

            filepath = save_travel_plan(user_input, md_content)
            print(f"  📁 Plan saved to: {filepath}")
            print(f"  📊 LLM calls used: {result.get('llm_calls', 0)}\n")

        except KeyboardInterrupt:
            print("\n\n  ✈️  Happy travels! Goodbye!\n")
            break
        except Exception as e:
            logger.error(f"Error during processing: {e}", exc_info=True)
            print(f"\n  ❌ Sorry, something went wrong: {e}")
            print("  Please try again with a different query.\n")


def run_single_query(query: str):
    """Run the travel agent with a single query."""
    from graph.workflow import get_app
    from langchain_core.messages import HumanMessage
    from utils.helpers import format_travel_plan_markdown, save_travel_plan

    app = get_app()

    print(f"\n  🤖 Processing: {query}\n")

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

    final = result.get("final_plan", "")
    print("\n" + "=" * 60)
    print("  📋 TRAVEL PLAN")
    print("=" * 60)
    print(f"\n{final}\n")

    trip_info = result.get("trip_info", {})
    md_content = format_travel_plan_markdown(
        query=query,
        trip_info=trip_info,
        destination_info=result.get("destination_info", ""),
        flight_results=result.get("flight_results", ""),
        hotel_results=result.get("hotel_results", ""),
        weather_results=result.get("weather_results", ""),
        attractions_info=result.get("attractions_info", ""),
        visa_info=result.get("visa_info", ""),
        budget_analysis=result.get("budget_analysis", ""),
        itinerary=result.get("itinerary", ""),
        final_plan=final,
    )
    filepath = save_travel_plan(query, md_content)
    print(f"  📁 Saved to: {filepath}\n")


def run_tests():
    """Run the test suite."""
    from test_agent import run_all_tests
    run_all_tests()


def main():
    parser = argparse.ArgumentParser(description="Travel AI Agent")
    parser.add_argument("--query", "-q", type=str, help="Single query to process")
    parser.add_argument("--test", "-t", action="store_true", help="Run test cases")
    parser.add_argument("--stream", "-s", action="store_true", help="Stream agent progress")
    args = parser.parse_args()

    if args.test:
        run_tests()
    elif args.query:
        run_single_query(args.query)
    else:
        run_interactive()


if __name__ == "__main__":
    main()

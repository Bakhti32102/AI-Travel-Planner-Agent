"""
Search Tool — Web search for travel research using Tavily.

Falls back to a knowledge-based response when the API is unavailable.
"""

import os
from typing import Optional

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")


def tavily_search_tool(query: str, max_results: int = 5) -> str:
    """
    Search the web using Tavily API.

    Returns formatted search results as a string.
    Falls back gracefully if API key is missing or API fails.
    """
    if not TAVILY_API_KEY:
        return (
            f"Web search unavailable for: '{query}'\n"
            f"  [Note: Set TAVILY_API_KEY in .env to enable live web search.]"
        )

    try:
        from tavily import TavilyClient

        client = TavilyClient(api_key=TAVILY_API_KEY)
        response = client.search(query=query, max_results=max_results)

        results = response.get("results", [])
        if not results:
            return f"No web search results found for: '{query}'"

        output = f"Web Search Results for: '{query}'\n\n"
        for i, result in enumerate(results, 1):
            title = result.get("title", "No title")
            url = result.get("url", "")
            content = result.get("content", "No content")
            output += f"{i}. {title}\n"
            output += f"   URL: {url}\n"
            output += f"   {content[:300]}\n\n"

        output += "[Source: Tavily Web Search]"
        return output

    except ImportError:
        return (
            f"Web search unavailable: tavily-python package not installed.\n"
            f"  Run: pip install tavily-python"
        )
    except Exception as e:
        return (
            f"Web search failed for: '{query}'\n"
            f"  Error: {str(e)}\n"
            f"  [Note: Check your TAVILY_API_KEY in .env]"
        )

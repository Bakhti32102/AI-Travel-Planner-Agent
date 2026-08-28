"""
Travel Agent State Definition

Defines the shared state that flows through the LangGraph workflow.
Each agent reads from and writes to this state.
"""

from typing import TypedDict, Annotated, Optional, List, Any
import operator


class TripInfo(TypedDict, total=False):
    """Extracted trip information from user query."""
    origin: Optional[str]
    destination: Optional[str]
    departure_date: Optional[str]
    return_date: Optional[str]
    duration_days: Optional[int]
    num_travelers: Optional[int]
    budget: Optional[float]
    currency: Optional[str]
    hotel_preference: Optional[str]
    travel_style: Optional[str]          # budget / mid-range / luxury
    trip_type: Optional[str]             # solo / couple / family / group
    food_preferences: Optional[str]
    activities: Optional[List[str]]
    special_requests: Optional[str]


class TravelState(TypedDict):
    """
    Main state object that flows through the LangGraph workflow.
    Every agent reads relevant fields and writes its results back.
    """
    # --- Conversation ---
    messages: Annotated[list, operator.add]

    # --- User input ---
    user_query: str

    # --- Extracted trip info (filled by extraction node) ---
    trip_info: TripInfo

    # --- Missing info check ---
    missing_fields: List[str]
    needs_clarification: bool
    clarification_response: str

    # --- Agent results ---
    destination_info: str
    flight_results: str
    hotel_results: str
    weather_results: str
    attractions_info: str
    visa_info: str
    budget_analysis: str
    itinerary: str
    final_plan: str

    # --- Metadata ---
    llm_calls: Annotated[int, operator.add]
    tools_used: Annotated[List[str], operator.add]
    errors: Annotated[List[str], operator.add]

    # --- Routing control ---
    next_action: str

#!/usr/bin/env python3
"""
Travel AI Agent — Streamlit Frontend

A beautiful, interactive web interface for the Travel AI Agent.

Usage:
    streamlit run frontend.py
"""

import os
import re
import sys
import uuid
from datetime import datetime

import streamlit as st
from langchain_core.messages import HumanMessage

# Ensure the project root is in path
project_root = os.path.dirname(os.path.abspath(__file__))
if project_root not in sys.path:
    sys.path.insert(0, project_root)

from graph.workflow import get_app
from utils.helpers import format_travel_plan_markdown, save_travel_plan
from utils.pdf_generator import generate_travel_plan_pdf

# --- Page Config ---
st.set_page_config(
    page_title="AI Travel Planner",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, .stApp {
    font-family: 'Inter', sans-serif;
    background-color: #080d14;
}

/* Hero */
.hero-wrapper {
    position: relative;
    border-radius: 20px;
    overflow: hidden;
    margin-bottom: 1.5rem;
    height: 210px;
}
.hero-bg {
    width: 100%; height: 100%; object-fit: cover;
    filter: brightness(0.35);
    position: absolute; top: 0; left: 0;
}
.hero-content {
    position: relative; z-index: 2;
    height: 100%;
    display: flex; flex-direction: column;
    align-items: center; justify-content: center;
    text-align: center;
    padding: 1.2rem 2rem;
    gap: 0;
}
.hero-badge {
    background: rgba(58,123,213,0.25);
    border: 1px solid rgba(58,123,213,0.5);
    color: #7ab8f5 !important;
    font-size: 0.7rem; font-weight: 600;
    letter-spacing: 0.12em; text-transform: uppercase;
    padding: 0.25rem 0.8rem; border-radius: 20px;
    margin-bottom: 0.15rem; display: inline-block;
}
.hero-title {
    font-size: 2.2rem; font-weight: 700;
    color: #ffffff; margin: 0; line-height: 1.15;
}
.hero-subtitle {
    color: #b0c8e4; font-size: 1.05rem; font-weight: 500;
    margin: 0.12rem 0 0.08rem; line-height: 1.25;
}
.hero-sub {
    color: #7d9ab8; font-size: 0.88rem; max-width: 520px;
    margin: 0.05rem 0 0; line-height: 1.35;
}

/* Section headers */
.sec-head {
    display: flex; align-items: center; gap: 0.6rem;
    margin: 1.5rem 0 0.75rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #1e2e44;
}
.sec-head span { font-size: 1.15rem; font-weight: 600; color: #e0edf8; }

/* Metric bar */
.metric-row { display: flex; gap: 1rem; margin: 1.5rem 0; }
.metric-box {
    flex: 1; background: #0e1623;
    border: 1px solid #1e2e44; border-radius: 12px;
    padding: 1rem 1.2rem; text-align: center;
}
.metric-val { font-size: 1.8rem; font-weight: 700; color: #4ea8f0; }
.metric-lbl { font-size: 0.78rem; color: #7aa8cc; margin-top: 0.2rem;
              text-transform: uppercase; letter-spacing: 0.08em; }

/* Final plan card */
.final-card {
    background: linear-gradient(160deg, #0c1a2e 0%, #0a1520 100%);
    border: 1px solid #1e3a5c;
    border-left: 4px solid #3a7bd5;
    border-radius: 14px; padding: 1.8rem;
    line-height: 1.8; color: #cce0f5;
    font-size: 0.95rem;
}

/* Save bar */
.save-bar {
    background: #0e1623; border: 1px solid #1e2e44;
    border-radius: 10px; padding: 0.85rem 1.2rem;
    color: #8ab8d8; font-size: 0.88rem; margin-top: 0.5rem;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: #090e18 !important;
    border-right: 1px solid #141f30 !important;
}
.sidebar-chip {
    background: #0e1a2b; border: 1px solid #1a2e44;
    border-radius: 8px; padding: 0.45rem 0.75rem;
    margin-bottom: 0.4rem; font-size: 0.83rem; color: #7aa8cc;
}
.sidebar-title { color: #e0edf8; font-size: 1rem; font-weight: 600;
                 margin: 1rem 0 0.5rem; }

/* Hide branding */
#MainMenu, footer, header { visibility: hidden; }

/* Input areas */
.stTextArea textarea {
    background: #0a1520 !important;
    border: 1px solid #1e2e44 !important;
    border-radius: 10px !important;
    color: #e8f4ff !important;
    font-size: 0.95rem !important;
}
.stTextArea textarea:focus {
    border-color: #3a7bd5 !important;
    box-shadow: 0 0 0 2px rgba(58,123,213,0.2) !important;
}
.stTextArea textarea::placeholder { color: #4a6a85 !important; }

/* Generate button */
div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #1a6bbf 0%, #0d4a8a 100%) !important;
    color: #ffffff !important; border: none !important;
    border-radius: 12px !important;
    padding: 0.85rem 2.5rem !important;
    font-size: 1.05rem !important; font-weight: 700 !important;
    width: 100% !important;
    box-shadow: 0 0 24px rgba(26,107,191,0.35), 0 4px 15px rgba(0,0,0,0.4) !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stButton"] > button:hover {
    box-shadow: 0 0 40px rgba(26,107,191,0.6), 0 6px 20px rgba(0,0,0,0.5) !important;
    transform: translateY(-2px) !important;
}

/* Text colors */
.stMarkdown p, .stMarkdown li, .stMarkdown td, .stMarkdown th { color: #cce0f5 !important; }
.stMarkdown h1, .stMarkdown h2, .stMarkdown h3 { color: #e8f4ff !important; }

/* Labels */
.stTextInput label, .stTextArea label {
    color: #7ab8f5 !important; font-size: 0.82rem !important;
    font-weight: 600 !important;
}

/* Alert boxes */
.stAlert { background: #0e1a2b !important; border-radius: 10px !important; }
.stAlert p, .stAlert div { color: #e0edf8 !important; }

/* Status widgets */
[data-testid="stStatusWidget"] { background: #0e1a2e !important;
    border: 1px solid #1e3050 !important; border-radius: 12px !important; }
[data-testid="stStatusWidget"] * { color: #ffffff !important; }

/* Sidebar elements */
section[data-testid="stSidebar"] p,
section[data-testid="stSidebar"] span,
section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown { color: #a0c4e0 !important; }
section[data-testid="stSidebar"] hr { border-color: #1a2e44 !important; }

/* Download button */
div[data-testid="stDownloadButton"] > button {
    background: #1a3a5c !important; color: #e8f4ff !important;
    border: 1px solid #2a5080 !important; border-radius: 10px !important;
}

/* Input text */
input[type="text"], .stTextInput input {
    background: #0e1a2b !important;
    border: 1px solid #1a2e44 !important;
    border-radius: 8px !important;
    color: #e0edf8 !important;
}
</style>
""", unsafe_allow_html=True)


# --- Sidebar ---
with st.sidebar:
    st.markdown(
        "<div class='sidebar-title'>🌍 AI Travel Planner</div>",
        unsafe_allow_html=True,
    )
    st.markdown("---")

    thread_id = st.text_input(
        "👤 Session ID",
        value="traveler",
        help="Your session ID — keeps travel history across queries",
    )

    st.markdown("<div class='sidebar-title'>Tech Stack</div>", unsafe_allow_html=True)
    for tech in [
        "🔗 LangGraph",
        "🧠 Groq · LLaMA 3.3 70B",
        "🔍 Tavily Search",
        "🌤️ OpenWeatherMap",
        "✈️ AviationStack",
    ]:
        st.markdown(f"<div class='sidebar-chip'>{tech}</div>", unsafe_allow_html=True)

    st.markdown("<div class='sidebar-title'>Agent Pipeline</div>", unsafe_allow_html=True)
    for step in [
        "① Extraction",
        "② Missing Info Check",
        "③ Destination Research",
        "④ Flights · Hotels · Weather · Visa",
        "⑤ Budget Analysis",
        "⑥ Itinerary Generation",
        "⑦ Final Plan",
    ]:
        st.markdown(f"<div class='sidebar-chip'>{step}</div>", unsafe_allow_html=True)

    st.markdown("---")
    st.markdown(
        "<div class='sidebar-title'>Example Queries</div>",
        unsafe_allow_html=True,
    )
    examples = [
        "Plan a 5 day trip from Lahore to Istanbul",
        "I have $1500 and want a 7 day trip to Dubai",
        "What is the weather like in Paris?",
        "Plan a family trip to Malaysia",
        "I want a cheap 10 day trip to Thailand",
        "Do I need a visa for Turkey?",
    ]
    for ex in examples:
        st.markdown(f"<div class='sidebar-chip'>💬 {ex}</div>", unsafe_allow_html=True)


# --- Hero ---
st.markdown("""
<div class="hero-wrapper">
    <img class="hero-bg"
         src="https://images.unsplash.com/photo-1436491865332-7a61a109cc05?w=1400&q=80"
         alt="travel" />
    <div class="hero-content">
        <div class="hero-badge">✦ AI-Powered Travel Planning</div>
        <div class="hero-title">🌍 AI Travel Planner</div>
        <div class="hero-subtitle">Plan smarter. Travel better.</div>
        <div class="hero-sub">Your AI-powered travel assistant for flights, hotels, weather, visa information and personalized itineraries.</div>
    </div>
</div>
""", unsafe_allow_html=True)


# --- Destination strip ---
DESTINATIONS = [
    ("🇯🇵 Tokyo", "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=300&q=70"),
    ("🇫🇷 Paris", "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=300&q=70"),
    ("🇹🇭 Bangkok", "https://images.unsplash.com/photo-1508009603885-50cf7c579365?w=300&q=70"),
    ("🇮🇹 Rome", "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=300&q=70"),
    ("🇦🇪 Dubai", "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=300&q=70"),
]
cols = st.columns(5)
for col, (name, img_url) in zip(cols, DESTINATIONS):
    with col:
        st.markdown(f"""
        <div style="border-radius:10px;overflow:hidden;position:relative;height:80px;">
            <img src="{img_url}" style="width:100%;height:100%;object-fit:cover;filter:brightness(0.55);" />
            <div style="position:absolute;bottom:8px;left:0;right:0;text-align:center;
                        color:#fff;font-size:0.8rem;font-weight:600;">{name}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)


# --- Input ---
st.markdown("<div style='color:#7ab8f5;font-size:0.8rem;font-weight:600;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:0.5rem;'>🗺️ Describe your trip</div>", unsafe_allow_html=True)

QUICK = ["5-day Istanbul trip", "7-day Dubai under $1500", "Paris for 5 days", "Thailand 10 days"]
qcols = st.columns(len(QUICK))
quick_fill = ""
for qc, label in zip(qcols, QUICK):
    with qc:
        if st.button(label, key=f"q_{label}"):
            quick_fill = label

user_query = st.text_area(
    "",
    value=quick_fill,
    placeholder="e.g. Plan a 7-day trip from Lahore to Istanbul with $1500 budget. Include hotels, food, attractions, and a full itinerary.",
    height=110,
    label_visibility="collapsed",
)

generate = st.button("🚀  Generate Travel Plan", use_container_width=True)


# --- Agent Pipeline ---
AGENT_META = {
    "extraction":            ("📋", "Trip Info Extraction"),
    "missing_info_check":    ("❓", "Missing Info Check"),
    "destination_research":  ("🏛️", "Destination Research"),
    "flight_search":         ("✈️", "Flight Search"),
    "hotel_search":          ("🏨", "Hotel Search"),
    "weather_lookup":        ("🌤️", "Weather Lookup"),
    "visa_check":            ("📄", "Visa Check"),
    "budget_analysis":       ("💰", "Budget Analysis"),
    "itinerary_generation":  ("🗓️", "Itinerary Generation"),
    "final_planning":        ("🧠", "Final Plan"),
}

if generate:
    if not user_query.strip():
        st.warning("Please describe your trip first.")
    else:
        config = {"configurable": {"thread_id": thread_id}}

        st.markdown("---")
        st.markdown(
            "<div class='sec-head'><span>🤖 Agent Pipeline — Live</span></div>",
            unsafe_allow_html=True,
        )

        collected = {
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
        }

        with st.spinner("🧠 Initializing AI agents..."):
            try:
                app = get_app()
            except Exception as e:
                st.error(f"Failed to initialize the agent: {e}")
                st.stop()

        try:
            for chunk in app.stream(
                {
                    "messages": [HumanMessage(content=user_query)],
                    "user_query": user_query,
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
                stream_mode="updates",
            ):
                for node_name, state_update in chunk.items():
                    icon, label = AGENT_META.get(node_name, ("🔧", node_name))

                    with st.status(f"{icon}  {label}", state="complete", expanded=False):
                        # Extract relevant data from the state update
                        if "destination_info" in state_update:
                            text = state_update["destination_info"]
                            collected["destination_info"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "flight_results" in state_update:
                            text = state_update["flight_results"]
                            collected["flight_results"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "hotel_results" in state_update:
                            text = state_update["hotel_results"]
                            collected["hotel_results"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "weather_results" in state_update:
                            text = state_update["weather_results"]
                            collected["weather_results"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "visa_info" in state_update:
                            text = state_update["visa_info"]
                            collected["visa_info"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "budget_analysis" in state_update:
                            text = state_update["budget_analysis"]
                            collected["budget_analysis"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "itinerary" in state_update:
                            text = state_update["itinerary"]
                            collected["itinerary"] = text
                            if text:
                                st.markdown(text[:500] + ("..." if len(text) > 500 else ""))

                        if "final_plan" in state_update:
                            text = state_update["final_plan"]
                            collected["final_plan"] = text

                        collected["llm_calls"] = state_update.get(
                            "llm_calls", collected["llm_calls"]
                        )

        except Exception as e:
            st.error(f"Error during processing: {e}")

        # --- Metrics ---
        st.markdown(f"""
        <div class="metric-row">
            <div class="metric-box">
                <div class="metric-val">{collected['llm_calls']}</div>
                <div class="metric-lbl">LLM Calls</div>
            </div>
            <div class="metric-box">
                <div class="metric-val">7</div>
                <div class="metric-lbl">Agents Run</div>
            </div>
            <div class="metric-box">
                <div class="metric-val">✅</div>
                <div class="metric-lbl">Status</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # --- Final Plan ---
        if collected["final_plan"]:
            st.markdown(
                "<div class='sec-head'><span>🧠 Your Travel Plan</span></div>",
                unsafe_allow_html=True,
            )
            # Render the complete plan as Markdown (not wrapped in HTML div)
            st.markdown(collected["final_plan"])

            # --- Download as PDF ---
            # Build a filename from the query
            query_words = re.sub(r"[^a-zA-Z0-9\s]", "", user_query).split()[:6]
            slug = "-".join(query_words).lower() if query_words else "travel-plan"
            filename = f"{slug}.pdf"

            # Generate PDF in memory
            pdf_bytes = generate_travel_plan_pdf(
                plan_text=collected["final_plan"],
                title="AI Travel Plan",
            )

            # Also save markdown for auto-save
            file_content = format_travel_plan_markdown(
                query=user_query,
                trip_info={"destination": "", "origin": ""},
                destination_info=collected["destination_info"],
                flight_results=collected["flight_results"],
                hotel_results=collected["hotel_results"],
                weather_results=collected["weather_results"],
                attractions_info=collected["attractions_info"],
                visa_info=collected["visa_info"],
                budget_analysis=collected["budget_analysis"],
                itinerary=collected["itinerary"],
                final_plan=collected["final_plan"],
            )
            save_path = save_travel_plan(user_query, file_content)

            dl_col, info_col = st.columns([1, 3])
            with dl_col:
                st.download_button(
                    "⬇️ Download Plan (PDF)",
                    data=pdf_bytes,
                    file_name=filename,
                    mime="application/pdf",
                    use_container_width=True,
                )
            with info_col:
                st.markdown(
                    f"<div class='save-bar'>📁 Auto-saved → <code>{save_path}</code></div>",
                    unsafe_allow_html=True,
                )

        elif collected.get("clarification_response"):
            st.info(collected["clarification_response"])

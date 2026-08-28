# 🌍 AI Travel Agent

A complete AI-powered travel planning system built with **LangGraph**, **MCP (Model Context Protocol)**, and **Groq LLM**.

Describe your dream trip in natural language and get a complete travel plan with flights, hotels, weather, attractions, visa info, budget breakdown, and day-by-day itinerary.

---

## ✨ Features

- **Natural Language Input** — Just describe your trip in plain English
- **Multi-Agent Architecture** — 7+ specialized agents working together
- **LangGraph Workflow** — Intelligent routing with conditional logic
- **MCP Integration** — Modular tool servers (Tavily, Weather, Aviation)
- **Weather Data** — Live weather via OpenWeatherMap or knowledge-based estimates
- **Flight Research** — Flight info via AviationStack or general guidance
- **Hotel Recommendations** — Accommodation suggestions by budget and style
- **Budget Planning** — Detailed cost breakdowns with estimates labeled
- **Visa Information** — Travel requirements with official source disclaimers
- **Destination Research** — Culture, attractions, food, and travel tips
- **Day-by-Day Itinerary** — Complete daily plans with activities and dining
- **Graceful Degradation** — Works even when APIs are unavailable
- **Streamlit Web UI** — Beautiful, interactive web interface
- **CLI Mode** — Command-line interface for quick queries
- **Plan Export** — Save travel plans as Markdown files

---

## 🏗️ Architecture

```
User Request
      ↓
┌─────────────────────┐
│  Intent Extraction  │  Parse natural language → structured TripInfo
└──────────┬──────────┘
           ↓
┌─────────────────────┐
│  Missing Info Check │  Ask follow-up if critical info missing
└──────────┬──────────┘
           ↓
┌─────────────────────────────────────────────────┐
│            Parallel Research Phase               │
│  ┌───────────┐ ┌──────────┐ ┌──────────────┐   │
│  │Destination│ │  Flights │ │    Hotels    │   │
│  │ Research  │ │  Search  │ │   Search     │   │
│  └───────────┘ └──────────┘ └──────────────┘   │
│  ┌───────────┐ ┌──────────┐ ┌──────────────┐   │
│  │  Weather  │ │   Visa   │ │ Attractions  │   │
│  │  Lookup   │ │   Check  │ │   Search     │   │
│  └───────────┘ └──────────┘ └──────────────┘   │
└──────────────────────┬──────────────────────────┘
                       ↓
              ┌────────────────┐
              │ Budget Analysis│
              └───────┬────────┘
                      ↓
              ┌────────────────────┐
              │ Itinerary Generation│
              └───────┬────────────┘
                      ↓
              ┌────────────────┐
              │  Final Plan    │  Synthesize everything
              └────────────────┘
```

---

## 🚀 Quick Start

### 1. Setup Environment

```bash
git clone https://github.com/Bakhti32102/AI-Travel-Planner-Agent.git
cd AI-Travel-Planner-Agent
python -m venv venv

# Activate virtual environment:
# Windows:  venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API Keys

Copy the example env file and add your API keys:

```bash
cp .env.example .env
# Edit .env with your keys
```

**Required:**
- `GROQ_API_KEY` — Get from [console.groq.com](https://console.groq.com)

**Optional (for enhanced features):**
- `TAVILY_API_KEY` — Web search ([tavily.com](https://tavily.com))
- `OPENWEATHER_API_KEY` — Live weather ([openweathermap.org](https://openweathermap.org))
- `AVIATIONSTACK_API_KEY` — Flight data ([aviationstack.com](https://aviationstack.com))

### 4. Run

**Web Interface:**
```bash
streamlit run frontend.py
```

**Command Line:**
```bash
python main.py
```

**Single Query:**
```bash
python main.py --query "Plan a 5 day trip from Lahore to Istanbul with $1500 budget"
```

**Run Tests:**
```bash
python main.py --test
```

---

## 📁 Project Structure

```
AI-Travel-Planner-Agent/
├── agents/                  # AI Agent modules
│   ├── extraction.py        # Parse user queries into structured data
│   ├── missing_info.py      # Detect missing information
│   ├── destination.py       # Destination research agent
│   ├── flight.py            # Flight search agent
│   ├── hotel.py             # Hotel recommendation agent
│   ├── weather.py           # Weather lookup agent
│   ├── budget.py            # Budget calculation agent
│   ├── visa.py              # Visa requirements agent
│   ├── itinerary.py         # Day-by-day itinerary agent
│   └── final_planner.py     # Final plan synthesis agent
│
├── graph/                   # LangGraph orchestration
│   ├── state.py             # Shared state definition (TypedDict)
│   └── workflow.py          # Graph definition with conditional routing
│
├── mcp/                     # MCP (Model Context Protocol)
│   └── client.py            # MCP client with flexible server connections
│
├── tools/                   # External service tools
│   ├── weather.py           # OpenWeatherMap API + knowledge fallback
│   ├── flight.py            # AviationStack API + estimates
│   ├── hotel.py             # Hotel search (web + knowledge)
│   ├── search.py            # Tavily web search
│   ├── budget.py            # Budget calculator with cost databases
│   ├── visa.py              # Visa requirements checker
│   └── attractions.py       # Attractions database + search
│
├── utils/                   # Shared utilities
│   ├── helpers.py           # LLM init, date parsing, file output
│   └── pdf_generator.py     # PDF export for travel plans
│
├── frontend.py              # Streamlit web interface
├── main.py                  # CLI entry point
├── test_agent.py            # Test suite
├── custom_weather_mcp_server.py  # Weather MCP server
│
├── .env                     # API keys (DO NOT commit)
├── .env.example             # Template for API keys
├── .gitignore               # Git ignore rules
├── requirements.txt         # Python dependencies
├── Procfile                 # Web deployment entry point
├── README.md                # This file
│
├── .streamlit/              # Streamlit configuration
│   └── config.toml          # Server & theme settings
│
├── output/                  # Generated travel plans
├── data/                    # Cache and temporary data
├── logs/                    # Application logs
├── cache/                   # API response cache
└── backup/                  # Backup of original project
```

---

## 🔧 Configuration

### API Keys

| Key | Required | Purpose | Get it from |
|-----|----------|---------|-------------|
| `GROQ_API_KEY` | ✅ Yes | LLM for understanding and planning | [console.groq.com](https://console.groq.com) |
| `TAVILY_API_KEY` | Optional | Web search for hotels, attractions | [tavily.com](https://tavily.com) |
| `OPENWEATHER_API_KEY` | Optional | Live weather data | [openweathermap.org](https://openweathermap.org) |
| `AVIATIONSTACK_API_KEY` | Optional | Live flight data | [aviationstack.com](https://aviationstack.com) |
| `DATABASE_URL` | Optional | PostgreSQL for conversation memory | Self-hosted |

### Graceful Degradation

The system works with **any combination** of API keys:
- No API keys → Basic knowledge-based responses only
- Groq only → Full LLM-powered planning with estimates
- Groq + Tavily → Added web search for real-time info
- Groq + Tavily + Weather → Added live weather
- All keys → Full-featured with live data where available

---

## 💡 Example Queries

```
Plan a 5 day trip from Lahore to Istanbul.
I have $1500 and want a 7 day trip to Dubai.
What is the weather like in Paris?
Plan a family trip to Malaysia.
I want a cheap 10 day trip to Thailand.
Do I need a visa for Turkey?
Visit Tokyo for 3 days from London with $2000 budget.
```

---

## 🧪 Testing

Run the test suite to verify the agent works:

```bash
python main.py --test
# or
python test_agent.py
```

Tests verify:
- Agent does not crash
- LangGraph workflow executes correctly
- Tools (weather, budget, visa, attractions) work
- Missing information is handled
- Unavailable APIs are handled gracefully
- No fake live data is presented as real
- Budget calculations are sensible

---

## ☁️ Deployment

**Cloudflare Pages/Workers cannot host Python Streamlit apps.** Use one of these platforms instead:

### Option 1: Streamlit Cloud (Recommended — Free)

1. Push this repo to GitHub (already done!)
2. Go to [share.streamlit.io](https://share.streamlit.io)
3. Sign in with GitHub
4. Click **"New app"**
5. Select this repo, branch `main`, main file `frontend.py`
6. Click **"Advanced settings"** and add your secrets:
   ```
   GROQ_API_KEY = "your_groq_key"
   TAVILY_API_KEY = "your_tavily_key"
   OPENWEATHER_API_KEY = "your_openweather_key"
   AVIATIONSTACK_API_KEY = "your_aviationstack_key"
   ```
7. Click **"Deploy"**

### Option 2: Railway

1. Go to [railway.app](https://railway.app) → New Project → Deploy from GitHub
2. Railway auto-detects Python via the `Procfile`
3. Add environment variables in the Settings tab

### Option 3: Render

1. Go to [render.com](https://render.com) → New Web Service → Connect GitHub
2. Build command: `pip install -r requirements.txt`
3. Start command: `streamlit run frontend.py --server.port $PORT --server.headless true --server.address 0.0.0.0`
4. Add environment variables in the Dashboard

### Option 4: Local

```bash
pip install -r requirements.txt
cp .env.example .env  # Add your API keys
streamlit run frontend.py
```

---

## 📝 License

This project is based on [AI-Travel-Planning-App-using-LangGraph-and-MCP](https://github.com/codewithaarohi/AI-Travel-Planning-App-using-LangGraph-and-MCP) and has been significantly enhanced with additional agents, tools, and capabilities.

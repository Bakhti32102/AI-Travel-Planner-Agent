"""
MCP Client — Connects to MCP servers for tools.

Supports three MCP servers:
1. Tavily (remote HTTP) — web search
2. AviationStack (local stdio) — flight data
3. Weather (local stdio) — weather data

All connections are optional. The system works without any MCP servers
by falling back to direct API calls or knowledge-based estimates.
"""

import os
import sys
import asyncio
import logging

from dotenv import load_dotenv

load_dotenv(override=True)

logger = logging.getLogger(__name__)

TAVILY_API_KEY = os.getenv("TAVILY_API_KEY", "")
AVIATIONSTACK_API_KEY = os.getenv("AVIATIONSTACK_API_KEY", "")
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY", "")

# Path to the weather MCP server (relative to this file's directory)
_WEATHER_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "..",
    "custom_weather_mcp_server.py",
)

# Detect the Python executable in the current environment
_PYTHON_EXE = sys.executable


def _build_mcp_config():
    """Build the MCP client configuration dynamically."""
    config = {}

    # Tavily remote MCP (always included if API key is available)
    if TAVILY_API_KEY:
        config["tavily"] = {
            "transport": "streamable_http",
            "url": f"https://mcp.tavily.com/mcp/?tavilyApiKey={TAVILY_API_KEY}",
        }

    # Weather MCP server (local stdio)
    if OPENWEATHER_API_KEY and os.path.exists(_WEATHER_SERVER_PATH):
        config["weather"] = {
            "transport": "stdio",
            "command": _PYTHON_EXE,
            "args": [os.path.abspath(_WEATHER_SERVER_PATH)],
            "env": {"OPENWEATHER_API_KEY": OPENWEATHER_API_KEY},
        }

    # AviationStack MCP (local stdio) — requires the aviationstack-mcp package
    # Look for the aviationstack-mcp venv (cross-platform)
    _aviation_bin = None
    if sys.platform == "win32":
        _aviation_bin = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..", "..", "aviationstack-mcp", ".venv", "Scripts", "python.exe",
        )
    else:
        _aviation_bin = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "..", "..", "aviationstack-mcp", ".venv", "bin", "python",
        )
    if AVIATIONSTACK_API_KEY:
        if os.path.exists(_aviation_bin):
            config["aviationstack"] = {
                "transport": "stdio",
                "command": _aviation_bin,
                "args": ["-m", "aviationstack_mcp", "mcp", "run"],
                "env": {"AVIATION_STACK_API_KEY": AVIATIONSTACK_API_KEY},
            }
        else:
            logger.info(
                "AviationStack MCP server not found locally. "
                "Flight data will use direct API or estimates."
            )

    return config


# Lazy-initialized MCP client
_mcp_client = None
_mcp_tools = None


async def get_mcp_tools():
    """
    Get all available MCP tools. Returns cached result on subsequent calls.
    Returns empty list if MCP is unavailable.
    """
    global _mcp_client, _mcp_tools

    if _mcp_tools is not None:
        return _mcp_tools

    config = _build_mcp_config()
    if not config:
        logger.info("No MCP servers configured. Using direct tools only.")
        _mcp_tools = []
        return _mcp_tools

    try:
        from langchain_mcp_adapters.client import MultiServerMCPClient

        _mcp_client = MultiServerMCPClient(config)
        tools = await _mcp_client.get_tools()
        _mcp_tools = tools

        logger.info(f"MCP tools loaded: {[t.name for t in tools]}")
        return tools

    except Exception as e:
        logger.warning(f"MCP client initialization failed: {e}")
        _mcp_tools = []
        return []


async def call_mcp_tool(tool_name: str, arguments: dict = None):
    """
    Call a specific MCP tool by name.
    Returns the tool result, or an error message if the tool is unavailable.
    """
    tools = await get_mcp_tools()

    for tool in tools:
        if tool.name == tool_name:
            try:
                return await tool.ainvoke(arguments or {})
            except Exception as e:
                return f"MCP tool '{tool_name}' error: {str(e)}"

    return f"MCP tool '{tool_name}' not available. Check MCP server configuration."


def cleanup_mcp():
    """Clean up MCP client connections."""
    global _mcp_client, _mcp_tools
    if _mcp_client:
        try:
            asyncio.get_event_loop().run_until_complete(_mcp_client.close())
        except Exception:
            pass
    _mcp_client = None
    _mcp_tools = None

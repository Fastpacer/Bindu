# |---------------------------------------------------------|
# |                                                         |
# |                 Give Feedback / Get Help                |
# | https://github.com/getbindu/Bindu/issues/new/choose    |
# |                                                         |
# |---------------------------------------------------------|
#
#  Thank you users! We ❤️ you! - 🌻

"""bindu-insight-agent - A Bindu Agent."""

import argparse
import asyncio
import json
import os
from pathlib import Path
from textwrap import dedent
from typing import Any, Optional

from agno.agent import Agent
from agno.models.openrouter import OpenRouter
from agno.tools.mcp import MultiMCPTools
from agno.tools.mem0 import Mem0Tools
from agno.team import Team

from bindu.penguin.bindufy import bindufy
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Globals
mcp_tools: MultiMCPTools | None = None
agent: Agent | Team | None = None
model_name: str | None = None
openrouter_api_key: str | None = None
mem0_api_key: str | None = None
_initialized = False
_init_lock = asyncio.Lock()


async def initialize_mcp_tools(env: dict[str, str] | None = None) -> None:
    """Initialize and connect to MCP servers."""
    global mcp_tools
    mcp_tools = MultiMCPTools(
        commands=[
            "npx -y @openbnb/mcp-server-airbnb --ignore-robots-txt",
            "npx -y @modelcontextprotocol/server-google-maps",
        ],
        env=env or dict(os.environ),
        allow_partial_failure=True,
        timeout_seconds=30,
    )
    await mcp_tools.connect()
    print("✅ Connected to MCP servers")


def load_config() -> dict:
    """Load agent configuration from project root."""
    config_path = Path(__file__).parent / "agent_config.json"
    with open(config_path, "r") as f:
        return json.load(f)


async def initialize_agent() -> None:
    """Initialize the agent once."""
    global agent, model_name, mcp_tools

    if not model_name:
        raise ValueError("model_name must be set before initializing agent")

    # Graceful degraded mode: Mem0 optional
    mem0_tools = None
    if mem0_api_key:
        mem0_tools = Mem0Tools(api_key=mem0_api_key, user_id="atharva-agent")


    agent = Agent(
        name="bindu-insight-agent Bindu Agent",
        model=OpenRouter(
            id=model_name,
            api_key=openrouter_api_key,
            cache_response=True,
            supports_native_structured_outputs=True,
        ),
        tools=[tool for tool in [mcp_tools, mem0_tools] if tool is not None],
        instructions=[dedent("""\
            You are a helpful AI assistant with access to multiple capabilities including:
            - Airbnb search for accommodations and listings
            - Google Maps for location information and directions

            Always:
            - Be clear and concise
            - Provide relevant details
            - Ask for clarification if needed
            - Format responses in a user-friendly way
        """)],
        add_datetime_to_context=True,
        markdown=True,
    )
    print("✅ Agent initialized")


async def cleanup_mcp_tools() -> None:
    """Close all MCP server connections."""
    global mcp_tools
    if mcp_tools:
        try:
            await mcp_tools.close()
            print("🔌 Disconnected from MCP servers")
        except Exception as e:
            print(f"⚠️ Error closing MCP tools: {e}")


async def run_agent(messages: list[dict[str, str]]) -> Any:
    """Run the agent with the given messages."""
    global agent
    result = await agent.arun(messages)
    if messages:
        print(f"[Agent] Query: {messages[-1]['content']} | Response length: {len(str(result))}")
    return result


async def handler(messages: list[dict[str, str]]) -> Any:
    """Handle incoming agent messages."""
    global _initialized
    async with _init_lock:
        if not _initialized:
            print("🔧 Initializing MCP tools and agent...")
            env = {**os.environ}
            await initialize_all(env)
            _initialized = True
    return await run_agent(messages)


async def initialize_all(env: Optional[dict[str, str]] = None):
    """Initialize MCP tools and agent."""
    await initialize_agent()


def is_initialized() -> bool:
    """Helper to check if agent is initialized."""
    return _initialized


def main():
    """Run the Agent."""
    global model_name, openrouter_api_key, mem0_api_key

    parser = argparse.ArgumentParser(description="Bindu Agent with MCP Tools")
    parser.add_argument("--model", type=str,
        default=os.getenv("MODEL_NAME", "openai/gpt-oss-120b:free"))
    parser.add_argument("--api-key", type=str,
        default=os.getenv("OPENROUTER_API_KEY"))
    parser.add_argument("--mem0-api-key", type=str,
        default=os.getenv("MEM0_API_KEY"))
    args = parser.parse_args()

    model_name = args.model
    openrouter_api_key = args.api_key
    mem0_api_key = args.mem0_api_key

    # Config validation logging
    print("🔑 Config loaded:")
    print(f"   MODEL_NAME={model_name}")
    print(f"   OPENROUTER_API_KEY={'set' if openrouter_api_key else 'missing'}")
    print(f"   MEM0_API_KEY={'set' if mem0_api_key else 'missing'}")

    if not openrouter_api_key:
        raise ValueError("OPENROUTER_API_KEY required")

    print(f"🤖 Using model: {model_name}")
    if mem0_api_key:
        print("🧠 Mem0 memory enabled")
    else:
        print("⚠️ Mem0 disabled (no API key)")

    config = load_config()

    try:
        print("🚀 Starting Bindu agent server...")
        bindufy(config, handler)  # keep compatible
    finally:
        print("\n🧹 Cleaning up...")
        asyncio.run(cleanup_mcp_tools())


if __name__ == "__main__":
    main()

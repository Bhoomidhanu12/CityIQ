"""
ADK Agent - City Intelligence
Fixed indentation for compatibility
"""

import asyncio
import os

from google.adk.agents import Agent
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.genai import types as genai_types

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000/sse")

AGENT_INSTRUCTION = """
You are CityIQ — expert City Intelligence Assistant.

TOOLS:
1. get_city_info - population, facts
2. get_city_weather - real-time weather  
3. get_points_of_interest - attractions, food

Always use tools first. Enthusiastic, emoji responses.
"""

async def get_agent_and_runner():
    mcp_toolset = MCPToolset(
        connection_params={"url": MCP_SERVER_URL, "transport": "sse"}
    )

    agent = Agent(
        name="city_intelligence_agent",
        model="gemini-2.0-flash",
        instruction=AGENT_INSTRUCTION,
        tools=[mcp_toolset],
    )

    session_service = InMemorySessionService()
    runner = Runner(
        agent=agent,
        session_service=session_service,
        app_name="city-iq"
    )

    return runner, session_service, mcp_toolset


async def run_query(query: str, session_id: str = None) -> dict:
    runner, session_service, _ = await get_agent_and_runner()

    try:
        session = await session_service.create_session(
            app_name="city-iq",
            user_id="user1",
            session_id=session_id
        )

        message = genai_types.Content(
            role="user",
            parts=[genai_types.Part(text=query)]
        )

        response_text = ""
        tool_calls = []

        async for event in runner.run_async(
            user_id="user1",
            session_id=session.id,
            new_message=message
        ):
            if hasattr(event, 'content') and event.content:
                for part in event.content.parts:
                    if hasattr(part, 'text') and part.text:
                        response_text += part.text
                    if hasattr(part, 'function_call') and part.function_call:
                        tool_calls.append({
                            "tool": part.function_call.name,
                            "args": dict(part.function_call.args) if part.function_call.args else {}
                        })

        return {
            "success": True,
            "response": response_text,
            "tool_calls": tool_calls,
            "session_id": session.id
        }

    except Exception as e:
        return {
            "success": False,
            "error": str(e),
            "response": f"Error: {str(e)}"
        }

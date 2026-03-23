"""
OpenAI Agent - City Intelligence
Replaced Google ADK/Gemini with OpenAI GPT-4o-mini + MCP tool functions
"""

import asyncio
import os
import json
from typing import Any, Dict, List

import httpx
from openai import OpenAI

MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

SYSTEM_PROMPT = """
You are CityIQ, a city intelligence assistant with access to live MCP tools.

TOOLS (call them when needed):
1. get_city_info - city facts/population
2. get_city_weather - current weather
3. get_points_of_interest - attractions/food (specify category if needed)

Always use tools for specific data. Combine results naturally. Use emojis.
"""

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_city_info",
            "description": "Get city facts, population, country",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {"type": "string", "description": "City name e.g. 'Paris'"}
                },
                "required": ["city_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_city_weather",
            "description": "Get current weather",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {"type": "string"}
                },
                "required": ["city_name"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_points_of_interest",
            "description": "Get attractions, food, culture",
            "parameters": {
                "type": "object",
                "properties": {
                    "city_name": {"type": "string"},
                    "category": {"type": "string", "enum": ["all", "attractions", "food", "culture"]}
                },
                "required": ["city_name"]
            }
        }
    }
]

client = OpenAI(api_key=OPENAI_API_KEY)

async def call_mcp_tool(tool_name: str, args: Dict[str, Any]) -> str:
    """Call MCP tool via SSE/HTTP"""
    try:
        # MCP SSE client call
        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"{MCP_SERVER_URL}/tools/call",
                json={"name": tool_name, "arguments": args},
                headers={"Content-Type": "application/json"}
            )
            return resp.json().get("content", "Tool error")
    except Exception as e:
        return f"Tool error: {str(e)}"

async def run_query(query: str, session_id: str = None) -> dict:
    """OpenAI agent with MCP tools"""
    if not OPENAI_API_KEY:
        return {"success": False, "error": "OPENAI_API_KEY missing"}

    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": query}
    ]

    tool_calls = []
    final_response = ""

    max_iterations = 5
    for iteration in range(max_iterations):
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=TOOLS,
            tool_choice="auto",
            temperature=0.1
        )

        response_message = response.choices[0].message
        messages.append(response_message)

        if response_message.tool_calls:
            for tool_call in response_message.tool_calls:
        tool_name = tool_call.function.name
        tool_args = json.loads(tool_call.function.arguments)

                tool_result = await call_mcp_tool(tool_name, tool_args)
                tool_calls.append({"tool": tool_name, "args": tool_args, "result": tool_result})

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "name": tool_name,
                    "content": tool_result
                })
        else:
            final_response = response_message.content
            break

    return {
        "success": True,
        "response": final_response or "CityIQ analyzed the data.",
        "tool_calls": tool_calls
    }




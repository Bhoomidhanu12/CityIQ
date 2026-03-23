import asyncio
import os
from typing import Dict

from openai import AzureOpenAI

client = AzureOpenAI(
    api_key=os.getenv("AZURE_OPENAI_API_KEY"),
    api_version="2024-02-15-preview",
    azure_endpoint=os.getenv("AZURE_OPENAI_ENDPOINT")
)


async def run_query(query: str) -> Dict:
    """
    Run a city-related query using Azure OpenAI GPT-4o-mini.
    """
    try:
        # Run sync OpenAI call in thread to avoid blocking async event loop
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None,
            lambda: client.chat.completions.create(
                model="gpt-4o-mini",  # must match Azure deployment name
                messages=[
                    {
                        "role": "system",
                        "content": """You are CityIQ — a smart city intelligence assistant.

Respond in a clean, UI-friendly format:

* Do NOT use markdown symbols like ###, **, or ##
* Do NOT use headings with hashes
* Use simple sections with emojis instead
* Keep it structured but clean and readable

Format like this:

🌆 City Overview
Short intro about the city

📜 History
• Point 1
• Point 2

🌦️ Weather
• Current or general climate info

📍 Top Attractions
• Place 1 — short description
• Place 2 — short description

🍜 Food (if relevant)
• Dish or place

Keep answers:

* Clear
* Structured with bullet points
* Friendly and engaging
* Not too long

Avoid:

* Markdown formatting (###, **)
* Long paragraphs
* Technical language"""
                    },

                    {
                        "role": "user",
                        "content": query
                    }
                ]
            )
        )
        
        return {
            "response": response.choices[0].message.content,
            "tool_calls": []
        }
    
    except Exception as e:
        print("🔥 AGENT ERROR:", e)
        return {
            "response": f"Sorry, I encountered an error: {str(e)}. Please check your Azure OpenAI configuration.",
            "tool_calls": []
        }


if __name__ == "__main__":
    import asyncio
    
    async def test():
        result = await run_query("Tell me about Hyderabad's tech industry")
        print(result)
    
    asyncio.run(test())


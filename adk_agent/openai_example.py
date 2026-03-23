"""
OpenAI Client Examples for CityIQ
- Proxy endpoint (/v1/chat/completions)
- Direct Azure OpenAI client
"""

import asyncio

from openai import AzureOpenAI, OpenAI

# 1. PROXY ENDPOINT (OpenAI client)
client_proxy = OpenAI(
    base_url="http://localhost:8080/v1",
    api_key="unused"  # proxy doesn't require real key
)

# 2. DIRECT AZURE OPENAI (corrected from feedback)
AZURE_KEY = "FOM7KNjiobAOkgyqDD0jCA8bnRVXfbgeBulm1MwS03iTpscDkKYoJQQJ99CCACHYHv6XJ3w3AAAAACOGa1Gf"
AZURE_ENDPOINT = "https://dhara-mn34zbg0-eastus2.cognitiveservices.azure.com/"

client_azure = AzureOpenAI(
    api_key=AZURE_KEY,
    api_version="2025-01-01-preview",
    azure_endpoint=AZURE_ENDPOINT
)


async def chat(client, messages, model="gpt-4o-mini"):
    """Send chat request to client (proxy or direct)"""
    response = client.chat.completions.create(
        model=model,  # matches deployment name
        messages=messages,
        temperature=0.7
    )
    return response.choices[0].message.content


async def main():
    messages = [
        {"role": "system", "content": "You are a city intelligence assistant."},
        {"role": "user", "content": "Hello from the OpenAI example!"}
    ]
    
    print("=== PROXY ENDPOINT ===")
    try:
        proxy_resp = await chat(client_proxy, messages)
        print("Proxy:", proxy_resp)
    except Exception as e:
        print("Proxy error (start server?):", e)
    
    print("\n=== DIRECT AZURE ===")
    try:
        azure_resp = await chat(client_azure, messages)
        print("Direct:", azure_resp)
    except Exception as e:
        print("Azure error:", e)


if __name__ == "__main__":
    asyncio.run(main())


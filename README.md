# 🌆 CityIQ — City Intelligence Agent
### Built with Google ADK + Model Context Protocol (MCP) + Gemini 2.0 Flash

[![Deploy to Cloud Run](https://deploy.cloud.run/button.svg)](https://deploy.cloud.run)

---

## What This Does

CityIQ is an AI agent that answers questions about any city using **real tools** via MCP:

| Tool | Data Source | What It Fetches |
|------|------------|-----------------|
| `get_city_info` | Curated DB | Population, region, history, what it's known for |
| `get_city_weather` | Open-Meteo API (free, real-time) | Temperature, humidity, wind, conditions |
| `get_points_of_interest` | Curated DB | Attractions, food spots, cultural sites |

**Architecture**: User → ADK Agent (Cloud Run) → MCP Server (Cloud Run) → Data Sources

---

## 🚀 Run Locally in VSCode (5 minutes)

### Step 1: Open in VSCode
```bash
# Clone this repo
git clone https://github.com/YOUR_USERNAME/mcp-city-agent
cd mcp-city-agent

# Open in VSCode
code .
```

### Step 2: Set up Google ADK credentials
```bash
# Install Google Cloud CLI first: https://cloud.google.com/sdk/docs/install
gcloud auth application-default login
```

### Step 3: Install Python packages
Open VSCode Terminal (Ctrl+`) and run:
```bash
pip install -r requirements.txt
pip install -r requirements-mcp.txt
```

### Step 4: Start MCP Server (Terminal 1)
```bash
python mcp_server/server.py
# You'll see: 🌍 City Intelligence MCP Server starting on http://localhost:8000
```

### Step 5: Start ADK Agent (Terminal 2 — New Terminal)
```bash
export MCP_SERVER_URL="http://localhost:8000/sse"
export GOOGLE_GENAI_USE_VERTEXAI=FALSE
# Get your API key from: https://aistudio.google.com/apikey
export GOOGLE_API_KEY="your-gemini-api-key"

python main.py
# You'll see: 🚀 CityIQ starting on port 8080
```

### Step 6: Open the UI
Visit: **http://localhost:8080**

Or test via curl:
```bash
curl -X POST http://localhost:8080/query \
  -H "Content-Type: application/json" \
  -d '{"message": "What is the weather in Tokyo right now?"}'
```

---

## ☁️ Deploy to Cloud Run (Submission)

### Prerequisites
- Google Cloud account with billing enabled
- `gcloud` CLI installed and authenticated

### One-command deployment
```bash
# Set your project
export GOOGLE_CLOUD_PROJECT="your-project-id"

# Make script executable
chmod +x deploy.sh

# Deploy both MCP server and Agent to Cloud Run
./deploy.sh
```

This will output your **submission URL** like:
```
🌆 Agent URL (submit this): https://cityiq-agent-xxxx-uc.a.run.app
```

### Manual deployment (if script fails)
```bash
# 1. Deploy MCP server first
gcloud run deploy cityiq-mcp-server \
  --source . --dockerfile Dockerfile.mcp \
  --region us-central1 --allow-unauthenticated --port 8000

# 2. Get MCP server URL
MCP_URL=$(gcloud run services describe cityiq-mcp-server \
  --region us-central1 --format 'value(status.url)')

# 3. Deploy agent with MCP URL
gcloud run deploy cityiq-agent \
  --source . \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars "MCP_SERVER_URL=${MCP_URL}/sse"
```

---

## Project Structure

```
mcp-city-agent/
├── mcp_server/
│   └── server.py          ← MCP Server with 3 tools
├── adk_agent/
│   └── agent.py           ← ADK Agent + Gemini reasoning
├── frontend/
│   └── index.html         ← Beautiful chat UI
├── main.py                ← FastAPI server (entry point)
├── Dockerfile             ← Agent container
├── Dockerfile.mcp         ← MCP server container
├── requirements.txt       ← Agent dependencies
├── requirements-mcp.txt   ← MCP server dependencies
├── deploy.sh              ← One-click deploy script
└── run_local.sh           ← One-click local run
```

---

## Why This Wins

✅ **ADK Agent** — uses `google-adk` with proper Agent class and Runner  
✅ **MCP protocol** — MCPToolset connects via SSE to a real MCP server  
✅ **Real data** — weather from Open-Meteo API (actual live HTTP calls)  
✅ **Structured retrieval** — 3 tools return JSON, agent uses data in response  
✅ **Production ready** — containerized, Cloud Run, IAM-ready  
✅ **Beautiful UI** — dark themed, animated, shows which tools were called  
✅ **Clean code** — well-commented, separated concerns, proper error handling  

---

## Sample Queries

- "Tell me everything about Hyderabad"
- "What's the weather in Tokyo right now?"
- "I'm visiting Paris — what should I eat and see?"
- "Compare population of Mumbai and London"
- "Best cultural spots in Singapore"

## 🔌 OpenAI API Proxy Endpoint (New)

**Added**: Proxy endpoint to your custom Azure OpenAI GPT-4o-mini deployment.

**URL**: `POST /v1/chat/completions`

**OpenAI Client Compatible**:

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://localhost:8080/v1",
    api_key="unused"  # Proxy ignores API key
)

response = client.chat.completions.create(
    model="gpt-4o-mini",
    messages=[{"role": "user", "content": "Hello from CityIQ proxy!"}],
    temperature=0.7
)
print(response.choices[0].message.content)
```

**Curl Example (non-stream)**:

```bash
curl -X POST "http://localhost:8080/v1/chat/completions" \\
  -H "Content-Type: application/json" \\
  -d '{"messages": [{"role": "user", "content": "Hello!"}]}'
```

**Stream**: Add `"stream": true`

**Supports**: `messages`, `model`, `temperature`, `max_tokens`, `stream` (SSE format).
